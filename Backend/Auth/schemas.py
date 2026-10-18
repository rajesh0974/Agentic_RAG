from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StudentRegister(BaseModel):
    student_name: str = Field(min_length=2, max_length=150)
    reg_no: str = Field(min_length=2, max_length=100)
    course: str = Field(min_length=2, max_length=100)
    department: str = Field(min_length=2, max_length=100)
    college: str = Field(min_length=2, max_length=200)
    phone: str = Field(min_length=7, max_length=30, pattern=r"^[0-9+() -]+$")
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("student_name", "reg_no", "course", "department", "college", "phone")
    @classmethod
    def strip_required_values(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("must be a valid email address")
        return value


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str) -> str:
        return value.strip().lower()


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_name: str
    reg_no: str
    course: str
    department: str
    college: str
    phone: str
    email: str
    role: str
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


Role = Literal["student", "faculty", "class_coordinator", "hod", "admin"]


class RoleUpdate(BaseModel):
    role: Role


class AccountStatusUpdate(BaseModel):
    is_active: bool


class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int


class DashboardResponse(BaseModel):
    role: Role
    title: str
    permitted_features: list[str]
