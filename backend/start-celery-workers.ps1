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
# Try with password first, then without
$redisCheck = redis-cli -a meadi_redis_password_2025 ping 2>&1
if ($redisCheck -match "NOAUTH" -or $redisCheck -match "Connection refused") {
    $redisCheck = redis-cli ping 2>&1
}

if ($redisCheck -notmatch "PONG") {
    Write-Host "⚠️  Redis check warning: $redisCheck" -ForegroundColor Yellow
    Write-Host "   Assuming Redis might be running with password or different config." -ForegroundColor Yellow
} else {
    Write-Host "✅ Redis is running" -ForegroundColor Green
}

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
