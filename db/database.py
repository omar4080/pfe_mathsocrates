from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base

# ─────────────────────────────────────────
# CONFIG — change juste cette ligne pour migrer
# ─────────────────────────────────────────
DATABASE_URL = "sqlite:///./its.db"
# DATABASE_URL = "postgresql://user:password@localhost/its_db"  # prod

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite uniquement, supprime en prod
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def init_db():
    """Crée toutes les tables si elles n'existent pas encore."""
    Base.metadata.create_all(engine)
    print("Base de donnees initialisee")

def get_db():
    """Fournit une session DB — à utiliser dans tes agents."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()