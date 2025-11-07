# Multi-Agent Medical Analysis System - Setup Guide

## 🏗️ Architecture Overview

This system implements a sophisticated multi-agent medical analysis workflow using:
- **FastAPI**: REST API endpoints
- **Celery**: Distributed task queue for agent coordination
- **Redis**: Message broker and result backend
- **MONAI**: Medical image analysis (AI)
- **FHIR**: Healthcare data standards
- **MinIO/S3**: Medical image storage

## 🎯 Agent Workflow

```
Frontend Request → FastAPI → Celery Orchestrator
                                    ↓
                    ┌───────────────┴───────────────┐
                    ↓                               ↓
            History Agent (FHIR)            Image Agent (MONAI)
         Patient Demographics                Medical Imaging
         Lab Results                         Grad-CAM Heatmaps
                    ↓                               ↓
                    └───────────────┬───────────────┘
                                    ↓
                            Drug Safety Agent
                         RxNav Interactions
                         Contraindications
                                    ↓
                         Research Agent (Conditional)
                         PubMed Literature
                         Clinical Trials
                                    ↓
                            Aggregate Results
                                    ↓
                         WebSocket Notification
                                    ↓
                         Frontend Display
```

## 📦 Prerequisites

### 1. Python Environment
```powershell
# Python 3.11+ required
python --version  # Should show 3.11 or higher

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements-analysis.txt
```

### 2. Redis Server
**Option A: Windows Native**
Download from: https://github.com/microsoftarchive/redis/releases
```powershell
# Start Redis
redis-server
```

**Option B: Docker**
```powershell
docker run -d -p 6379:6379 --name redis redis:7-alpine
```

**Verify Redis:**
```powershell
redis-cli ping  # Should return "PONG"
```

### 3. MinIO (Object Storage)
**Docker Installation:**
```powershell
docker run -d -p 9000:9000 -p 9001:9001 `
  --name minio `
  -e "MINIO_ROOT_USER=minioadmin" `
  -e "MINIO_ROOT_PASSWORD=minioadmin" `
  -v minio-data:/data `
  quay.io/minio/minio server /data --console-address ":9001"
```

**Create Bucket:**
1. Open http://localhost:9001
2. Login: minioadmin / minioadmin
3. Create bucket: `medical-images`

### 4. FHIR Server (Optional - for production)
**Mock Data:** The system includes mock FHIR responses for development.

**Real FHIR Server:**
```powershell
# HAPI FHIR server (Docker)
docker run -d -p 8080:8080 --name hapi-fhir `
  hapiproject/hapi:latest
```

## 🚀 Starting the System

### Step 1: Configure Environment
```powershell
# Copy the environment file
cp .env.analysis .env

# Edit .env if needed (optional for development)
# Default values work out-of-the-box
```

### Step 2: Start Redis (if not running)
```powershell
redis-server
```

### Step 3: Start Celery Workers
```powershell
# Open a new PowerShell terminal
cd backend
.\venv\Scripts\Activate.ps1

# Start Celery workers (6 queues for all agents)
celery -A celery_app worker --loglevel=info --pool=solo
```

**Expected Output:**
```
[tasks]
  . agents.history_agent.analyze
  . agents.image_agent.analyze
  . agents.drug_agent.analyze
  . agents.research_agent.analyze
  . agents.orchestrator.comprehensive_analysis
  . agents.orchestrator.image_only_analysis
  . agents.orchestrator.drug_safety_analysis
```

### Step 4: Start FastAPI Server
```powershell
# Open another PowerShell terminal
cd backend
.\venv\Scripts\Activate.ps1

# Start API server
python main.py

# Or use uvicorn directly
uvicorn main:app --reload --port 8000
```

**Expected Output:**
```
🚀 Starting Meadi-AI Backend...
✅ Database initialized successfully
✅ Celery workers connected for multi-agent analysis
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 5: Start Frontend (Vite)
```powershell
# In frontend directory
cd frontend
npm run dev
```

## 🧪 Testing the System

### 1. Health Check
```powershell
# API health
curl http://localhost:8000/health

# Analysis system health
curl http://localhost:8000/api/v1/multi-agent/health
```

### 2. Demo Comprehensive Analysis
```powershell
# Submit demo analysis
curl -X POST http://localhost:8000/api/v1/multi-agent/demo/comprehensive
```

**Response:**
```json
{
  "analysis_id": "uuid-here",
  "status": "queued",
  "message": "Comprehensive analysis job submitted successfully",
  "estimated_time_seconds": 180
}
```

### 3. Check Analysis Status
```powershell
# Replace {analysis_id} with actual ID from step 2
curl http://localhost:8000/api/v1/multi-agent/analysis/{analysis_id}/status
```

**Progress Response:**
```json
{
  "analysis_id": "uuid",
  "status": "PROGRESS",
  "progress": {
    "current": 60,
    "total": 100,
    "status": "Checking medication safety...",
    "agents_completed": ["history", "image"]
  }
}
```

**Completed Response:**
```json
{
  "analysis_id": "uuid",
  "status": "SUCCESS",
  "result": {
    "patient_history": {...},
    "image_analysis": {...},
    "drug_safety": {...},
    "research_evidence": {...},
    "overall_confidence": 0.87,
    "clinical_summary": "...",
    "recommendations": [...]
  }
}
```

### 4. Test Individual Agents

**Image Analysis Only:**
```powershell
curl -X POST http://localhost:8000/api/v1/multi-agent/demo/imaging
```

**Drug Safety Only:**
```powershell
curl -X POST http://localhost:8000/api/v1/multi-agent/demo/drug-safety
```

## 📚 API Documentation

Once the server is running, access interactive API docs:
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

## 🔧 Development Tips

### Monitoring Celery Tasks
```powershell
# In another terminal
celery -A celery_app events

