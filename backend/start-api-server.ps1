# Start FastAPI Server for Multi-Agent Analysis System
# Run this script in a dedicated PowerShell terminal

Write-Host "🌐 Starting FastAPI Analysis API Server" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan

# Check if virtual environment exists
if (-Not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "   Please run: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
Write-Host "📦 Activating virtual environment..." -ForegroundColor Green
& ".\venv\Scripts\Activate.ps1"

# Check if main.py exists
if (-Not (Test-Path ".\main.py")) {
    Write-Host "❌ main.py not found!" -ForegroundColor Red
    Write-Host "   Make sure you're in the backend directory" -ForegroundColor Yellow
    exit 1
}

# Check if Celery workers are running (optional check)
Write-Host "🔍 Checking Celery workers..." -ForegroundColor Green
$redisCheck = redis-cli ping 2>&1
if ($redisCheck -ne "PONG") {
    Write-Host "⚠️  Warning: Redis is not running" -ForegroundColor Yellow
    Write-Host "   Analysis features will be unavailable" -ForegroundColor Yellow
} else {
    Write-Host "✅ Redis is running" -ForegroundColor Green
}

Write-Host ""
Write-Host "🚀 Starting FastAPI server..." -ForegroundColor Cyan
Write-Host "   API will be available at:" -ForegroundColor Gray
Write-Host "   - Main: http://localhost:8000" -ForegroundColor Green
Write-Host "   - Docs: http://localhost:8000/api/v1/docs" -ForegroundColor Green
Write-Host "   - Health: http://localhost:8000/health" -ForegroundColor Green
Write-Host ""
Write-Host "   Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start FastAPI with auto-reload
python main.py

# If server exits
Write-Host ""
Write-Host "👋 FastAPI server stopped" -ForegroundColor Yellow
