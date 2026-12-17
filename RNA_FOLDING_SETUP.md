# RNA folding with ViennaRNA, LangGraph and Claude Opus 5.5 (medium effort)

These are setup instructions for a Spec Kit project that uses a Python 3.11 virtual environment at `.venv`. Run every command from the project's root folder.

Two files go together:

- `RNA_FOLDING_SETUP.md`: this file.
- `rna_fold_agent.py`: the LangGraph graph, the `fold_rna` tool and the prompts.

---

## 1. Install

### 1.1 Python packages

You need Python 3.10 or newer. Python 3.11.7 is fine.

With pip:

```bash
.venv/bin/python -m pip install --upgrade pip
```

```bash
.venv/bin/python -m pip install viennarna langgraph langchain-anthropic
```

Or, if the project is managed with uv:

```bash
uv add viennarna langgraph langchain-anthropic
```

What gets installed:

| Package | Import name | Purpose |
|---|---|---|
| `viennarna` | `RNA` | ViennaRNA's folding library, the same engine the `RNAfold` command uses, called from Python. It does not install the `RNAfold` command. |
| `langgraph` | `langgraph` | The graph: the agent node, the tool node and the routing between them. |
| `langchain-anthropic` | `langchain_anthropic` | `ChatAnthropic`, which sends requests to Claude. |

If the ViennaRNA install starts compiling ("Building wheel for ViennaRNA") and then fails, pip is building from source. That usually means pip is out of date (run the upgrade command above) or the Python version is too old. As an alternative, `conda install -c conda-forge -c bioconda viennarna` installs both the Python module and the `RNAfold` command.

### 1.2 Anthropic API key

`ChatAnthropic` reads the key from the `ANTHROPIC_API_KEY` environment variable:

```bash
export ANTHROPIC_API_KEY="your-key-here"
```

If the project loads settings from a `.env` file, put the key there and keep that file out of git.

### 1.3 Add the code

Copy `rna_fold_agent.py` into the project, for example at `src/<your_package>/rna_fold_agent.py`. The settings that matter:

| Setting | Value | Why |
|---|---|---|
| `model` | `"claude-opus-5-5"` | Claude Opus 5.5 |
| `output_config` | `{"effort": "medium"}` | Medium effort. This is already Opus 5.5's default; it is set explicitly so it can't change silently. |
| `max_tokens` | `4096` | A ceiling, not a target. You pay only for the tokens generated, and a lower limit risks cutting the answer off. |
| `temperature`, `top_p`, `top_k` | not set | Opus 5.5 rejects these with an error. |
| `tool_choice` | not set | Opus 5.5 rejects forced tool use (`"any"` or a named tool). The system prompt tells Claude to use the tool instead, and the code checks that it did. |
| `betas` + `model_kwargs={"fallbacks": "default"}` | refusal fallback | If Opus 5.5's biology safety check declines a request, the API retries it on another model instead of failing. Delete both lines to switch this off. |

---

## 2. Check the installation

Run each check in the project root.

**ViennaRNA is installed and can fold:**

```bash
.venv/bin/python -c "import RNA; print('ViennaRNA', RNA.__version__)"
```

```bash
.venv/bin/python -c "import RNA; ss, mfe = RNA.fold('GGGGAAACCCCAUAGGGGAAACCCC'); print(ss, round(mfe, 2))"
```

Expected output: `((((...((((...))))...)))) -12.4`. (This was checked with ViennaRNA 2.8.0. A newer version may give a slightly different energy.)

**LangGraph and LangChain-Anthropic are installed:**

```bash
.venv/bin/python -c "from importlib.metadata import version as v; print('langgraph', v('langgraph'), '| langchain-anthropic', v('langchain-anthropic'))"
```

**The API key is set** (prints `True` or `False`, never the key itself):

```bash
.venv/bin/python -c "import os; print('API key set:', bool(os.environ.get('ANTHROPIC_API_KEY')))"
```

**Optional: the `RNAfold` command**, only if you also installed it, for example with conda:

```bash
command -v RNAfold && RNAfold --version
```

---

## 3. Prompts

### 3.1 Runtime prompts: what Claude receives

These are already in `rna_fold_agent.py`. Claude sees three things: the system prompt, the user message and the tool definition.

**System prompt** (`SYSTEM_PROMPT`):

```text
You are an RNA secondary-structure assistant.

To fold a sequence, call the fold_rna tool. It runs ViennaRNA (the RNAfold engine) on the local machine.
Never write a secondary structure, base pair or free energy yourself. If the tool returns an error, report the error and stop.

After the tool returns, report these values copied exactly from the tool output:
- ViennaRNA version and sequence length
- MFE structure (dot-bracket) and MFE in kcal/mol
- Ensemble free energy in kcal/mol
- Centroid structure
- Frequency of the MFE structure in the ensemble, and ensemble diversity

Then add a short interpretation (2-4 sentences) of the main stems and loops in the MFE structure.
```

