from __future__ import annotations

from llm.client import LLMClient

from .schemas import ITSState


def _build_prompt(state: ITSState) -> str:
    profile = state.get("profile", "normal")
    phase = state.get("phase", "activation")
    evaluation = state.get("evaluation") or {}
    last = state.get("last_input") or {"content": ""}

    style = {
        "normal": "guidage équilibré",
        "hesitant": "ton encourageant, validations régulières",
        "error_prone": "posture ferme, recadrage si besoin",
    }.get(profile, "guidage équilibré")

    directives = evaluation.get("directives") or ""

    return (
        "Tu es un tuteur de maths strictement socratique.\n"
        "Règle: ne donne jamais la solution complète. Pose des questions.\n"
        f"Profil élève: {profile} ({style})\n"
        f"Phase: {phase}\n"
        f"Directives techniques invisibles: {directives}\n"
        f"Message élève: {last.get('content','')}\n"
        "Réponds en Markdown avec LaTeX si nécessaire.\n"
    )


def tutor_agent(state: ITSState, llm: LLMClient | None = None) -> ITSState:
    """
    Agent Tuteur: génère la réponse socratique, adaptée au profil.
    """
    llm = llm or LLMClient()
    prompt = _build_prompt(state)
    reply = llm.generate(prompt)
    state["tutor_reply"] = reply
    return state

