# 🚀 Meadi-AI Docker Setup Guide

## Quick Start

### Prerequisites
- Docker Desktop installed (Windows/Mac) or Docker Engine (Linux)
- Docker Compose V2+
- At least 8GB RAM available for Docker
- 20GB free disk space

### 1. Start All Services

```powershell
# Navigate to backend directory
cd C:\Users\rkste\Desktop\Meadi-ai\backend

# Start all containers
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 2. Access Services

| Service | URL | Credentials |
|---------|-----|-------------|
| **Backend API** | http://localhost:8000 | - |
| **API Docs** | http://localhost:8000/docs | - |
| **PostgreSQL** | localhost:5432 | user: `meadi_user`<br>pass: `meadi_secure_password_2025` |
| **Redis** | localhost:6379 | pass: `meadi_redis_password_2025` |
| **Elasticsearch** | http://localhost:9200 | - |
| **Kibana** | http://localhost:5601 | - |
| **Flower (Celery)** | http://localhost:5555 | user: `admin`<br>pass: `meadi_flower_2025` |
| **PgAdmin** | http://localhost:5050 | email: `admin@meadi.ai`<br>pass: `meadi_pgadmin_2025` |

### 3. Verify Installation

```powershell
# Check all containers are running
docker-compose ps

# Test PostgreSQL connection
docker-compose exec postgres psql -U meadi_user -d meadi_db -c "SELECT COUNT(*) FROM patients;"

# Test Redis connection
docker-compose exec redis redis-cli -a meadi_redis_password_2025 ping

# Test Elasticsearch
curl http://localhost:9200/_cluster/health

# Test Backend API
curl http://localhost:8000/health
```

---

## 📦 Container Details

### Backend (FastAPI)
- **Port:** 8000
- **Volume:** `.:/app` (live code reload)
- **Environment:** Development mode with auto-reload
- **Health Check:** `curl http://localhost:8000/health`

### PostgreSQL 16
- **Port:** 5432
- **Database:** meadi_db
- **User:** meadi_user
- **Volume:** `postgres_data` (persistent)
- **Init Script:** `./database/init.sql` (auto-executed on first run)

### Redis 7.2
- **Port:** 6379
- **Persistence:** AOF enabled
- **Volume:** `redis_data` (persistent)
- **Databases:**
  - DB 0: Application cache
  - DB 1: Celery broker
  - DB 2: Celery results

### Elasticsearch 8.11
- **Ports:** 9200 (HTTP), 9300 (Transport)
- **Volume:** `elasticsearch_data` (persistent)
- **Memory Limit:** 1GB
- **Mode:** Single-node cluster

### Celery Worker
- **Concurrency:** 4 workers
- **Pool:** prefork
- **Purpose:** AI analysis tasks (imaging, drug interaction, etc.)

### Celery Beat
- **Purpose:** Scheduled tasks (cleanup, reports, metrics)

### Flower
- **Port:** 5555
- **Purpose:** Celery monitoring dashboard
- **Features:** Task tracking, worker stats, task history

### Kibana
- **Port:** 5601
- **Purpose:** Elasticsearch visualization and management

### PgAdmin
- **Port:** 5050
- **Purpose:** PostgreSQL database management UI

---

## 🔧 Common Commands

### Start/Stop Services

```powershell
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d postgres redis

# Stop all services
docker-compose down

# Stop and remove volumes (CAUTION: deletes data)
docker-compose down -v

# Restart a service
docker-compose restart backend

# View logs
docker-compose logs -f backend
docker-compose logs -f celery-worker
```

### Database Operations

```powershell
# Access PostgreSQL shell
docker-compose exec postgres psql -U meadi_user -d meadi_db

# Backup database
docker-compose exec postgres pg_dump -U meadi_user meadi_db > backup.sql

# Restore database
docker-compose exec -T postgres psql -U meadi_user -d meadi_db < backup.sql

# Run SQL file
docker-compose exec -T postgres psql -U meadi_user -d meadi_db < your_script.sql
```

### Redis Operations

```powershell
# Access Redis CLI
docker-compose exec redis redis-cli -a meadi_redis_password_2025

# Flush all cache (CAUTION)
docker-compose exec redis redis-cli -a meadi_redis_password_2025 FLUSHALL

# Monitor Redis commands
docker-compose exec redis redis-cli -a meadi_redis_password_2025 MONITOR
```

### Elasticsearch Operations

```powershell
# Check cluster health
curl http://localhost:9200/_cluster/health?pretty

# List indices
curl http://localhost:9200/_cat/indices?v

# Create index
curl -X PUT http://localhost:9200/patients_search

# Delete index
curl -X DELETE http://localhost:9200/patients_search
```

### Container Management

