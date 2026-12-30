from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, Self


@dataclass
class Post:
    user_id: int
    title: str
    body: str
    id: int | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        """Convert API fields; require keys without validating their value types."""
        return cls(
            user_id=data["userId"],
            title=data["title"],
            body=data["body"],
            id=data.get("id"),
        )

    def to_dict(self) -> dict[str, int | str]:
        aliases = {"user_id": "userId"}

        return {
            aliases.get(name, name): value
            for name, value in asdict(self).items()
            if value is not None
        }
