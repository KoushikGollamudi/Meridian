from __future__ import annotations

from typing import Any, Optional


class Opportunity:
    def __init__(
        self,
        title: str,
        host: str = "Unknown",
        source: str = "unknown",
        url: Optional[str] = None,
        description: Optional[str] = None,
        prize: Optional[str] = None,
        deadline: Optional[str] = None,
        location: Optional[str] = None,
        online: Optional[bool] = None,
        eligibility: Optional[list[str]] = None,
        minimum_age: Optional[int] = None,
        maximum_age: Optional[int] = None,
        tags: Optional[list[str]] = None,
        participants: Optional[str] = None,
        thumbnail: Optional[str] = None,
    ):
        self.title = title
        self.host = host
        self.source = source
        self.url = url
        self.description = description
        self.prize = prize
        self.deadline = deadline
        self.location = location
        self.online = online
        self.eligibility = eligibility or []
        self.minimum_age = minimum_age
        self.maximum_age = maximum_age
        self.tags = tags or []
        self.participants = participants
        self.thumbnail = thumbnail

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "host": self.host,
            "source": self.source,
            "url": self.url,
            "description": self.description,
            "prize": self.prize,
            "deadline": self.deadline,
            "location": self.location,
            "online": self.online,
            "eligibility": self.eligibility,
            "minimum_age": self.minimum_age,
            "maximum_age": self.maximum_age,
            "tags": self.tags,
            "participants": self.participants,
            "thumbnail": self.thumbnail,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Opportunity":
        return cls(
            title=payload.get("title", "Unknown"),
            host=payload.get("host", "Unknown"),
            source=payload.get("source", "unknown"),
            url=payload.get("url"),
            description=payload.get("description"),
            prize=payload.get("prize"),
            deadline=payload.get("deadline"),
            location=payload.get("location"),
            online=payload.get("online"),
            eligibility=payload.get("eligibility", []),
            minimum_age=payload.get("minimum_age"),
            maximum_age=payload.get("maximum_age"),
            tags=payload.get("tags", []),
            participants=payload.get("participants"),
            thumbnail=payload.get("thumbnail"),
        )

    def __str__(self) -> str:
        return (
            f"TITLE: {self.title}\n"
            f"HOST: {self.host}\n"
            f"SOURCE: {self.source}\n"
            f"DEADLINE: {self.deadline}\n"
            f"PRIZE: {self.prize}\n"
            f"TAGS: {self.tags}"
        )
