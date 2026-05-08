from __future__ import annotations

from utils.env import load_dotenv

from db import init_db, seed
from db.database import SessionLocal
from db.models import Concept, ErrorLog, Message, Session as DbSession
from graph.workflow import build_graph


def get_or_create_demo_session(db, student_id: int) -> DbSession:
    sess = (
        db.query(DbSession)
        .filter(DbSession.student_id == student_id)
        .order_by(DbSession.started_at.desc())
        .first()
    )
    if sess is None:
        sess = DbSession(student_id=student_id, topic="demo")
        db.add(sess)
        db.commit()
        db.refresh(sess)
    return sess


def main():
    load_dotenv()
    init_db()
    seed()

    db = SessionLocal()
    try:
        student_id = 1
        sess = get_or_create_demo_session(db, student_id=student_id)

        # 1) Save student message
        student_text = "J'ai fait 2 + -3 = -1"
        m_student = Message(
            session_id=sess.id,
            role="student",
            content=student_text,
            input_type="text",
        )
        db.add(m_student)
        db.commit()
        db.refresh(m_student)

        # 2) Run LangGraph
        app = build_graph()
        cfg = {"configurable": {"thread_id": f"session-{sess.id}"}}
        out = app.invoke(
            {
                "student_id": student_id,
                "session_id": sess.id,
                "last_input": {"role": "student", "content": student_text, "input_type": "text"},
                "source_message_id": m_student.id,
            },
            config=cfg,
        )

        tutor_reply = out.get("tutor_reply") or ""

        # 3) Save tutor message
        m_tutor = Message(
            session_id=sess.id,
            role="tutor",
            content=tutor_reply,
            input_type="text",
        )
        db.add(m_tutor)
        db.commit()
        db.refresh(m_tutor)

        print("\n--- SAVED ---\n")
        print(f"session_id={sess.id}")
        print(f"student_message_id={m_student.id}")
        print(f"tutor_message_id={m_tutor.id}")

        # 4) Show last analytics rows (written by analyst agent)
        last_error = (
            db.query(ErrorLog)
            .filter(ErrorLog.session_id == sess.id)
            .order_by(ErrorLog.detected_at.desc())
            .first()
        )
        last_concept = (
            db.query(Concept)
            .filter(Concept.student_id == student_id)
            .order_by(Concept.updated_at.desc())
            .first()
        )

        print("\n--- ANALYTICS (latest) ---\n")
        if last_error:
            print(f"ErrorLog: id={last_error.id} type={last_error.error_type} source_message_id={last_error.source_message_id}")
        else:
            print("ErrorLog: none")
        if last_concept:
            print(f"Concept: id={last_concept.id} concept={last_concept.concept} status={last_concept.status} source_message_id={last_concept.source_message_id}")
        else:
            print("Concept: none")

        print("\n--- TUTOR REPLY ---\n")
        print(tutor_reply)
    finally:
        db.close()


if __name__ == "__main__":
    main()

