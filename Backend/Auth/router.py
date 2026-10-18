from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from Auth.dependencies import get_current_user, require_roles
from Auth.schemas import AccountStatusUpdate, DashboardResponse, LoginRequest, RoleUpdate, StudentRegister, TokenResponse, UserListResponse, UserResponse
from Auth.security import create_access_token
from Auth.service import authenticate_user, list_users, register_student, update_account_status, update_user_role
from database import get_db
from models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: StudentRegister, db: Session = Depends(get_db)):
    """Create a student account. The role is always assigned by the server."""
    return register_student(db, data)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, data.email, data.password)
    return TokenResponse(access_token=create_access_token(user.id, user.role))


@router.get("/me", response_model=UserResponse)
def profile(user: User = Depends(get_current_user)):
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout():
    """JWT logout is client-side until token revocation is introduced."""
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
