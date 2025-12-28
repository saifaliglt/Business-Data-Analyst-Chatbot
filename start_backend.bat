@echo off
echo ========================================
echo Starting FastAPI Backend Server
echo ========================================
echo.
echo Checking if port 8000 is available...
netstat -ano | findstr :8000 >nul
if %errorlevel% == 0 (
    echo [ERROR] Port 8000 is already in use!
    echo Please close the application using port 8000 or use a different port.
    echo.
    pause
    exit /b 1
)
echo Port 8000 is available.
echo.
echo Starting server on http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.
python -m uvicorn api.main:app --reload --port 8000 --host 127.0.0.1
pause

