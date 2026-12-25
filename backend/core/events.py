from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class AgentEvent:
    kind: str
    message: str
    created_at: str

    @classmethod
    def create(cls, kind: str, message: str) -> "AgentEvent":
        return cls(kind, message, datetime.now(timezone.utc).isoformat())
