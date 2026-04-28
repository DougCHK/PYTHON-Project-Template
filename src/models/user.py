"""
Domain model: User.

Demonstrates:
  - Pydantic v2 BaseModel for validation and serialisation
  - Class-level docstring and field descriptions
  - A plain dataclass alternative (UserRecord) for lightweight use-cases
  - A repository pattern stub for data access
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, EmailStr, Field, field_validator


# ── Enums ─────────────────────────────────────────────────────────────────────

class UserRole(StrEnum):
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


# ── Pydantic model (validated, serialisable) ──────────────────────────────────

class User(BaseModel):
    """Represents an application user with validated fields."""

    id: uuid.UUID = Field(default_factory=uuid.uuid4, description="Unique identifier")
    name: str = Field(..., min_length=1, max_length=128, description="Full name")
    email: EmailStr = Field(..., description="Contact email (must be valid)")
    role: UserRole = Field(default=UserRole.VIEWER)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp of creation",
    )

    # ── Validators ────────────────────────────────────────────────────────────

    @field_validator("name")
    @classmethod
    def strip_and_title(cls, value: str) -> str:
        """Normalise name casing and remove leading/trailing whitespace."""
        return value.strip().title()

    # ── Class methods ─────────────────────────────────────────────────────────

    @classmethod
    def create(cls, name: str, email: str, role: UserRole = UserRole.VIEWER) -> Self:
        """
        Factory method — preferred way to construct a User.

        Args:
            name:  Full name of the user.
            email: Valid email address.
            role:  Access role (defaults to VIEWER).

        Returns:
            A fully validated User instance.

        Example:
            >>> user = User.create("Alice Smith", "alice@example.com")
            >>> user.role
            <UserRole.VIEWER: 'viewer'>
        """
        return cls(name=name, email=email, role=role)

    # ── Instance methods ──────────────────────────────────────────────────────

    def promote(self, new_role: UserRole) -> "User":
        """
        Return a new User with an updated role (immutable update pattern).

        Args:
            new_role: The role to assign.

        Returns:
            A copy of this user with the updated role.
        """
        return self.model_copy(update={"role": new_role})

    def deactivate(self) -> "User":
        """Return a deactivated copy of this user."""
        return self.model_copy(update={"is_active": False})

    def __str__(self) -> str:
        return f"User({self.name!r}, {self.email}, role={self.role})"


# ── Lightweight dataclass alternative ────────────────────────────────────────

@dataclass
class UserRecord:
    """
    Thin dataclass for read-only display / reporting purposes
    where Pydantic validation overhead is unnecessary.
    """

    id: uuid.UUID
    name: str
    email: str
    role: UserRole = UserRole.VIEWER
    tags: list[str] = field(default_factory=list)


# ── Repository stub ───────────────────────────────────────────────────────────

class UserRepository:
    """
    Thin in-memory store. Swap for a real DB implementation without
    changing callers — program to this interface.
    """

    def __init__(self) -> None:
        self._store: dict[uuid.UUID, User] = {}

    def save(self, user: User) -> User:
        """Persist a user and return it."""
        self._store[user.id] = user
        return user

    def get(self, user_id: uuid.UUID) -> User | None:
        """Retrieve a user by ID, or None if not found."""
        return self._store.get(user_id)

    def list_active(self) -> list[User]:
        """Return all active users."""
        return [u for u in self._store.values() if u.is_active]

    def delete(self, user_id: uuid.UUID) -> bool:
        """Remove a user. Returns True if it existed."""
        return self._store.pop(user_id, None) is not None
