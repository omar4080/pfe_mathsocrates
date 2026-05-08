from __future__ import annotations

from typing import Any

from db.database import SessionLocal
from db.models import Concept, ErrorLog

from .schemas import ITSState


def analyst_agent(state: ITSState) -> ITSState:
    """
    Agent Analyste (post-traitement asynchrone):
    MVP: écrit un ErrorLog/Concept si l'évaluateur a détecté une erreur type.
    Plus tard: Google LangExtract -> extraction_json + spans + traçabilité parfaite.
    """
    evaluation: dict[str, Any] = state.get("evaluation") or {}
    is_correct = evaluation.get("is_correct")
    error_type = evaluation.get("error_type")

    student_id = state.get("student_id")
    session_id = state.get("session_id")
    source_message_id = state.get("source_message_id")

    if student_id is None or session_id is None:
        return state

    # Rien à analyser pour l'instant
    if is_correct is not False or not error_type:
        return state

    db = SessionLocal()
    try:
        # ErrorLog avec traçabilité (message source)
        err = ErrorLog(
            session_id=session_id,
            student_id=student_id,
            error_type=str(error_type),
            context=(evaluation.get("context") or "")[:2000],
            source_message_id=source_message_id,
            extraction_json=evaluation,
            extractor_version="stub-0",
            source_quote=(evaluation.get("context") or "")[:500],
            source_span_start=None,
            source_span_end=None,
        )
        db.add(err)

        # Concept: exemple ultra-simple (mapping direct)
        concept_name = "signes" if error_type == "sign_error" else str(error_type)
        existing = (
            db.query(Concept)
            .filter(Concept.student_id == student_id, Concept.concept == concept_name)
            .one_or_none()
        )
        if existing is None:
            db.add(
                Concept(
                    student_id=student_id,
                    concept=concept_name,
                    status="struggling",
                    source_message_id=source_message_id,
                    extraction_json={"from_error_type": error_type},
                    extractor_version="stub-0",
                    source_quote=(evaluation.get("context") or "")[:500],
                )
            )
        else:
            existing.status = "struggling"
            existing.source_message_id = source_message_id
            existing.extraction_json = {"from_error_type": error_type}
            existing.extractor_version = "stub-0"
            existing.source_quote = (evaluation.get("context") or "")[:500]

        db.commit()
        return state
    finally:
        db.close()

