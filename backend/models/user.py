from dataclasses import dataclass, field, asdict
from typing import List, Optional


@dataclass
class User:
    """
    Standard User model for Meridian.
    Represents a student using the platform.
    """

    # ---------- Basic Information ----------
    name: str
    email: str

    age: int
    country: str
    grade: str

    # ---------- Academic Information ----------
    academic_stage: str
    application_timeline: str

    # ---------- Goals ----------
    intended_major: str

    target_universities: List[str] = field(default_factory=list)

    career_goal: Optional[str] = None

    # ---------- Interests ----------
    interests: List[str] = field(default_factory=list)

    skills: List[str] = field(default_factory=list)

    # ---------- Preferences ----------
    wants_research: bool = False
    wants_hackathons: bool = True
    wants_scholarships: bool = True
    wants_competitions: bool = True

    # ---------- Metadata ----------
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self):
        """Convert User object to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict):
        """Create User object from dictionary."""
        return cls(**data)