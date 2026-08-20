@echo off
echo.
echo  MamaGuide -- Maternal Health Protection System
echo ==================================================

REM Check if .env exists
if not exist .env (
    echo  No .env file found. Copying from .env.example...
    copy .env.example .env
    echo  Please open .env and fill in your API keys, then run this script again.
    pause
    exit /b 1
)

REM Install dependencies
echo  Installing dependencies...
pip install -r requirements.txt

echo.
echo  Starting server at http://localhost:8000
echo  Press Ctrl+C to stop.
echo.

python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
pause
