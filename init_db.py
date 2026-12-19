#!/usr/bin/env python3
"""Create the tables and ensure the default admin user exists."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from core.config import ADMIN_EMAIL, ADMIN_PASSWORD
from core.database import Base, SessionLocal, engine
from core.security import hash_password
from models.user import User
from models.threat import Threat  # noqa: F401
from models.report import Report  # noqa: F401
from models import extended  # noqa: F401  (registers Alert, Incident, IOC, and friends)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    print("Database tables are ready")

    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == ADMIN_EMAIL).first()
        if admin:
            print(f"Admin user already exists: {ADMIN_EMAIL}")
            return

        db.add(
            User(
                name="System Administrator",
                email=ADMIN_EMAIL,
                hashed_password=hash_password(ADMIN_PASSWORD),
                role="superadmin",
                is_active=True,
                is_verified=True,
            )
        )
        db.commit()
        print(f"Created admin user: {ADMIN_EMAIL}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    print("Database initialization complete")
