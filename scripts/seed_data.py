#!/usr/bin/env python
"""
Seed script: populate the app with sample data for local development.

Usage:
    python scripts/seed_data.py
    python scripts/seed_data.py --count 20
"""

import argparse
import sys
from pathlib import Path

# Make sure src/ is importable when running from the project root
sys.path.insert(0, str(Path(__file__).parent.parent))

import structlog

from src.core.config import settings
from src.core.logging import configure_logging
from src.models.user import User, UserRepository, UserRole

log = structlog.get_logger(__name__)

SAMPLE_USERS = [
    ("Alice Admin", "alice@example.com", UserRole.ADMIN),
    ("Bob Editor", "bob@example.com", UserRole.EDITOR),
    ("Carol Viewer", "carol@example.com", UserRole.VIEWER),
]


def seed(count: int = 3) -> None:
    """Create *count* sample users and persist them."""
    if settings.is_production:
        log.error("seed_refused", reason="never run seed scripts in production")
        sys.exit(1)

    repo = UserRepository()
    created = 0

    for name, email, role in SAMPLE_USERS[:count]:
        user = User.create(name, email, role)
        repo.save(user)
        log.info("user_seeded", name=user.name, role=user.role)
        created += 1

    log.info("seeding_complete", total=created)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed the database with sample data.")
    parser.add_argument("--count", type=int, default=3, help="Number of users to create")
    return parser.parse_args()


if __name__ == "__main__":
    configure_logging()
    args = parse_args()
    seed(count=args.count)
