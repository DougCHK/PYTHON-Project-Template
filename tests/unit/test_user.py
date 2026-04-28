"""
Unit tests for src/models/user.py.
"""

import uuid

import pytest
from pydantic import ValidationError

from src.models.user import User, UserRepository, UserRole


class TestUser:
    def test_create_defaults(self):
        user = User.create("Alice Smith", "alice@example.com")
        assert user.name == "Alice Smith"
        assert user.email == "alice@example.com"
        assert user.role == UserRole.VIEWER
        assert user.is_active is True
        assert isinstance(user.id, uuid.UUID)

    def test_name_normalisation(self):
        # Validator should title-case and strip whitespace
        user = User.create("  bob jones  ", "bob@example.com")
        assert user.name == "Bob Jones"

    def test_invalid_email_raises(self):
        with pytest.raises(ValidationError):
            User.create("Alice", "not-an-email")

    def test_empty_name_raises(self):
        with pytest.raises(ValidationError):
            User.create("", "alice@example.com")

    def test_promote_returns_new_instance(self):
        user = User.create("Alice", "a@b.com")
        admin = user.promote(UserRole.ADMIN)
        assert admin.role == UserRole.ADMIN
        assert user.role == UserRole.VIEWER  # original unchanged

    def test_deactivate_returns_new_instance(self):
        user = User.create("Alice", "a@b.com")
        inactive = user.deactivate()
        assert inactive.is_active is False
        assert user.is_active is True  # original unchanged

    def test_str_representation(self):
        user = User.create("Alice Smith", "alice@example.com")
        assert "Alice Smith" in str(user)
        assert "alice@example.com" in str(user)


class TestUserRepository:
    def setup_method(self):
        self.repo = UserRepository()

    def test_save_and_get(self):
        user = User.create("Alice", "alice@example.com")
        self.repo.save(user)
        fetched = self.repo.get(user.id)
        assert fetched == user

    def test_get_missing_returns_none(self):
        assert self.repo.get(uuid.uuid4()) is None

    def test_list_active_excludes_inactive(self):
        alice = User.create("Alice", "alice@example.com")
        bob = User.create("Bob", "bob@example.com")
        self.repo.save(alice)
        self.repo.save(bob.deactivate())

        active = self.repo.list_active()
        assert len(active) == 1
        assert active[0].name == "Alice"

    def test_delete_existing(self):
        user = User.create("Alice", "alice@example.com")
        self.repo.save(user)
        assert self.repo.delete(user.id) is True
        assert self.repo.get(user.id) is None

    def test_delete_missing_returns_false(self):
        assert self.repo.delete(uuid.uuid4()) is False
