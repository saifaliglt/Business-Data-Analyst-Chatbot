@echo off
echo ========================================
echo Starting Business Analyst Chatbot
echo ========================================
echo.
echo This will start BOTH backend and frontend
echo.
echo Press any key to continue...
pause >nul

echo.
echo [1/2] Starting Backend Server...
echo.
start "Backend Server" cmd /k "python -m uvicorn api.main:app --reload --port 8000 --host 127.0.0.1"

echo Waiting 5 seconds for backend to start...
timeout /t 5 /nobreak >nul

echo.
echo [2/2] Starting Frontend...
echo.
start "Frontend" cmd /k "streamlit run frontend/app.py"

echo.
echo ========================================
echo Both services are starting!
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:8501
echo.
echo Two new windows will open - keep them running!
echo.
echo Press any key to exit this window...
pause >nul

