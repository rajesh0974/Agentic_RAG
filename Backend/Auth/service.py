from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from Auth.schemas import StudentRegister
from Auth.security import hash_password, verify_password
from models import User


def register_student(db: Session, data: StudentRegister) -> User:
    email_exists = db.scalar(select(User.id).where(User.email == data.email))
    reg_no_exists = db.scalar(select(User.id).where(User.reg_no == data.reg_no))
    if email_exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists")
    if reg_no_exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this registration number already exists")

    user = User(**data.model_dump(exclude={"password"}), hashed_password=hash_password(data.password), role="student")
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email or registration number is already registered")
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password", headers={"WWW-Authenticate": "Bearer"})
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This account is inactive")
    return user


def list_users(db: Session, offset: int, limit: int, role: str | None = None) -> tuple[list[User], int]:
    statement = select(User)
    count_statement = select(User.id)
    if role:
        statement = statement.where(User.role == role)
        count_statement = count_statement.where(User.role == role)
    users = list(db.scalars(statement.order_by(User.id).offset(offset).limit(limit)))
    total = len(list(db.scalars(count_statement)))
    return users, total


def update_user_role(db: Session, user: User, role: str, actor: User) -> User:
    if user.id == actor.id and role != "admin":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Administrators cannot remove their own admin role")
    user.role = role
    db.commit()
    db.refresh(user)
    return user


def update_account_status(db: Session, user: User, is_active: bool, actor: User) -> User:
    if user.id == actor.id and not is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Administrators cannot deactivate their own account")
    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return user