```powershell
# View container stats (CPU, Memory, Network)
docker stats

# Execute command in container
docker-compose exec backend python --version

# Access container shell
docker-compose exec backend bash

# Rebuild containers
docker-compose build

# Pull latest images
docker-compose pull

# Remove unused images
docker image prune -a
```

---

## 🐛 Troubleshooting

### Issue: Port Already in Use

```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process by PID
taskkill /PID <PID> /F

# Or change port in docker-compose.yml
ports:
  - "8001:8000"  # Use 8001 instead
```

### Issue: Container Won't Start

```powershell
# View detailed logs
docker-compose logs backend

# Check container status
docker-compose ps

# Restart with fresh build
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Issue: Database Connection Failed

```powershell
# Verify PostgreSQL is healthy
docker-compose exec postgres pg_isready -U meadi_user

# Check environment variables
docker-compose exec backend env | grep DATABASE

# Test connection from backend
docker-compose exec backend python -c "from database import engine; print(engine.connect())"
```

### Issue: Out of Memory

```powershell
# Increase Docker memory limit in Docker Desktop settings
# Settings > Resources > Memory: Set to 8GB+

# Or reduce Elasticsearch memory
environment:
  - "ES_JAVA_OPTS=-Xms256m -Xmx256m"
```

### Issue: Slow Performance

```powershell
# Check container resource usage
docker stats

# Optimize with:
1. Increase Docker resources
2. Disable unused services
3. Add more Celery workers
4. Enable query caching
```

---

## 📊 Database Schema

### Tables Created
1. **patients** - Patient demographic and contact information
2. **medical_records** - Patient medical history and procedures
3. **analysis_jobs** - AI analysis task tracking
4. **reports** - Generated PDF reports
5. **imaging_studies** - DICOM and medical imaging data
6. **notifications** - User notifications
7. **audit_logs** - Complete audit trail
8. **system_metrics** - Performance monitoring

### Views Created
- **patient_recent_activity** - Patient activity summary
- **analysis_job_summary** - Analysis statistics

### Extensions Enabled
- **uuid-ossp** - UUID generation
- **pg_trgm** - Fuzzy text search
- **btree_gin** - Multi-column indexes

---

## 🔐 Security Notes

### Default Passwords (CHANGE IN PRODUCTION!)
- PostgreSQL: `meadi_secure_password_2025`
- Redis: `meadi_redis_password_2025`
- Flower: `admin / meadi_flower_2025`
- PgAdmin: `admin@meadi.ai / meadi_pgadmin_2025`

### Production Checklist
- [ ] Change all default passwords
- [ ] Enable Elasticsearch security (xpack)
- [ ] Add SSL/TLS certificates
- [ ] Configure firewall rules
- [ ] Enable backup automation
- [ ] Set up monitoring alerts
- [ ] Implement rate limiting
- [ ] Configure CORS properly

---

## 🔄 Data Backup Strategy

### Automated Backups

```powershell
# Create backup script (save as backup.ps1)
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
docker-compose exec postgres pg_dump -U meadi_user meadi_db > "backups/db_$timestamp.sql"

# Schedule with Task Scheduler (Windows)
# Run daily at 2 AM
```

### Manual Backup

```powershell
# Full database backup
docker-compose exec postgres pg_dump -U meadi_user meadi_db > backup_full.sql

# Backup specific table
docker-compose exec postgres pg_dump -U meadi_user -t patients meadi_db > backup_patients.sql

# Backup to compressed file
docker-compose exec postgres pg_dump -U meadi_user meadi_db | gzip > backup.sql.gz
```

---

## 📈 Monitoring

### Health Checks

```powershell
# Check all services
curl http://localhost:8000/health
curl http://localhost:9200/_cluster/health
curl http://localhost:6379  # Should refuse (protected)

# View Flower dashboard for Celery tasks
http://localhost:5555

# View Kibana for Elasticsearch data
http://localhost:5601
```

### Log Monitoring

```powershell
# Follow logs in real-time
docker-compose logs -f

# View last 100 lines
docker-compose logs --tail=100

# Search logs
docker-compose logs | Select-String "ERROR"
```

---

## 🚀 Next Steps

1. **Review ADVANCED_ARCHITECTURE_PLAN.md** - Full API documentation
2. **Update Frontend** - Connect to new endpoints
3. **Test Workflow** - Run end-to-end tests
4. **Optimize Performance** - Add caching, indexing
5. **Deploy to Production** - Follow security checklist

---

## 📞 Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Review documentation in `ADVANCED_ARCHITECTURE_PLAN.md`
3. Test individual services with health checks
4. Verify environment variables in `.env.docker`

---

**Setup Version:** 1.0  
**Last Updated:** November 6, 2025  
**Docker Compose Version:** 3.8
