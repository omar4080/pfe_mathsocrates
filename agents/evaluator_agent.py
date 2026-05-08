from __future__ import annotations

from .schemas import ITSState


def evaluator_agent(state: ITSState) -> ITSState:
    """
    Agent Évaluateur (mathématicien/judge) - silencieux.
    MVP: heuristique minimale (stub) basée sur le texte.
    Plus tard: OCR/Vision pour images + vérification symbolique.
    """
    last = state.get("last_input")
    if not last:
        state["evaluation"] = {"is_correct": None, "notes": "no_input"}
        return state

    if last.get("input_type") == "image":
        state["evaluation"] = {
            "is_correct": None,
            "notes": "image_received_stub",
        }
        return state

    text = (last.get("content") or "").strip()
    if not text:
        state["evaluation"] = {"is_correct": None, "notes": "empty_text"}
        return state

    # Heuristique de base: détecter un pattern d'erreur fréquent
    if "+ -" in text or "- -" in text:
        state["evaluation"] = {
            "is_correct": False,
            "error_type": "sign_error",
            "context": text[:500],
            "directives": "Vérifie la gestion des signes.",
        }
    else:
        state["evaluation"] = {
            "is_correct": None,
            "notes": "no_judgement_stub",
        }
    return state

