"""Securely provision the initial Campus-IQ administrator from the server console."""
from getpass import getpass

from sqlalchemy import select

from app.auth.security import hash_password
from app.core.database import SessionLocal
from app.models import User


def required(prompt: str) -> str:
    value = input(prompt).strip()
    if not value:
        raise ValueError("All fields are required")
    return value


def main() -> None:
    print("Create Campus-IQ administrator")
    data = {
        "student_name": required("Full name: "),
        "reg_no": required("Employee/admin ID: "),
        "course": required("Course/area: "),
        "department": required("Department: "),
        "college": required("College: "),
        "phone": required("Phone: "),
        "email": required("Email: ").lower(),
    }
    password = getpass("Password (minimum 8 characters): ")
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters")

    db = SessionLocal()
    try:
        if db.scalar(select(User.id).where((User.email == data["email"]) | (User.reg_no == data["reg_no"]))):
            raise ValueError("Email or employee/admin ID is already registered")
        user = User(**data, hashed_password=hash_password(password), role="admin")
        db.add(user)
        db.commit()
        print(f"Admin account created: {user.email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
