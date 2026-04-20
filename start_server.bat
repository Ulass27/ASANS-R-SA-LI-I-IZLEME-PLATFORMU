@echo off
setlocal

REM Prefer the local virtual environment if it exists.
if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
) else (
    set "PYTHON_EXE=python"
)

echo Starting FastAPI server...
echo URL: http://127.0.0.1:8000
echo.

%PYTHON_EXE% -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
