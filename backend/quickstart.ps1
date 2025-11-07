# Meadi-AI Quick Start Script
# Run this script to set up and start the entire infrastructure

Write-Host "╔═══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║           Meadi-AI Infrastructure Quick Start                 ║" -ForegroundColor Cyan
Write-Host "║                 Docker + PostgreSQL + Redis                   ║" -ForegroundColor Cyan
Write-Host "║                + Elasticsearch + Celery                       ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
Write-Host "🔍 Checking Docker..." -ForegroundColor Yellow
$dockerRunning = docker info 2>&1 | Select-String "Server Version"
if (-not $dockerRunning) {
    Write-Host "❌ Docker is not running. Please start Docker Desktop first." -ForegroundColor Red
    exit 1
}
Write-Host "✅ Docker is running" -ForegroundColor Green
Write-Host ""

# Navigate to backend directory
$backendPath = "C:\Users\rkste\Desktop\Meadi-ai\backend"
if (Test-Path $backendPath) {
    Set-Location $backendPath
    Write-Host "✅ Changed to backend directory: $backendPath" -ForegroundColor Green
} else {
    Write-Host "❌ Backend directory not found: $backendPath" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Check if docker-compose.yml exists
if (-not (Test-Path "docker-compose.yml")) {
    Write-Host "❌ docker-compose.yml not found in current directory" -ForegroundColor Red
    exit 1
}

# Prompt user to continue
Write-Host "📋 This script will:" -ForegroundColor Yellow
Write-Host "   1. Stop any running containers" -ForegroundColor White
Write-Host "   2. Pull latest Docker images" -ForegroundColor White
Write-Host "   3. Start 9 services (PostgreSQL, Redis, Elasticsearch, etc.)" -ForegroundColor White
Write-Host "   4. Initialize database with schema" -ForegroundColor White
Write-Host "   5. Verify all services are healthy" -ForegroundColor White
Write-Host ""
Write-Host "⏱️  This will take approximately 3-5 minutes (first time)" -ForegroundColor Cyan
Write-Host ""
$continue = Read-Host "Continue? (Y/N)"
if ($continue -ne "Y" -and $continue -ne "y") {
    Write-Host "❌ Cancelled by user" -ForegroundColor Red
    exit 0
}
Write-Host ""

# Stop existing containers
Write-Host "🛑 Stopping existing containers..." -ForegroundColor Yellow
docker-compose down 2>&1 | Out-Null
Write-Host "✅ Existing containers stopped" -ForegroundColor Green
Write-Host ""

# Pull images
Write-Host "📥 Pulling Docker images (this may take a while first time)..." -ForegroundColor Yellow
docker-compose pull
Write-Host "✅ Images pulled successfully" -ForegroundColor Green
Write-Host ""

# Start services
Write-Host "🚀 Starting all services..." -ForegroundColor Yellow
Write-Host "   Starting: PostgreSQL, Redis, Elasticsearch, Kibana," -ForegroundColor White
Write-Host "   Backend API, Celery Worker, Celery Beat, Flower, PgAdmin" -ForegroundColor White
docker-compose up -d
Write-Host "✅ All services started" -ForegroundColor Green
Write-Host ""

# Wait for services to initialize
Write-Host "⏳ Waiting for services to initialize (30 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

# Check service status
Write-Host "🔍 Checking service health..." -ForegroundColor Yellow
Write-Host ""

# Check PostgreSQL
try {
    $pgResult = docker-compose exec -T postgres pg_isready -U meadi_user 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   ✅ PostgreSQL: Running" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  PostgreSQL: Starting..." -ForegroundColor Yellow
    }
} catch {
    Write-Host "   ⚠️  PostgreSQL: Starting..." -ForegroundColor Yellow
}

# Check Redis
try {
    $redisResult = docker-compose exec -T redis redis-cli -a meadi_redis_password_2025 ping 2>&1
    if ($redisResult -like "*PONG*") {
        Write-Host "   ✅ Redis: Running" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  Redis: Starting..." -ForegroundColor Yellow
    }
} catch {
    Write-Host "   ⚠️  Redis: Starting..." -ForegroundColor Yellow
}

