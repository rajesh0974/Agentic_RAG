param(
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Virtual environment not found. Run: py -m venv .venv; .\.venv\Scripts\python.exe -m pip install -r requirements.txt"
}

& $python -c "import passlib, uvicorn"
if ($LASTEXITCODE -ne 0) {
    throw "Dependencies are missing. Run: .\.venv\Scripts\python.exe -m pip install -r requirements.txt"
}

& $python -m uvicorn main:app --host 127.0.0.1 --port $Port --reload
