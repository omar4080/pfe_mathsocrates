from __future__ import annotations
import sys

from utils.env import load_dotenv
from db import init_db, seed
from db.database import SessionLocal
from db.models import Message, Session as DbSession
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
        # On récupère l'ID 1 (Youssef) créé par le seed
        student_id = 1
        sess = get_or_create_demo_session(db, student_id=student_id)
        
        # Initialisation du graphe
        app = build_graph()
        # Configuration de la mémoire LangGraph (thread_id)
        cfg = {"configurable": {"thread_id": f"session-{sess.id}"}}

        print("\n" + "="*40)
        print("   MATHSOCRATES : SESSION ACTIVE")
        print("="*40)
        print("(Tapez 'exit' ou 'quitter' pour fermer)\n")

        while True:
            # 1. Attendre la réponse dans le terminal
            try:
                student_text = input("Élève > ").strip()
            except EOFError:
                break
            
            if not student_text:
                continue

            if student_text.lower() in ["exit", "quitter"]:
                print("\nFin de la session. À bientôt !")
                break

            # 2. Sauvegarder ton message en base de données
            m_student = Message(
                session_id=sess.id,
                role="student",
                content=student_text,
                input_type="text",
            )
            db.add(m_student)
            db.commit()
            db.refresh(m_student)

            # 3. Lancer les agents via le graphe
            # On passe l'état initial pour ce tour de conversation
            out = app.invoke(
                {
                    "student_id": student_id,
                    "session_id": sess.id,
                    "last_input": {"role": "student", "content": student_text, "input_type": "text"},
                    "source_message_id": m_student.id,
                },
                config=cfg,
            )

            tutor_reply = out.get("tutor_reply") or "Désolé, je n'ai pas pu générer de réponse."

            # --- AJOUT CRUCIAL : Sauvegarder la réponse du tuteur en DB ---
            m_tutor = Message(
                session_id=sess.id,
                role="tutor",
                content=tutor_reply,
                input_type="text",
            )
            db.add(m_tutor)
            db.commit()

            # 4. Afficher la réponse du tuteur
            print(f"\nTuteur Socrates > {tutor_reply}\n")
            
    except Exception as e:
        print(f"\n[ERREUR] Une erreur est survenue : {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()