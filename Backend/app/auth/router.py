from app.push import notify_class
from fastapi import BackgroundTasks, APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, require_roles
from app.auth.schemas import AdminUserCreate, AccountStatusUpdate, ClassAssignmentUpdate, DashboardResponse, LoginRequest, NoticeCreate, NoticeResponse, RoleUpdate, StudentRegister, UserListResponse, UserResponse
from app.auth.sessions import Refresh, digest, sign_in
from app.auth.dependencies import authenticated_user
from app.models import AuthKey, PushDevice
from sqlalchemy import delete
from app.auth.service import create_class_notice, create_staff_user, list_class_users, list_department_users, list_users, list_visible_notices, register_student, update_account_status, update_class_assignment, update_user_role
from app.core.database import get_db
from app.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: StudentRegister, db: Session = Depends(get_db)):
    """Create a student account. The role is always assigned by the server."""
    return register_student(db, data)


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    return sign_in(db, data.email, data.password, data.remember)


@router.get("/me", response_model=UserResponse)
def profile(user: User = Depends(authenticated_user)):
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(data: Refresh | None = None, db: Session = Depends(get_db)):
    if data:
        db.execute(delete(PushDevice).where(PushDevice.session_id == digest(data.refresh_token)))
        db.execute(delete(AuthKey).where(AuthKey.digest == digest(data.refresh_token), AuthKey.purpose == "refresh"))
        db.commit()
    return None


@router.get("/admin-only")
def admin_only(user: User = Depends(require_roles("admin"))):
    return {"message": "Admin access granted", "user_id": user.id}


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(user: User = Depends(get_current_user)):
    features = {
        "student": ("Student dashboard", ["knowledge_assistant", "learning_resources", "announcements"]),
        "faculty": ("Faculty dashboard", ["knowledge_assistant", "academic_materials", "assignments", "notices"]),
        "class_coordinator": ("Class coordinator dashboard", ["class_notices", "class_assignments", "events", "announcements"]),
        "hod": ("HOD dashboard", ["department_reports", "department_documents", "faculty_management", "announcements"]),
        "admin": ("Admin dashboard", ["user_management", "role_management", "account_approval", "document_management", "system_settings"]),
    }
    title, permitted_features = features[user.role]
    return DashboardResponse(role=user.role, title=title, permitted_features=permitted_features)


@router.get("/admin/users", response_model=UserListResponse)
def admin_list_users(
    offset: int = 0,
    limit: int = 50,
    role: str | None = None,
    _: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    if offset < 0 or limit < 1 or limit > 100:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="offset must be non-negative and limit must be between 1 and 100")
    if role and role not in {"student", "faculty", "class_coordinator", "hod", "admin"}:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="Invalid role filter")
    users, total = list_users(db, offset, limit, role)
    return UserListResponse(users=users, total=total)


@router.post("/admin/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def admin_create_staff_user(
    data: AdminUserCreate,
    _: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    """Create a staff account. Public registration is restricted to students."""
    return create_staff_user(db, data)


@router.patch("/admin/users/{user_id}/role", response_model=UserResponse)
def admin_update_role(
    user_id: int,
    data: RoleUpdate,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    from fastapi import HTTPException
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if data.class_assignment is not None:
        user.class_assignment = data.class_assignment
    return update_user_role(db, user, data.role, admin)


@router.patch("/admin/users/{user_id}/status", response_model=UserResponse)
def admin_update_status(
    user_id: int,
    data: AccountStatusUpdate,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    from fastapi import HTTPException
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return update_account_status(db, user, data.is_active, admin)


@router.get("/hod/department", response_model=UserListResponse)
def hod_department_users(
    hod: User = Depends(require_roles("hod")),
    db: Session = Depends(get_db),
):
    users, total = list_department_users(db, hod)
    return UserListResponse(users=users, total=total)


@router.patch("/hod/users/{user_id}/class-assignment", response_model=UserResponse)
def hod_update_class_assignment(
    user_id: int,
    data: ClassAssignmentUpdate,
    hod: User = Depends(require_roles("hod")),
    db: Session = Depends(get_db),
):
    from fastapi import HTTPException
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.college != hod.college or user.department != hod.department:
        raise HTTPException(status_code=403, detail="You can only manage users in your department")
    if user.role not in {"faculty", "class_coordinator"}:
        raise HTTPException(status_code=403, detail="Only Faculty and Class Coordinator assignments can be managed")
    return update_class_assignment(db, user, data.class_assignment)


@router.get("/coordinator/class/users", response_model=UserListResponse)
def coordinator_class_users(
    coordinator: User = Depends(require_roles("class_coordinator")),
    db: Session = Depends(get_db),
):
    if not coordinator.class_assignment:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="Class Coordinator has no class assignment")
    users, total = list_class_users(db, coordinator)
    return UserListResponse(users=users, total=total)


@router.post("/coordinator/notices", response_model=NoticeResponse, status_code=status.HTTP_201_CREATED)
def coordinator_create_notice(
    data: NoticeCreate,
    tasks: BackgroundTasks,
    coordinator: User = Depends(require_roles("class_coordinator")),
    db: Session = Depends(get_db),
):
    notice = create_class_notice(db, coordinator, data.title, data.body, data.category, data.deadline)
    tasks.add_task(notify_class, notice.id)
    return notice


@router.get("/notices", response_model=list[NoticeResponse])
def notices(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list_visible_notices(db, user)
