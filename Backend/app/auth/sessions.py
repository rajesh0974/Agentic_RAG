"""Password recovery, rate limiting and revocable browser sessions."""
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import hashlib
import secrets
import smtplib
from urllib.parse import urlencode

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.auth.dependencies import authenticated_user, bearer_scheme
from app.auth.security import create_access_token, hash_password, verify_password
from app.core.config import settings
from app.core.database import get_db
from app.models import AuthKey, LoginLimit, PushDevice, User

router = APIRouter(prefix="/auth", tags=["Sessions"])


def now():
    return datetime.now(timezone.utc)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def lookup(identifier):
    value = identifier.strip()
    return User.email == value.lower() if "@" in value else User.reg_no == value


def issue_key(db, user, purpose, expires):
    raw = secrets.token_urlsafe(48)
    db.add(AuthKey(digest=digest(raw), user_id=user.id, purpose=purpose, expires=expires))
    return raw


def tokens(db, user, expires, previous=None):
    refresh = issue_key(db, user, "refresh", expires)
    if previous:
        db.execute(update(PushDevice).where(PushDevice.session_id == previous).values(session_id=digest(refresh)))
    access = create_access_token(user.id, user.role, digest(refresh))
    db.commit()
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "refresh_expires_in": max(0, int((expires-now()).total_seconds())),
            "role": user.role, "must_change_password": user.must_change_password}


def sign_in(db, identifier, password, remember):
    user = db.scalar(select(User).where(lookup(identifier)))
    key = digest(user.email if user else identifier.strip().lower())
    instant = now()
    db.execute(insert(LoginLimit).values(key=key, attempts=0, expires=instant).on_conflict_do_nothing())
    limit = db.scalar(select(LoginLimit).where(LoginLimit.key == key).with_for_update())
    if limit.expires <= instant:
        limit.attempts = 0
    if limit.attempts >= 5:
        raise HTTPException(429, "Too many attempts", headers={"Retry-After": str(max(1, int((limit.expires-instant).total_seconds())))})
    if not user or not verify_password(password, user.hashed_password):
        limit.attempts += 1
        limit.expires = instant + timedelta(minutes=15)
        db.commit()
        if limit.attempts >= 5:
            raise HTTPException(429, "Too many attempts", headers={"Retry-After": "900"})
        raise HTTPException(401, "Incorrect identifier or password")
    if not user.is_active:
        raise HTTPException(403, "Account is inactive")
    db.delete(limit)
    return tokens(db, user, instant + (timedelta(days=30) if remember else timedelta(hours=8)))


class Refresh(BaseModel):
    refresh_token: str = Field(max_length=256)


@router.post("/refresh")
def refresh(data: Refresh, db: Session = Depends(get_db)):
    key = db.scalar(select(AuthKey).where(AuthKey.digest == digest(data.refresh_token),
                                          AuthKey.purpose == "refresh", AuthKey.expires > now()).with_for_update())
    if not key:
        raise HTTPException(401, "Session expired")
    user = db.get(User, key.user_id)
    if not user or not user.is_active:
        raise HTTPException(401, "Account unavailable")
    expires = key.expires
    db.delete(key)
    return tokens(db, user, expires, key.digest)


def current_session_id(credentials=Depends(bearer_scheme)):
    import jwt
    if not credentials:
        raise HTTPException(401, "Session expired")
    try:
        return jwt.decode(credentials.credentials, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])["sid"]
    except (KeyError, jwt.PyJWTError):
        raise HTTPException(401, "Session expired")


@router.get("/sessions")
def sessions(user: User = Depends(authenticated_user), sid=Depends(current_session_id), db: Session = Depends(get_db)):
    keys = db.scalars(select(AuthKey).where(AuthKey.user_id == user.id, AuthKey.purpose == "refresh", AuthKey.expires > now()))
    return [{"current": key.digest == sid, "expires": key.expires} for key in keys]


@router.post("/sessions/close-others")
def close_others(user: User = Depends(authenticated_user), sid=Depends(current_session_id), db: Session = Depends(get_db)):
    db.execute(delete(PushDevice).where(PushDevice.user_id == user.id, PushDevice.session_id != sid))
    db.execute(delete(AuthKey).where(AuthKey.user_id == user.id, AuthKey.purpose == "refresh", AuthKey.digest != sid))
    db.commit()
    return {"closed": True}


@router.post("/sessions/extend")
def extend(user: User = Depends(authenticated_user), sid=Depends(current_session_id), db: Session = Depends(get_db)):
    key = db.scalar(select(AuthKey).where(AuthKey.digest == sid, AuthKey.user_id == user.id, AuthKey.purpose == "refresh").with_for_update())
    if not key or key.expires <= now():
        raise HTTPException(401, "Session expired")
    key.expires = max(key.expires, now()+timedelta(hours=8))
    db.commit()
    return {"expires": key.expires}


class Forgot(BaseModel):
    identifier: str = Field(min_length=2, max_length=255)


class Password(BaseModel):
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def strength(cls, value):
        if not (any(c.isupper() for c in value) and any(c.islower() for c in value) and any(c.isdigit() for c in value)):
            raise ValueError("Include upper and lower case letters and a number")
        return value


class Reset(Password):
    token: str = Field(min_length=1, max_length=256)


class Change(Password):
    current_password: str = Field(max_length=128)


def send_link(email, token):
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = settings.SMTP_FROM, email, "Reset your campus password"
    message.set_content(settings.PUBLIC_APP_URL.rstrip("/") + "/reset-password?" + urlencode({"token": token}))
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as smtp:
        smtp.starttls()
        if settings.SMTP_USER:
            smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        smtp.send_message(message)


@router.post("/forgot-password", status_code=202)
def forgot(data: Forgot, tasks: BackgroundTasks, db: Session = Depends(get_db)):
    if not settings.SMTP_HOST or not settings.SMTP_FROM:
        raise HTTPException(503, "Email recovery is unavailable. Contact your campus administrator.")
    user = db.scalar(select(User).where(lookup(data.identifier), User.is_active.is_(True)).with_for_update())
    if user:
        recent = db.scalar(select(AuthKey.digest).where(AuthKey.user_id == user.id, AuthKey.purpose == "reset",
                                                      AuthKey.expires > now() + timedelta(minutes=14)))
        if not recent:
            token = issue_key(db, user, "reset", now()+timedelta(minutes=15))
            db.commit()
            tasks.add_task(send_link, user.email, token)
    return {"message": "If the account exists, check the registered email for a reset link."}


def update_password(db, user, password):
    db.execute(delete(PushDevice).where(PushDevice.user_id == user.id))
    user.hashed_password = hash_password(password)
    user.must_change_password = False
    db.execute(delete(AuthKey).where(AuthKey.user_id == user.id))
    db.commit()
    return {"message": "Password updated. Sign in again."}


@router.post("/reset-password")
def reset(data: Reset, db: Session = Depends(get_db)):
    key = db.scalar(select(AuthKey).where(AuthKey.digest == digest(data.token), AuthKey.purpose == "reset",
                                         AuthKey.expires > now()).with_for_update())
    if not key:
        raise HTTPException(400, "This reset link has expired. Request a new one.")
    return update_password(db, db.get(User, key.user_id), data.new_password)


@router.post("/change-password")
def change(data: Change, user: User = Depends(authenticated_user), db: Session = Depends(get_db)):
    if not verify_password(data.current_password, user.hashed_password):
        raise HTTPException(400, "Current password is incorrect")
    if data.current_password == data.new_password:
        raise HTTPException(422, "Choose a different password")
    return update_password(db, user, data.new_password)

