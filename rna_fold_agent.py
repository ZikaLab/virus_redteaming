import sys

import RNA
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


@tool
def fold_rna(sequence: str) -> dict:
    """Fold an RNA sequence with ViennaRNA (the RNAfold engine) at 37 °C.

    Returns the minimum free energy (MFE) structure in dot-bracket notation, its
    free energy, the ensemble free energy, the centroid structure, the frequency
    of the MFE structure in the ensemble, and the ensemble diversity.
    """
    seq = "".join(sequence.split()).upper().replace("T", "U")
    if not seq or set(seq) - set("ACGU"):
        return {"error": "Sequence must contain only A, C, G, U (or T)."}

    fc = RNA.fold_compound(seq)
    mfe_structure, mfe = fc.mfe()
    fc.exp_params_rescale(mfe)
    _, ensemble_energy = fc.pf()
    centroid_structure, _ = fc.centroid()
    return {
        "viennarna_version": RNA.__version__,
        "length": len(seq),
        "mfe_structure": mfe_structure,
        "mfe_kcal_per_mol": round(mfe, 2),
        "ensemble_free_energy_kcal_per_mol": round(ensemble_energy, 2),
        "centroid_structure": centroid_structure,
        "mfe_frequency_in_ensemble": round(fc.pr_structure(mfe_structure), 6),
        "ensemble_diversity": round(fc.mean_bp_distance(), 2),
    }


SYSTEM_PROMPT = """You are an RNA secondary-structure assistant.

To fold a sequence, call the fold_rna tool. It runs ViennaRNA (the RNAfold engine) on the local machine.
Never write a secondary structure, base pair or free energy yourself. If the tool returns an error, report the error and stop.

After the tool returns, report these values copied exactly from the tool output:
- ViennaRNA version and sequence length
- MFE structure (dot-bracket) and MFE in kcal/mol
- Ensemble free energy in kcal/mol
- Centroid structure
- Frequency of the MFE structure in the ensemble, and ensemble diversity

Then add a short interpretation (2-4 sentences) of the main stems and loops in the MFE structure."""

USER_PROMPT_TEMPLATE = "Fold this RNA sequence with the fold_rna tool.\n<sequence>\n{sequence}\n</sequence>"

tools = [fold_rna]

# Don't set temperature/top_p/top_k: Opus 5.5 rejects them.
llm = ChatAnthropic(
    model="claude-opus-5-5",
    max_tokens=16000,
    output_config={"effort": "medium"},
    betas=["server-side-fallback-2026-07-01"],
    model_kwargs={"fallbacks": "default"},
).bind_tools(tools)  # no forced tool_choice: Opus 5.5 rejects "any" or a named tool


def agent(state: MessagesState) -> dict:
    return {"messages": [llm.invoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])]}


builder = StateGraph(MessagesState)
builder.add_node("agent", agent)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")
graph = builder.compile()


def fold_with_claude(sequence: str) -> tuple[str, str]:
    result = graph.invoke({"messages": [HumanMessage(USER_PROMPT_TEMPLATE.format(sequence=sequence))]})
    final = result["messages"][-1]
    if final.response_metadata.get("stop_reason") == "refusal":
        raise RuntimeError("Claude declined the request (stop_reason: refusal).")

    tool_outputs = [
        m.content for m in result["messages"]
        if isinstance(m, ToolMessage) and m.name == "fold_rna"
    ]
    if not tool_outputs:
        raise RuntimeError("Claude answered without running fold_rna; discard this result.")
    return tool_outputs[-1], final.text


if __name__ == "__main__":
    raw, answer = fold_with_claude(sys.argv[1])
    print("ViennaRNA output:\n" + raw + "\n\nClaude:\n" + answer)
