from __future__ import annotations

from utils.env import load_dotenv

from db import init_db, seed
from db.database import SessionLocal
from db.models import Session as DbSession
from graph.workflow import build_graph


def main():
    load_dotenv()
    init_db()
    seed()

    # le seed ne crée pas de session -> on crée/récupère une session de démo
    db = SessionLocal()
    try:
        sess = (
            db.query(DbSession)
            .filter(DbSession.student_id == 1)
            .order_by(DbSession.started_at.desc())
            .first()
        )
        if sess is None:
            sess = DbSession(student_id=1, topic="demo")
            db.add(sess)
            db.commit()
            db.refresh(sess)
        session_id = int(sess.id)
    finally:
        db.close()

    app = build_graph()
    # Exemple minimal: injecter un input "student"
    input_state = {
        "student_id": 1,
        "session_id": session_id,
        "last_input": {"role": "student", "content": "J'ai fait 2 + -3 = -1", "input_type": "text"},
        "source_message_id": None,
    }

    cfg = {"configurable": {"thread_id": "demo-thread-1"}}
    out = app.invoke(input_state, config=cfg)
    print("\n--- TUTOR REPLY ---\n")
    print(out.get("tutor_reply"))


if __name__ == "__main__":
    main()

