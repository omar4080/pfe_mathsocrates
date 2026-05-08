from __future__ import annotations

from typing import Callable

_LANGGRAPH_AVAILABLE = True
try:
    from langgraph.checkpoint.memory import MemorySaver
    from langgraph.graph import END, START, StateGraph
except Exception:  # pragma: no cover
    _LANGGRAPH_AVAILABLE = False
    MemorySaver = None  # type: ignore[assignment]
    END = "__end__"  # type: ignore[assignment]
    START = "__start__"  # type: ignore[assignment]
    StateGraph = None  # type: ignore[assignment]

from agents.analyst_agent import analyst_agent
from agents.evaluator_agent import evaluator_agent
from agents.memory_agent import memory_agent
from agents.schemas import ITSState
from agents.tutor_agent import tutor_agent


def _advance_phase(phase: str) -> str:
    order = ["activation", "comprehension", "progression", "correction", "verification"]
    try:
        i = order.index(phase)
    except ValueError:
        return "activation"
    return order[min(i + 1, len(order) - 1)]


def _phase_router(state: ITSState) -> str:
    """
    Route optionnel basé sur phase.
    MVP: on avance linéairement, mais on garde ce hook pour le diagramme d'états.
    """
    phase = state.get("phase", "activation")
    state["phase"] = _advance_phase(phase)  # type: ignore[assignment]
    return "evaluator"


def build_graph() -> Callable[[ITSState], ITSState]:
    """
    Graphe LangGraph (MVP):
      START -> memory -> evaluator -> tutor -> analyst -> END
    """
    if not _LANGGRAPH_AVAILABLE or StateGraph is None or MemorySaver is None:
        raise ImportError(
            "LangGraph n'est pas installe. Ajoute-le au requirements puis installe, ex:\n"
            "  pip install langgraph\n"
        )

    graph = StateGraph(ITSState)
    graph.add_node("memory", memory_agent)
    graph.add_node("evaluator", evaluator_agent)
    graph.add_node("tutor", tutor_agent)
    graph.add_node("analyst", analyst_agent)

    graph.add_edge(START, "memory")
    graph.add_conditional_edges("memory", _phase_router)
    graph.add_edge("evaluator", "tutor")
    graph.add_edge("tutor", "analyst")
    graph.add_edge("analyst", END)

    checkpointer = MemorySaver()  # remplaçable par SqliteSaver/PostgresSaver
    return graph.compile(checkpointer=checkpointer)

