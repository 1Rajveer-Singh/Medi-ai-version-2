# Start Celery Workers for Multi-Agent Analysis System
# Run this script in a dedicated PowerShell terminal

Write-Host "🔧 Starting Celery Workers for Multi-Agent Analysis" -ForegroundColor Cyan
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

# Check if Redis is running
Write-Host "🔍 Checking Redis connection..." -ForegroundColor Green
$redisCheck = redis-cli ping 2>&1
if ($redisCheck -ne "PONG") {
    Write-Host "❌ Redis is not running!" -ForegroundColor Red
    Write-Host "   Please start Redis first:" -ForegroundColor Yellow
    Write-Host "   - Windows: redis-server" -ForegroundColor Yellow
    Write-Host "   - Docker: docker run -d -p 6379:6379 redis:7-alpine" -ForegroundColor Yellow
    exit 1
}
Write-Host "✅ Redis is running" -ForegroundColor Green

# Check if celery_app.py exists
if (-Not (Test-Path ".\celery_app.py")) {
    Write-Host "❌ celery_app.py not found!" -ForegroundColor Red
    Write-Host "   Make sure you're in the backend directory" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "🚀 Starting Celery workers with 6 task queues..." -ForegroundColor Cyan
Write-Host "   Queues: history, imaging, drug, research, clinical, orchestrator" -ForegroundColor Gray
Write-Host ""
Write-Host "   Press Ctrl+C to stop the workers" -ForegroundColor Yellow
Write-Host ""

# Start Celery workers
# --pool=solo is required for Windows
celery -A celery_app worker --loglevel=info --pool=solo

# If Celery exits
Write-Host ""
Write-Host "👋 Celery workers stopped" -ForegroundColor Yellow
