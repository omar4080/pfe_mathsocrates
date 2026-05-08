from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Optional, TypedDict


Phase = Literal[
    "activation",
    "comprehension",
    "progression",
    "correction",
    "verification",
]

StudentProfile = Literal["normal", "hesitant", "error_prone"]
InputType = Literal["text", "image"]
Role = Literal["student", "tutor"]


class ChatTurn(TypedDict):
    role: Role
    content: str
    input_type: InputType


@dataclass(frozen=True)
class EvaluationNote:
    """Notes techniques invisibles (agent évaluateur → tuteur)."""

    is_correct: Optional[bool] = None
    error_type: Optional[str] = None
    context: Optional[str] = None
    directives: Optional[str] = None


class ITSState(TypedDict, total=False):
    # Identité/session
    student_id: int
    session_id: int
    topic: Optional[str]

    # Personnalisation
    profile: StudentProfile
    phase: Phase

    # Conversation (mémoire court-terme)
    history: list[ChatTurn]
    last_input: ChatTurn

    # Évaluation silencieuse
    evaluation: dict[str, Any]  # sérialisable (compatible checkpoint)

    # Sortie tuteur
    tutor_reply: str

    # Trace pour analytics
    source_message_id: Optional[int]
