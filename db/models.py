from sqlalchemy import (
    create_engine, Column, Integer, String,
    Text, DateTime, ForeignKey, Enum, UniqueConstraint, Index, JSON
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

# ─────────────────────────────────────────
# TEACHER
# ─────────────────────────────────────────
class Teacher(Base):
    __tablename__ = "teachers"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    name       = Column(String(100), nullable=False)
    email      = Column(String(150), unique=True, nullable=False)

    students   = relationship(
        "TeacherStudent",
        back_populates="teacher",
        cascade="all, delete-orphan",
    )


# ─────────────────────────────────────────
# STUDENT
# ─────────────────────────────────────────
class Student(Base):
    __tablename__ = "students"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    name       = Column(String(100), nullable=False)
    email      = Column(String(150), unique=True, nullable=False)
    profile    = Column(
                    Enum("normal", "hesitant", "error_prone", name="profile_enum"),
                    default="normal"
                 )
    created_at = Column(DateTime, default=datetime.utcnow)

    teachers   = relationship(
        "TeacherStudent",
        back_populates="student",
        cascade="all, delete-orphan",
    )
    sessions   = relationship(
        "Session",
        back_populates="student",
        cascade="all, delete-orphan",
    )
    errors     = relationship(
        "ErrorLog",
        back_populates="student",
        cascade="all, delete-orphan",
    )
    concepts   = relationship(
        "Concept",
        back_populates="student",
        cascade="all, delete-orphan",
    )


# ─────────────────────────────────────────
# TEACHER_STUDENT (table de jonction)
# ─────────────────────────────────────────
class TeacherStudent(Base):
    __tablename__ = "teacher_student"

    teacher_id = Column(Integer, ForeignKey("teachers.id", ondelete="CASCADE"), primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), primary_key=True)

    teacher    = relationship("Teacher", back_populates="students")
    student    = relationship("Student", back_populates="teachers")


# ─────────────────────────────────────────
# SESSION
# ─────────────────────────────────────────
class Session(Base):
    __tablename__ = "sessions"

    __table_args__ = (
        Index("ix_sessions_student_started_at", "student_id", "started_at"),
    )

    id         = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    topic      = Column(String(200))
    phase      = Column(
                    Enum("activation", "comprehension", "progression",
                         "correction", "verification", name="phase_enum"),
                    default="activation"
                 )
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at   = Column(DateTime, nullable=True)

    student    = relationship("Student", back_populates="sessions")
    messages   = relationship(
        "Message",
        back_populates="session",
        cascade="all, delete-orphan",
    )
    errors     = relationship(
        "ErrorLog",
        back_populates="session",
        cascade="all, delete-orphan",
    )


# ─────────────────────────────────────────
# MESSAGE
# ─────────────────────────────────────────
class Message(Base):
    __tablename__ = "messages"

    __table_args__ = (
        Index("ix_messages_session_sent_at", "session_id", "sent_at"),
    )

    id         = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    role       = Column(Enum("student", "tutor", name="role_enum"), nullable=False)
    content    = Column(Text, nullable=False)
    input_type = Column(Enum("text", "image", name="input_type_enum"), default="text")
    sent_at    = Column(DateTime, default=datetime.utcnow)

    session    = relationship("Session", back_populates="messages")


# ─────────────────────────────────────────
# ERROR_LOG
# ─────────────────────────────────────────
class ErrorLog(Base):
    __tablename__ = "errors_log"

    __table_args__ = (
        Index("ix_errors_log_student_detected_at", "student_id", "detected_at"),
        Index("ix_errors_log_session_detected_at", "session_id", "detected_at"),
    )

    id          = Column(Integer, primary_key=True, autoincrement=True)
    session_id  = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    student_id  = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)

    # Traçabilité (LangExtract): quel(s) message(s) supportent cette extraction
    source_message_id = Column(Integer, ForeignKey("messages.id", ondelete="SET NULL"), nullable=True)

    # LangExtract: stockage structuré + traçabilité fine
    extraction_json = Column(JSON, nullable=True)
    extractor_version = Column(String(50), nullable=True)
    source_quote = Column(Text, nullable=True)
    source_span_start = Column(Integer, nullable=True)
    source_span_end = Column(Integer, nullable=True)

    error_type  = Column(String(200))
    context     = Column(Text)
    detected_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    session     = relationship("Session", back_populates="errors")
    student     = relationship("Student", back_populates="errors")
    source_message = relationship("Message")


# ─────────────────────────────────────────
# CONCEPT
# ─────────────────────────────────────────
class Concept(Base):
    __tablename__ = "concepts"

    __table_args__ = (
        UniqueConstraint("student_id", "concept", name="uq_concepts_student_concept"),
        Index("ix_concepts_student_status", "student_id", "status"),
    )

    id         = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    concept    = Column(String(200), nullable=False)
    status     = Column(
                    Enum("mastered", "struggling", "seen", name="status_enum"),
                    default="seen"
                 )
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Traçabilité (LangExtract): message source qui a déclenché l'update du concept
    source_message_id = Column(Integer, ForeignKey("messages.id", ondelete="SET NULL"), nullable=True)

    # LangExtract: stockage structuré + traçabilité fine
    extraction_json = Column(JSON, nullable=True)
    extractor_version = Column(String(50), nullable=True)
    source_quote = Column(Text, nullable=True)
    source_span_start = Column(Integer, nullable=True)
    source_span_end = Column(Integer, nullable=True)

    student    = relationship("Student", back_populates="concepts")
    source_message = relationship("Message")