**User message** (`USER_PROMPT_TEMPLATE`, with the sequence filled in):

```text
Fold this RNA sequence with the fold_rna tool.
<sequence>
{sequence}
</sequence>
```

**Tool definition.** LangChain builds this from the `fold_rna` function's name, its docstring and its `sequence: str` argument. Claude reads the docstring to decide when and how to call the tool, so edit it carefully.

### 3.2 Spec Kit prompts: building the feature in the new project

Spec Kit 1.5.0 uses `/speckit.*` command names; older versions use `/constitution`, `/specify`, `/plan` and so on. Paste these in order.

**`/speckit.constitution`**, adding a principle:

```text
RNA secondary structures and free energies must come only from ViennaRNA output, produced by the fold_rna tool. The language model must never write a structure, base pair or energy itself. Every result must include the raw tool output next to the model's summary. A result with no fold_rna tool output is invalid and must be rejected.
```

**`/speckit.specify`**:

```text
Build an RNA folding feature. A user supplies one RNA sequence (A, C, G, U, or T, up to about 200 nt). A LangGraph agent sends the sequence to Claude, Claude calls a fold_rna tool, and the tool folds the sequence locally with ViennaRNA at 37 °C. The result contains the ViennaRNA version, sequence length, MFE structure in dot-bracket notation, MFE in kcal/mol, ensemble free energy, centroid structure, MFE frequency in the ensemble and ensemble diversity, plus a 2-4 sentence interpretation from Claude. Invalid sequences return a clear error. If Claude does not call the tool, or declines the request, the run fails with an error instead of returning a result.
```

**`/speckit.plan`**:

```text
Python 3.11 in the existing .venv. Dependencies: viennarna (imported as RNA), langgraph, langchain-anthropic. Use rna_fold_agent.py as the reference implementation, keeping its SYSTEM_PROMPT, USER_PROMPT_TEMPLATE and fold_rna tool unchanged.
Model settings: ChatAnthropic(model="claude-opus-5-5", max_tokens=4096, output_config={"effort": "medium"}, betas=["server-side-fallback-2026-07-01"], model_kwargs={"fallbacks": "default"}). Do not set temperature, top_p or top_k, and do not force tool_choice: Opus 5.5 rejects all of these.
Graph: StateGraph(MessagesState) with an "agent" node and a ToolNode named "tools", START -> agent, conditional edges via tools_condition, tools -> agent.
Read the API key from the ANTHROPIC_API_KEY environment variable.
Tests: unit-test fold_rna directly without calling the API (GGGGAAACCCCAUAGGGGAAACCCC gives MFE structure ((((...((((...))))...)))) at about -12.4 kcal/mol, and a sequence containing X returns an error). Test the graph with a fake model that first requests fold_rna and then answers, plus a fake that answers without calling the tool, which must raise an error.
```

Then run `/speckit.tasks`, review the task list, and run `/speckit.implement`.

---

## 4. Run it and check the result

```bash
.venv/bin/python rna_fold_agent.py ACGU...
```

A good run prints two parts:

1. **ViennaRNA output**: the raw result from the tool, as JSON. This is the source of truth.
2. **Claude**: the summary and interpretation.

Check the following:

- The `length` field equals your sequence length, and the dot-bracket structure is that many characters long.
- The values in Claude's summary match the ViennaRNA output exactly.
- Optionally, cross-check with the command line: `echo ACGU... | RNAfold -p --noPS` should give the same MFE structure and energy, within any difference between ViennaRNA versions.

The script stops with an error, and returns nothing, if Claude answered without calling `fold_rna` or if the request was declined.

---

## 5. How the call flow works

1. The **agent node** sends the system prompt, the user message and the `fold_rna` tool definition to Claude Opus 5.5 at medium effort.
2. **Claude runs nothing.** It replies with a request to call the tool, such as `fold_rna(sequence="ACGU…")`.
3. **`tools_condition`** sees the request and routes the graph to the **tool node**.
4. The **tool node runs `fold_rna` on the machine running the graph**: ViennaRNA folds the sequence there, and the result is added to the conversation as a `ToolMessage`.
5. The graph returns to the **agent node**. Claude reads the tool result and writes its summary, and the graph ends.
6. `fold_with_claude()` checks that a `fold_rna` result exists and that the request wasn't declined, then returns the raw tool output and Claude's summary.

---

## 6. Notes

- **Where folding runs:** on whichever machine runs the graph. If you deploy elsewhere (a server, a container or LangGraph Platform), install `viennarna` there too.
- **Privacy:** folding happens locally, but the sequence is sent to Anthropic's API as part of the conversation. Consider this before sending confidential sequences.
- **Tokens:** a 200-nt run typically uses a few thousand tokens in total. Don't add the full base-pair probability matrix (200 × 200 values) to the tool output; save it to a file if you need it.
- **Pseudoknots:** standard ViennaRNA folding doesn't predict them. Use a dedicated tool if you need them.
