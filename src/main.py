"""
Application entry point.

Run with:
    python -m src.main
    # or (if installed via pyproject.toml scripts):
    my-project
"""

import structlog

from src.core.config import settings
from src.core.logging import configure_logging
from src.models.user import User, UserRepository, UserRole
from src.utils.helpers import slugify

log = structlog.get_logger(__name__)


def main() -> None:
    """Bootstrap and run the application."""
    configure_logging()

    log.info(
        "application_starting",
        name=settings.app_name,
        env=settings.app_env,
    )

    # ── Demo: use the domain model and utilities ──────────────────────────────
    repo = UserRepository()

    alice = User.create("alice smith", "alice@example.com", role=UserRole.EDITOR)
    repo.save(alice)

    bob = User.create("  Bob Jones  ", "bob@example.com")
    repo.save(bob)

    log.info("users_created", count=len(repo.list_active()))

    promoted = alice.promote(UserRole.ADMIN)
    repo.save(promoted)

    log.info(
        "user_promoted",
        user_id=str(promoted.id),
        slug=slugify(promoted.name),
        new_role=promoted.role,
    )

    log.info("application_ready")


if __name__ == "__main__":
    main()
