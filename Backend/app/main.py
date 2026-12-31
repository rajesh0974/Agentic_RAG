from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db, test_connection
from app.core.config import settings
from app.auth.router import router as auth_router
from app.rag.router import router as rag_router

app = FastAPI(
    title="Verity Campus RAG API",
    description="Hallucination-resistant, evidence-grounded college knowledge assistant",
    version="2.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.FRONTEND_ORIGINS.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.auth.sessions import router as sessions_router
from app.workspace import router as workspace_router

from app.push import router as push_router

from app.administration import router as administration_router

app.include_router(administration_router)
from app.classroom import router as classroom_router

app.include_router(classroom_router)
app.include_router(push_router)
app.include_router(workspace_router)
app.include_router(sessions_router)
app.include_router(auth_router)
app.include_router(rag_router)


@app.get("/")
def home():
    return {
        "message": "Verity Campus RAG API is running",
        "docs": "/docs",
        "database_health": "/health/db",
    }


@app.get("/health/db")
def database_health():
    try:
        result = test_connection()
        return {
            "status": "connected",
            "database": result["database_name"],
            "username": result["username"],
            "postgres_version": result["postgres_version"],
            "pgvector_version": result["pgvector_version"],
        }
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed. Check your .env and PostgreSQL server.",
        )


@app.get("/health/db/session-test")
def database_session_test(db: Session = Depends(get_db)):
    try:
        result = db.execute(
            text("SELECT current_database()")
        ).scalar_one()

        return {
            "status": "connected",
            "database": result,
        }
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database query failed.",
        )
