# Meadi-AI Backend Startup Script
# This script sets up and starts the FastAPI backend server

Write-Host "🏥 Meadi-AI Backend Startup Script" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-Not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "⚠️  Virtual environment not found. Creating..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "🔧 Activating virtual environment..." -ForegroundColor Cyan
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "📦 Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt --quiet

# Check if .env exists
if (-Not (Test-Path ".\.env")) {
    Write-Host "⚠️  .env file not found. Copying from .env.example..." -ForegroundColor Yellow
    Copy-Item .\.env.example .\.env
    Write-Host "✅ .env file created. Please review and update settings if needed." -ForegroundColor Green
}

Write-Host ""
Write-Host "🚀 Starting Meadi-AI Backend Server..." -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Cyan
Write-Host "📍 Server URL: http://localhost:8000" -ForegroundColor White
Write-Host "📚 API Docs: http://localhost:8000/api/v1/docs" -ForegroundColor White
Write-Host "🩺 Health Check: http://localhost:8000/health" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the server
python main.py