# Or use Flower (web-based monitoring)
pip install flower
celery -A celery_app flower
# Open http://localhost:5555
```

### Viewing Redis Queue
```powershell
redis-cli

# List all keys
KEYS *

# Check queue length
LLEN celery:queue:history
LLEN celery:queue:imaging

# View task result
GET celery-task-meta-{task-id}
```

### Debugging Agents
```powershell
# Enable debug logging in .env
LOG_LEVEL=DEBUG

# Restart Celery worker
# Check logs in terminal or logs/ directory
```

## 🎛️ Configuration Options

### Task Timeouts (in `.env`)
```env
HISTORY_AGENT_TIMEOUT=60
IMAGE_AGENT_TIMEOUT=120
DRUG_AGENT_TIMEOUT=60
RESEARCH_AGENT_TIMEOUT=90
```

### Celery Worker Concurrency
```powershell
# Single worker (default for Windows)
celery -A celery_app worker --pool=solo

# Multiple workers (Linux/Mac)
celery -A celery_app worker --concurrency=4
```

## 🐛 Troubleshooting

### Issue: Celery workers not connecting
**Solution:**
1. Check Redis is running: `redis-cli ping`
2. Verify CELERY_BROKER_URL in `.env`
3. Check firewall settings

### Issue: Image analysis fails
**Solution:**
1. Verify MinIO is running: http://localhost:9000
2. Check bucket exists: `medical-images`
3. Verify MINIO_ENDPOINT in `.env`

### Issue: Tasks stuck in PENDING
**Solution:**
1. Restart Celery workers
2. Clear Redis queue: `redis-cli FLUSHDB`
3. Check worker logs for errors

### Issue: ImportError for agents
**Solution:**
1. Ensure you're in backend directory
2. Check Python path: `echo $env:PYTHONPATH`
3. Add to path: `$env:PYTHONPATH = "$(pwd)"`

## 📊 Performance Optimization

### 1. Use Task Result Expiration
Already configured in `celery_app.py`:
```python
result_expires=3600  # 1 hour
```

### 2. Enable Task Result Compression
```python
# In celery_app.py
result_compression='gzip'
```

### 3. Scale Workers
```powershell
# Run multiple worker instances
celery -A celery_app worker -n worker1@%h
celery -A celery_app worker -n worker2@%h
```

## 🔐 Production Considerations

### 1. Security
- Use proper Redis authentication
- Enable MinIO TLS
- Implement API authentication (JWT)
- Sanitize all inputs

### 2. Monitoring
- Set up Prometheus metrics
- Use Flower for task monitoring
- Implement health check endpoints

### 3. Scalability
- Use Redis Sentinel for HA
- Deploy multiple Celery workers
- Use message queue persistence

## 📁 Directory Structure
```
backend/
├── agents/
│   ├── __init__.py
│   ├── history_agent.py       # Patient context gathering
│   ├── image_agent.py          # MONAI image analysis
│   ├── drug_agent.py           # Medication safety
│   ├── research_agent.py       # Literature search
│   └── orchestrator.py         # Workflow coordinator
├── routers/
│   └── analysis_routes.py      # FastAPI endpoints
├── celery_app.py               # Celery configuration
├── main.py                     # FastAPI application
├── requirements-analysis.txt   # Dependencies
├── .env.analysis               # Configuration
└── logs/                       # Log files
```

## 📝 Next Steps

1. ✅ System is running → Test demo endpoints
2. 🎨 Connect frontend → Update AnalyzePage.jsx
3. 🔧 Customize agents → Replace mock data with real APIs
4. 🗄️ Add persistence → Store results in database
5. 📡 Add WebSocket → Real-time progress updates
6. 🚀 Deploy → Production configuration

## 🆘 Support

For issues or questions:
1. Check logs in `logs/` directory
2. Review Celery worker terminal output
3. Check FastAPI logs
4. Verify all services are running

## ✅ System Status Checklist

- [ ] Redis running (port 6379)
- [ ] MinIO running (port 9000)
- [ ] Celery workers running (6 queues)
- [ ] FastAPI server running (port 8000)
- [ ] Frontend dev server running (port 5173)
- [ ] All health checks passing
- [ ] Demo endpoints working

**System Ready! 🎉**
