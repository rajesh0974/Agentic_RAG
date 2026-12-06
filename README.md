# Agentic RAG

A full-stack, access-scoped RAG application with a FastAPI backend and a Next.js frontend.

## Project structure

```tex
Agentic-RAG/
|-- Backend/
|   |-- app/
|   |   |-- main.py            FastAPI application and route registration
|   |   |-- models.py          SQLAlchemy models
|   |   |-- core/              Configuration and database infrastructure
|   |   |-- auth/              Authentication and authorization feature
|   |   `-- rag/               RAG pipeline and API feature
|   |-- alembic/               Database migrations
|   |-- scripts/               Operational scripts
|   |-- tests/                 Backend test suite
|   |-- docs/                  Backend documentation
|   |-- postman/               API collections
|   |-- test_documents/        Local PDF fixtures
|   |-- main.py                Backward-compatible entry point
|   |-- requirements.txt       Python dependencies
|   `-- .env.example           Backend environment template
`-- frontend/
    |-- src/app/               Next.js App Router pages and styles
    |-- public/                Static assets
    |-- package.json           Frontend dependencies and scripts
    `-- .env.example           Frontend environment template
```

## Prerequisites

- Python 3.11+ with PostgreSQL and the pgvector extension
- Node.js 20+ and npm

## Backend setup

```powershell
cd Backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Update `Backend/.env`, then start the API:

```powershell
.\start_server.ps1
```

The API is available at `http://localhost:8000`; Swagger UI is at `http://localhost:8000/docs`.

Apply database migrations before starting:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe create_admin.py
```

## Frontend setup

```powershell
cd frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:3000`.

## Validation

Run the backend quality tests from the `Backend` directory:

```powershell
.\.venv\Scripts\python.exe -m unittest test_rag_quality.py
```

Build the frontend:

```powershell
npm run build
```


troubleshooting tip you know applies to the project.
