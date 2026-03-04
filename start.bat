@echo off
echo === Legal Communications Engine ===
echo.

REM Check for Python
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python 3 is required but not found.
    echo Install Python 3.11+ from https://python.org
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -e . --quiet

REM Create templates if they don't exist
if not exist "templates\breach_cure_notice.docx" (
    echo Creating document templates...
    python scripts\create_templates.py
)

REM Start API server in background
echo.
echo Starting API server on http://localhost:8000 ...
start /B uvicorn api.main:app --host 127.0.0.1 --port 8000

REM Wait for API
echo Waiting for API...
timeout /t 5 /nobreak >nul

REM Start Streamlit frontend
echo Starting frontend on http://localhost:8501 ...
start /B streamlit run lce_frontend\app.py --server.port 8501 --server.headless true

echo.
echo ===================================
echo   Legal Communications Engine
echo   Frontend: http://localhost:8501
echo   API Docs: http://localhost:8000/docs
echo ===================================
echo.
echo Press Ctrl+C to stop all services.

REM Open browser
timeout /t 3 /nobreak >nul
start http://localhost:8501

pause
