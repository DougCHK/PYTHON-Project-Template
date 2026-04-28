"""
Integration tests: exercise multiple components together.

These tests focus on behaviour that spans more than one module.
In a real project you might spin up a test database or mock external services here.
"""

import pytest

from src.models.user import User, UserRepository, UserRole
from src.utils.helpers import slugify


class TestUserWorkflow:
    """
    A full create → promote → deactivate → query lifecycle.
    """

    def setup_method(self):
        self.repo = UserRepository()

    def test_full_lifecycle(self):
        # Create
        user = User.create("charlie brown", "charlie@example.com")
        self.repo.save(user)

        # Verify persistence
        fetched = self.repo.get(user.id)
        assert fetched is not None
        assert fetched.name == "Charlie Brown"  # normalised

        # Promote
        admin = fetched.promote(UserRole.ADMIN)
        self.repo.save(admin)

        assert self.repo.get(user.id).role == UserRole.ADMIN  # type: ignore[union-attr]

        # Deactivate
        inactive = admin.deactivate()
        self.repo.save(inactive)

        # Should no longer appear in active listing
        active = self.repo.list_active()
        assert all(u.id != user.id for u in active)

    def test_slug_derived_from_user_name(self):
        user = User.create("Dèsirée Müller", "d@example.com")
        slug = slugify(user.name)
        # Should be ASCII-safe
        assert slug.isascii()
        assert " " not in slug

    def test_multiple_users_active_listing(self):
        users = [
            User.create(f"User {i}", f"user{i}@example.com")
            for i in range(5)
        ]
        # Deactivate the last one
        users[-1] = users[-1].deactivate()

        for u in users:
            self.repo.save(u)

        active = self.repo.list_active()
        assert len(active) == 4
