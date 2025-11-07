# 🚀 Quick Start Guide - Meadi-AI Backend

## Prerequisites Check ✅
- [x] Python virtual environment created
- [x] All dependencies installed (90+ packages)
- [x] Docker containers running (PostgreSQL, Redis, Elasticsearch)
- [x] Database tables created (13 tables)

## Start the Backend (Development Mode)

### Step 1: Check Docker Services
```powershell
cd C:\Users\rkste\Desktop\Meadi-ai\backend
docker-compose ps
```

Expected output - all should be "Up":
```
meadi-postgres       Up
meadi-redis          Up
meadi-elasticsearch  Up
meadi-kibana         Up
meadi-pgadmin        Up
```

If not running, start them:
```powershell
docker-compose up -d
```

### Step 2: Activate Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```

You should see `(venv)` prefix in your terminal.

### Step 3: Start FastAPI Backend
```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Will watch for changes in these directories: ['C:\\Users\\rkste\\Desktop\\Meadi-ai\\backend']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxx] using WatchFiles
INFO:     Started server process [xxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 4: Access the API
- **API Documentation:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

---

## Optional: Start Celery Workers (for AI Tasks)

### Terminal 2 - Celery Worker
```powershell
cd C:\Users\rkste\Desktop\Meadi-ai\backend
.\venv\Scripts\Activate.ps1
celery -A celery_app worker --loglevel=info --pool=solo
```

### Terminal 3 - Celery Beat (Scheduled Tasks)
```powershell
cd C:\Users\rkste\Desktop\Meadi-ai\backend
.\venv\Scripts\Activate.ps1
celery -A celery_app beat --loglevel=info
```

### Terminal 4 - Flower (Celery Monitoring)
```powershell
cd C:\Users\rkste\Desktop\Meadi-ai\backend
.\venv\Scripts\Activate.ps1
celery -A celery_app flower --port=5555
```

Access Flower: http://localhost:5555

---

## Access Database Management UIs

### PgAdmin (PostgreSQL)
- URL: http://localhost:5050
- Email: `admin@meadi.ai`
- Password: `meadi_pgadmin_2025`

**Add PostgreSQL Server:**
1. Right-click "Servers" → "Register" → "Server"
2. General Tab: Name = "Meadi PostgreSQL"
3. Connection Tab:
   - Host: `meadi-postgres` (or `localhost`)
   - Port: `5432`
   - Database: `meadi_db`
   - Username: `meadi_user`
   - Password: `meadi_secure_password_2025`

### Kibana (Elasticsearch)
- URL: http://localhost:5601

---

## Verify Everything is Working

### Test Database Connection
```powershell
docker exec meadi-postgres psql -U meadi_user -d meadi_db -c "SELECT COUNT(*) FROM patients;"
```

### Test Redis Connection
```powershell
docker exec meadi-redis redis-cli AUTH meadi_redis_password_2025 PING
```

Expected: `PONG`

### Test Elasticsearch
```powershell
curl http://localhost:9200/_cluster/health
```

---

## Common Issues & Solutions

### Issue: "Failed to connect to database"
**Solution:**
```powershell
# Check if PostgreSQL is running
docker ps | Select-String "postgres"

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker logs meadi-postgres
```

### Issue: "Port 8000 already in use"
**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID)
taskkill /PID <PID> /F
```

### Issue: Virtual environment won't activate
**Solution:**
```powershell
# Run as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Stop Everything

### Stop Backend
Press `CTRL+C` in the terminal running uvicorn

### Stop Celery
Press `CTRL+C` in each Celery terminal

### Stop Docker Services
```powershell
docker-compose down
```

To also remove data:
```powershell
docker-compose down -v
```

---

## Next: Start Frontend

In a new terminal:
```powershell
cd C:\Users\rkste\Desktop\Meadi-ai\frontend
npm run dev
```

Frontend will be available at: http://localhost:5173

---

## Development Workflow

1. **Start Docker databases:** `docker-compose up -d`
2. **Activate venv:** `.\venv\Scripts\Activate.ps1`
3. **Start backend:** `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
4. **Start frontend:** `cd ../frontend; npm run dev`
5. **Code changes:** Backend auto-reloads with `--reload` flag
6. **View API docs:** http://localhost:8000/docs

---

## Environment Variables (.env)

Current configuration (development):
```env
DATABASE_URL=postgresql+asyncpg://meadi_user:meadi_secure_password_2025@localhost:5432/meadi_db
REDIS_URL=redis://:meadi_redis_password_2025@localhost:6379/0
ELASTICSEARCH_URL=http://localhost:9200
CELERY_BROKER_URL=redis://:meadi_redis_password_2025@localhost:6379/1
CELERY_RESULT_BACKEND=redis://:meadi_redis_password_2025@localhost:6379/2
```

---

**✅ You're all set! The backend is ready to serve API requests!** 🎉
