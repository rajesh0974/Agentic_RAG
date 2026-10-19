from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database import get_db, test_connection
from Auth.router import router as auth_router
from rag_router import router as rag_router

app = FastAPI(
    title="Campus-IQ API",
    description="Agentic RAG-Based College Knowledge Assistant",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(rag_router)


@app.get("/")
def home():
    return {
        "message": "Campus-IQ API is running",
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
