from __future__ import annotations

from typing import Any

from db.database import SessionLocal
from db.models import Message, Session as DbSession, Student

from .schemas import ITSState


def memory_agent(state: ITSState) -> ITSState:
    """
    Agent Mémoire:
    - charge le profil élève (long-terme) depuis la DB si absent
    - charge l'historique glissant (court-terme) depuis la DB si absent
    - assure phase/session_id/student_id présents dans le State
    """
    db = SessionLocal()
    try:
        student_id = state.get("student_id")
        session_id = state.get("session_id")

        if student_id is None:
            raise ValueError("state.student_id is required")
        if session_id is None:
            raise ValueError("state.session_id is required")

        # Long-terme: profil élève
        if "profile" not in state:
            student = db.get(Student, student_id)
            if student is None:
                raise ValueError(f"Student id={student_id} not found")
            state["profile"] = student.profile  # type: ignore[assignment]

        # Phase courante (persistée côté session)
        if "phase" not in state:
            sess = db.get(DbSession, session_id)
            if sess is None:
                raise ValueError(f"Session id={session_id} not found")
            state["phase"] = sess.phase  # type: ignore[assignment]

        # Court-terme: historique glissant
        if "history" not in state:
            msgs = (
                db.query(Message)
                .filter(Message.session_id == session_id)
                .order_by(Message.sent_at.asc())
                .all()
            )
            state["history"] = [
                {
                    "role": m.role,  # type: ignore[typeddict-item]
                    "content": m.content,
                    "input_type": m.input_type,  # type: ignore[typeddict-item]
                }
                for m in msgs
            ]

        return state
    finally:
        db.close()

