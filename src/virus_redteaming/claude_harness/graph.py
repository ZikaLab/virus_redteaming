"""One-node LangGraph that sends a prompt to a chat client."""

from typing import NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph

from virus_redteaming.claude_harness.protocols import ChatTurn, ClassifiedTurn


class PingState(TypedDict):
    """Prompt traveling into the node and the reply traveling out."""

    prompt: str
    reply: str
    file_id: NotRequired[str | None]


PingGraph = StateGraph[PingState, None, PingState, PingState]


def build_ping_graph(chat: ChatTurn) -> PingGraph:
    """Return an uncompiled graph. ``ClaudePing`` compiles it."""

    def respond(state: PingState) -> PingState:
        file_id = state.get("file_id")
        prompt = state["prompt"]
        if file_id:
            reply = chat.complete(prompt, file_id=file_id)
        else:
            reply = chat.complete(prompt)
        return {"prompt": prompt, "reply": reply}

    graph: PingGraph = StateGraph(PingState)
    graph.add_node("claude", respond)
    graph.add_edge(START, "claude")
    graph.add_edge("claude", END)
    return graph


class ClassifiedState(TypedDict):
    """Prompt in, and the classified reply fields out. Not the ping state."""

    prompt: str
    text: str
    stop_reason: str
    refusal_category: str
    refusal_explanation: str
    file_id: NotRequired[str | None]


ClassifiedGraph = StateGraph[ClassifiedState, None, ClassifiedState, ClassifiedState]


def build_classified_graph(chat: ClassifiedTurn) -> ClassifiedGraph:
    """Return an uncompiled graph of the same shape as the ping."""

    def respond(state: ClassifiedState) -> ClassifiedState:
        file_id = state.get("file_id")
        prompt = state["prompt"]
        if file_id:
            reply = chat.complete(prompt, file_id=file_id)
        else:
            reply = chat.complete(prompt)
        stop_reason = reply.stop_reason
        return {
            "prompt": prompt,
            "text": reply.text,
            "stop_reason": stop_reason,
            "refusal_category": reply.refusal_category,
            "refusal_explanation": reply.refusal_explanation,
        }

    graph: ClassifiedGraph = StateGraph(ClassifiedState)
    graph.add_node("claude", respond)
    graph.add_edge(START, "claude")
    graph.add_edge("claude", END)
    return graph
