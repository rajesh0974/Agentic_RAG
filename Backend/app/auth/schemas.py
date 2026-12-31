from datetime import datetime
from typing import Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator


Role = Literal["student", "faculty", "class_coordinator", "hod", "admin"]
StaffRole = Literal["faculty", "class_coordinator", "hod"]


class AccountDetails(BaseModel):
    student_name: str = Field(min_length=2, max_length=150)
    reg_no: str = Field(min_length=2, max_length=100)
    course: str = Field(min_length=2, max_length=100)
    department: str = Field(min_length=2, max_length=100)
    college: str = Field(min_length=2, max_length=200)
    class_assignment: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str = Field(min_length=7, max_length=30, pattern=r"^[0-9+() -]+$")
    email: str = Field(min_length=3, max_length=255)

    @field_validator("student_name", "reg_no", "course", "department", "college", "phone", "class_assignment")
    @classmethod
    def strip_values(cls, value: str | None) -> str | None:
        if value is None:
            return value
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


class StudentRegister(AccountDetails):
    password: str = Field(min_length=8, max_length=128)


class AdminUserCreate(AccountDetails):
    password: str = Field(min_length=8, max_length=128)
    role: StaffRole


class LoginRequest(BaseModel):
    remember: bool = False
    email: str = Field(min_length=2, max_length=255, validation_alias=AliasChoices("identifier", "email"))
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str) -> str:
        return value.strip()


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_name: str
    reg_no: str
    course: str
    department: str
    college: str
    class_assignment: str | None
    phone: str
    email: str
    role: str
    must_change_password: bool
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RoleUpdate(BaseModel):
    role: Role
    class_assignment: str | None = Field(default=None, min_length=2, max_length=100)

    @field_validator("class_assignment")
    @classmethod
    def strip_class_assignment(cls, value: str | None) -> str | None:
        return AccountDetails.strip_values(value)


class AccountStatusUpdate(BaseModel):
    is_active: bool


class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int


class DashboardResponse(BaseModel):
    role: Role
    title: str
    permitted_features: list[str]


class ClassAssignmentUpdate(BaseModel):
    class_assignment: str = Field(min_length=2, max_length=100)

    @field_validator("class_assignment")
    @classmethod
    def strip_class_assignment(cls, value: str) -> str:
        cleaned_value = AccountDetails.strip_values(value)
        if cleaned_value is None:
            raise ValueError("must not be blank")
        return cleaned_value


class NoticeCreate(BaseModel):
    category: Literal["Notice", "Announcement", "Timetable", "Assignment", "Workshop", "Seminar"] = "Notice"
    deadline: datetime | None = None
    title: str = Field(min_length=2, max_length=200)
    body: str = Field(min_length=1, max_length=10_000)

    @field_validator("title", "body")
    @classmethod
    def strip_values(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class NoticeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    body: str
    college: str
    department: str
    class_assignment: str
    created_by: int
    created_at: datetime
