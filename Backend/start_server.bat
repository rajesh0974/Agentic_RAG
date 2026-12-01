@echo off
setlocal

cd /d "%~dp0"
set "PORT=%~1"
if "%PORT%"=="" set "PORT=8000"
set "PYTHON=.venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    echo Virtual environment not found.
    echo Run: py -m venv .venv
    echo Then run: .venv\Scripts\python.exe -m pip install -r requirements.txt
    exit /b 1
)

"%PYTHON%" -c "import passlib, uvicorn"
if errorlevel 1 (
    echo Dependencies are missing.
    echo Run: .venv\Scripts\python.exe -m pip install -r requirements.txt
    exit /b 1
)

"%PYTHON%" -m uvicorn main:app --host 127.0.0.1 --port %PORT% --reload