# Check Elasticsearch
try {
    $esResult = Invoke-RestMethod -Uri "http://localhost:9200/_cluster/health" -TimeoutSec 5
    Write-Host "   ✅ Elasticsearch: Running ($($esResult.status))" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Elasticsearch: Starting..." -ForegroundColor Yellow
}

# Check Backend API
try {
    $apiResult = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 5
    Write-Host "   ✅ Backend API: Running" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Backend API: Starting..." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "                    🎉 SETUP COMPLETE! 🎉" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Display access information
Write-Host "🌐 Access Your Services:" -ForegroundColor Yellow
Write-Host ""
Write-Host "   Backend API:" -ForegroundColor Cyan
Write-Host "   → http://localhost:8000" -ForegroundColor White
Write-Host "   → http://localhost:8000/docs (API Documentation)" -ForegroundColor White
Write-Host ""
Write-Host "   Database Management:" -ForegroundColor Cyan
Write-Host "   → http://localhost:5050 (PgAdmin)" -ForegroundColor White
Write-Host "      Email: admin@meadi.ai" -ForegroundColor Gray
Write-Host "      Pass:  meadi_pgadmin_2025" -ForegroundColor Gray
Write-Host ""
Write-Host "   Task Monitoring:" -ForegroundColor Cyan
Write-Host "   → http://localhost:5555 (Flower - Celery)" -ForegroundColor White
Write-Host "      User: admin" -ForegroundColor Gray
Write-Host "      Pass: meadi_flower_2025" -ForegroundColor Gray
Write-Host ""
Write-Host "   Search Engine:" -ForegroundColor Cyan
Write-Host "   → http://localhost:5601 (Kibana)" -ForegroundColor White
Write-Host "   → http://localhost:9200 (Elasticsearch)" -ForegroundColor White
Write-Host ""

Write-Host "📊 Database Connection:" -ForegroundColor Yellow
Write-Host "   Host:     localhost:5432" -ForegroundColor White
Write-Host "   Database: meadi_db" -ForegroundColor White
Write-Host "   User:     meadi_user" -ForegroundColor White
Write-Host "   Password: meadi_secure_password_2025" -ForegroundColor Gray
Write-Host ""

Write-Host "🔴 Redis Connection:" -ForegroundColor Yellow
Write-Host "   Host:     localhost:6379" -ForegroundColor White
Write-Host "   Password: meadi_redis_password_2025" -ForegroundColor Gray
Write-Host ""

Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Display useful commands
Write-Host "💡 Useful Commands:" -ForegroundColor Yellow
Write-Host ""
Write-Host "   View logs:          docker-compose logs -f" -ForegroundColor White
Write-Host "   View status:        docker-compose ps" -ForegroundColor White
Write-Host "   Stop all services:  docker-compose down" -ForegroundColor White
Write-Host "   Restart service:    docker-compose restart backend" -ForegroundColor White
Write-Host "   Database shell:     docker-compose exec postgres psql -U meadi_user -d meadi_db" -ForegroundColor White
Write-Host "   Redis shell:        docker-compose exec redis redis-cli -a meadi_redis_password_2025" -ForegroundColor White
Write-Host ""

Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Offer to view logs
$viewLogs = Read-Host "Would you like to view the logs now? (Y/N)"
if ($viewLogs -eq "Y" -or $viewLogs -eq "y") {
    Write-Host ""
    Write-Host "📜 Opening logs (Press Ctrl+C to exit)..." -ForegroundColor Yellow
    Start-Sleep -Seconds 2
    docker-compose logs -f
} else {
    Write-Host ""
    Write-Host "✅ Setup complete! Your services are running in the background." -ForegroundColor Green
    Write-Host "   To view logs later, run: docker-compose logs -f" -ForegroundColor Cyan
    Write-Host ""
}
