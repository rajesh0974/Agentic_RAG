from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.schemas import AdminUserCreate, StudentRegister
from app.auth.security import hash_password, verify_password
from app.models import Notice, User, WorkspaceEntry


def register_student(db: Session, data: StudentRegister) -> User:
    return create_user(db, data, "student")


def create_staff_user(db: Session, data: AdminUserCreate) -> User:
    if data.role == "class_coordinator" and not data.class_assignment:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Class Coordinators must have a class assignment")
    return create_user(db, data, data.role)


def create_user(db: Session, data: StudentRegister | AdminUserCreate, role: str) -> User:
    email_exists = db.scalar(select(User.id).where(User.email == data.email))
    reg_no_exists = db.scalar(select(User.id).where(User.reg_no == data.reg_no))
    if email_exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists")
    if reg_no_exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this registration number already exists")

    user = User(**data.model_dump(exclude={"password", "role"}), hashed_password=hash_password(data.password), role=role, must_change_password=isinstance(data, AdminUserCreate))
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
    if user.role == "admin" and user.is_active and role != "admin":
        active_admins = db.scalar(select(func.count()).select_from(User).where(User.role == "admin", User.is_active.is_(True)))
        if active_admins <= 1:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one active Administrator account is required")
        if user.id == actor.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Administrators cannot remove their own admin role")
    if role == "class_coordinator" and not user.class_assignment:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Class Coordinators must have a class assignment")
    user.role = role
    db.commit()
    db.refresh(user)
    return user


def update_account_status(db: Session, user: User, is_active: bool, actor: User) -> User:
    if user.role == "admin" and user.is_active and not is_active:
        active_admins = db.scalar(select(func.count()).select_from(User).where(User.role == "admin", User.is_active.is_(True)))
        if active_admins <= 1:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one active Administrator account is required")
        if user.id == actor.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Administrators cannot deactivate their own account")
    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return user


def update_class_assignment(db: Session, user: User, class_assignment: str) -> User:
    user.class_assignment = class_assignment
    db.commit()
    db.refresh(user)
    return user


def list_department_users(db: Session, user: User) -> tuple[list[User], int]:
    statement = select(User).where(User.college == user.college, User.department == user.department)
    users = list(db.scalars(statement.order_by(User.id)))
    return users, len(users)


def list_class_users(db: Session, user: User) -> tuple[list[User], int]:
    statement = select(User).where(
        User.college == user.college,
        User.department == user.department,
        User.class_assignment == user.class_assignment,
    )
    users = list(db.scalars(statement.order_by(User.id)))
    return users, len(users)


def create_class_notice(db: Session, coordinator: User, title: str, body: str, category: str = 'Notice', deadline=None) -> Notice:
    if not coordinator.class_assignment:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Class Coordinator has no class assignment")
    notice = Notice(
        title=title,
        body=body,
        college=coordinator.college,
        department=coordinator.department,
        class_assignment=coordinator.class_assignment,
        created_by=coordinator.id,
    )
    if category in ("Assignment", "Workshop", "Seminar") and not deadline:
        raise HTTPException(422, "A deadline or start time is required for this notice type")
    db.add(notice)
    if deadline:
        db.flush()
        db.add(WorkspaceEntry(user_id=coordinator.id, kind="event", data={
            "title": title, "starts": deadline.isoformat(), "category": category, "notice_id": notice.id,
            "college": notice.college, "department": notice.department, "class_assignment": notice.class_assignment
        }))
    db.commit()
    db.refresh(notice)
    return notice


def list_visible_notices(db: Session, user: User) -> list[Notice]:
    statement = select(Notice).where(Notice.college == user.college)
    if user.role in {"student", "class_coordinator"}:
        statement = statement.where(Notice.department == user.department, Notice.class_assignment == user.class_assignment)
    elif user.role in {"faculty", "hod"}:
        statement = statement.where(Notice.department == user.department)
    return list(db.scalars(statement.order_by(Notice.created_at.desc())))
