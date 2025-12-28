# How to Start the Backend Server

## Quick Start

### Option 1: Using Batch File (Windows)
Double-click `start_backend.bat`

### Option 2: Using Command Line
```bash
python -m uvicorn api.main:app --reload --port 8000
```

### Option 3: Using Python Module
```bash
python -m uvicorn api.main:app --reload --port 8000 --host 127.0.0.1
```

## Step-by-Step Instructions

1. **Open a Terminal/Command Prompt**
   - Press `Win + R`, type `cmd`, press Enter
   - Or open PowerShell

2. **Navigate to Project Directory**
   ```bash
   cd "C:\Upwork\MVP for Proposal"
   ```

3. **Start the Backend Server**
   ```bash
   python -m uvicorn api.main:app --reload --port 8000
   ```

4. **Wait for Success Message**
   You should see:
   ```
   INFO:     Started server process [XXXX]
   INFO:     Waiting for application startup.
   [OK] Application initialized successfully
   INFO:     Application startup complete.
   INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
   ```

5. **Keep This Terminal Open**
   - The server must stay running
   - Don't close this terminal
   - Press `Ctrl+C` to stop the server

## Verify Server is Running

Open your browser and visit:
- **Health Check**: http://localhost:8000/health
- **API Docs**: http://localhost:8000/docs

You should see a JSON response or the API documentation page.

## Troubleshooting

### Port Already in Use
**Error**: `[Errno 10048] error while attempting to bind on address`

**Solution**:
1. Find what's using port 8000:
   ```bash
   netstat -ano | findstr :8000
   ```
2. Kill the process or use a different port:
   ```bash
   python -m uvicorn api.main:app --reload --port 8001
   ```
   Then update `frontend/app.py` line 21: `API_URL = "http://localhost:8001"`

### Database Not Found
**Error**: `FileNotFoundError: Database not found`

**Solution**:
```bash
python data/generate_sample_data.py
```

### Import Errors
**Error**: `ModuleNotFoundError`

**Solution**:
```bash
pip install -r requirements.txt
```

## Running Both Frontend and Backend

You need **TWO terminals**:

**Terminal 1 - Backend:**
```bash
python -m uvicorn api.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
streamlit run frontend/app.py
```

## Quick Reference

| Service | URL | Command |
|---------|-----|---------|
| Backend API | http://localhost:8000 | `uvicorn api.main:app --reload --port 8000` |
| API Docs | http://localhost:8000/docs | (automatic) |
| Frontend | http://localhost:8501 | `streamlit run frontend/app.py` |

