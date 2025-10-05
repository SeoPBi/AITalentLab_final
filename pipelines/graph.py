from langgraph.graph import StateGraph, END
from dataclasses import dataclass
from typing import Any
from pipelines.rag import run_rag
from pipelines.agent import run_agent
from routing.fuse import fuse_with_llm

@dataclass
class QAState:
    question: str
    rag: str = ""
    agent_stats: str = ""
    agent_search: str = ""
    answer: str = ""

# RAG → AGENT_STATS → AGENT_SEARCH → FUSE
def build_graph(llm, rag_chain, agent_stats, agent_search):
    
    graph = StateGraph(QAState)

    def rag_node(state: QAState):
        state.rag = run_rag(rag_chain, state.question)
        return state

    def agent_stats_node(state: QAState):
        state.agent_stats = run_agent(agent_stats, state.question)
        return state

    def agent_search_node(state: QAState):
        state.agent_search = run_agent(agent_search, state.question)
        return state

    def fuse_node(state: QAState):
        combined = f"[RAG]\n{state.rag}\n\n[AGENT:STATS]\n{state.agent_stats}\n\n[AGENT:SEARCH]\n{state.agent_search}"
        state.answer = fuse_with_llm(llm, state.rag, combined)
        return state

    graph.add_node("RAG", rag_node)
    graph.add_node("AGENT_STATS", agent_stats_node)
    graph.add_node("AGENT_SEARCH", agent_search_node)
    graph.add_node("FUSE", fuse_node)

    graph.add_edge("RAG", "AGENT_STATS")
    graph.add_edge("AGENT_STATS", "AGENT_SEARCH")
    graph.add_edge("AGENT_SEARCH", "FUSE")
    graph.add_edge("FUSE", END)

    graph.set_entry_point("RAG")
    return graph.compile()
