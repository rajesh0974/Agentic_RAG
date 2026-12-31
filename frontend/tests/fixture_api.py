"""Serve a loopback-only test API using a single rolled-back database transaction."""

import sys
from pathlib import Path
from threading import Lock
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Backend"))
import uvicorn
from sqlalchemy.orm import Session
from app.main import app
from app.core.database import engine, get_db
from app.auth.security import hash_password
from app.models import User


def main():
    # Uncommitted users exist only on this test connection.
    with engine.connect() as connection:
        transaction = connection.begin()
        lock = Lock()
        def database():
            with lock, Session(bind=connection, join_transaction_mode="create_savepoint") as db:
                yield db
        app.dependency_overrides[get_db] = database
        with Session(bind=connection, join_transaction_mode="create_savepoint") as db:
            for role in ("student", "faculty", "hod", "class_coordinator", "admin"):
                db.add(User(email=f"e2e-{role}@example.invalid", reg_no="E2E-"+role, student_name=role,
                            college="Test Campus", department="Testing", course="QA", phone="12345678",
                            class_assignment="Test Class", role=role, hashed_password=hash_password("CampusTest123")))
            db.commit()
        try:
            uvicorn.run(app, host="127.0.0.1", port=18861, access_log=False)
        finally:
            transaction.rollback()


if __name__ == "__main__":
    main()

