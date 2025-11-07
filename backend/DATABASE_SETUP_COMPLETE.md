# 🐳 **DOCKER DATABASE SETUP GUIDE**

## Overview
This document provides complete Docker setup instructions for Meadi-AI's production database infrastructure.

## **Database Architecture**

### **1. PostgreSQL 16 (Primary Database)**
- **Purpose**: Main relational database for all application data
- **Tables**: 13 tables with full schema
- **Features**: JSONB support, Full-text search, Triggers, Indexes
- **Port**: 5432
- **Volume**: `postgres_data` (persistent storage)

### **2. Redis 7.2 (Cache & Queue)**
- **Purpose**: Caching, session storage, Celery message broker
- **Databases**:
  - **DB 0**: Application cache
  - **DB 1**: Celery broker
  - **DB 2**: Celery results backend
- **Port**: 6379
- **Volume**: `redis_data` (AOF persistence)

### **3. Elasticsearch 8.11 (Search Engine)**
- **Purpose**: Full-text search for patients, reports, medical records
- **Indices**: 4 custom indices
- **Port**: 9200
- **Volume**: `elasticsearch_data`

---

## **Quick Start**

### **Step 1: Prerequisites**
```powershell
# Check Docker is installed and running
docker --version
docker-compose --version

# Verify Docker daemon is running
docker info
```

### **Step 2: Environment Configuration**
```powershell
# Navigate to backend directory
cd backend

# Copy environment template
copy .env.docker .env

# Edit .env and update passwords (IMPORTANT!)
notepad .env
```

### **Step 3: Start All Services**
```powershell
# Start all Docker services in background
docker-compose up -d

# View logs
docker-compose logs -f

# Check service status
docker-compose ps
```

### **Step 4: Verify Database Tables**
```powershell
# Connect to PostgreSQL
docker-compose exec postgres psql -U meadi_user -d meadi_db

# List all tables
\dt

# Expected output: 13 tables
# - patients
# - users  
# - medical_records
# - analysis_jobs
# - reports
# - imaging_studies
# - notifications
# - audit_logs
# - system_metrics
# - teams
# - team_members
# - diagnoses
# - agent_reports

# Exit PostgreSQL
\q
```

---

## **Database Schema Overview**

### **1. patients (Patient Records)**
```sql
CREATE TABLE patients (
    id SERIAL PRIMARY KEY,
    mrn VARCHAR(50) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(20),
    blood_type VARCHAR(10),
    allergies TEXT[],
    email VARCHAR(255),
    phone VARCHAR(20),
    -- ... 30+ more fields
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```
**Indexes**: 8 indexes including full-text search
**Foreign Keys**: None (root table)
**Features**: Full patient demographics, contacts, insurance, medical history

### **2. users (Authentication)**
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    -- Security fields
    last_login TIMESTAMP,
    two_factor_enabled BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Roles**: admin, doctor, nurse, radiologist, technician, researcher, viewer
**Features**: JWT authentication, 2FA support, role-based access control

### **3. medical_records (Medical History)**
```sql
CREATE TABLE medical_records (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    record_type VARCHAR(50) NOT NULL,
    record_date TIMESTAMP NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    -- Type-specific fields
    icd_code VARCHAR(20),
    medication_name VARCHAR(200),
    vital_signs JSONB,
    lab_results JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Record Types**: diagnosis, procedure, medication, allergy, vital_signs, lab_result, imaging, note
**Features**: Polymorphic design for all medical record types

### **4. analysis_jobs (AI Analysis Tracking)**
```sql
CREATE TABLE analysis_jobs (
    id SERIAL PRIMARY KEY,
    job_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id),
    analysis_type VARCHAR(50) NOT NULL,
    status VARCHAR(30) DEFAULT 'pending',
    progress INTEGER DEFAULT 0,
    results JSONB,
    -- Agent-specific results
    imaging_agent_result JSONB,
    clinical_agent_result JSONB,
    drug_agent_result JSONB,
    -- Execution details
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    celery_task_id VARCHAR(100) UNIQUE
);
```
**Analysis Types**: imaging, clinical, drug, comprehensive, precision_medicine, research
**Features**: Tracks Celery task execution, stores multi-agent results

### **5. reports (PDF Reports)**
```sql
CREATE TABLE reports (
    id SERIAL PRIMARY KEY,
    report_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id),
    analysis_job_id INTEGER REFERENCES analysis_jobs(id),
    report_type VARCHAR(50) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    summary TEXT,
    status VARCHAR(20) DEFAULT 'draft',
    download_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Report Types**: diagnosis, imaging, lab, comprehensive, discharge, progress, consultation
**Features**: Version control, access control, download tracking

### **6. imaging_studies (DICOM Imaging)**
```sql
CREATE TABLE imaging_studies (
    id SERIAL PRIMARY KEY,
    study_instance_uid VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id),
    modality VARCHAR(50) NOT NULL,
    study_description TEXT,
    number_of_images INTEGER DEFAULT 0,
    -- AI Analysis
    ai_findings JSONB,
    ai_confidence_score DECIMAL(5,2),
    ai_annotations JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Modalities**: CT, MRI, X-Ray, Ultrasound, PET, Mammography
**Features**: DICOM metadata, AI analysis results, annotations

### **7. notifications (System Notifications)**
```sql
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    notification_id VARCHAR(100) UNIQUE NOT NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(20) NOT NULL,
    category VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    -- Multi-channel delivery
    email_sent BOOLEAN DEFAULT FALSE,
    sms_sent BOOLEAN DEFAULT FALSE,
    push_sent BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Types**: info, success, warning, error, critical
**Categories**: system, analysis, patient, report, alert, reminder, message
**Features**: Multi-channel delivery (email, SMS, push), read tracking

### **8. audit_logs (Audit Trail)**
```sql
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    action VARCHAR(50) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id VARCHAR(100),
    description TEXT NOT NULL,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Actions**: create, read, update, delete, login, logout, export, import, approve, reject
**Features**: Complete audit trail with diff tracking, IP logging

### **9. system_metrics (Monitoring)**
```sql
CREATE TABLE system_metrics (
    id SERIAL PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL,
    metric_type VARCHAR(50) NOT NULL,
    value DECIMAL(20,4) NOT NULL,
    service VARCHAR(100),
    -- API metrics
    endpoint VARCHAR(500),
    response_time_ms INTEGER,
    -- Resource metrics
    cpu_usage_percent DECIMAL(5,2),
    memory_usage_mb INTEGER,
    timestamp TIMESTAMP DEFAULT NOW()
);
```
**Metric Types**: counter, gauge, histogram, timer
**Services**: api, celery, database, cache
**Features**: Performance monitoring, resource tracking

### **10. teams (Collaboration)**
```sql
CREATE TABLE teams (
    id SERIAL PRIMARY KEY,
    team_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE team_members (
    id SERIAL PRIMARY KEY,
    team_id INTEGER REFERENCES teams(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    invited_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Roles**: owner, admin, member, viewer
**Features**: Team collaboration, member management, invitations

### **11. diagnoses (Diagnosis Workflow)**
```sql
CREATE TABLE diagnoses (
    id SERIAL PRIMARY KEY,
    diagnosis_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id) NOT NULL,
    analysis_job_id INTEGER REFERENCES analysis_jobs(id),
    title VARCHAR(200) NOT NULL,
    chief_complaint TEXT,
    status VARCHAR(20) DEFAULT 'draft',
    priority VARCHAR(20) DEFAULT 'routine',
    -- Clinical data
    symptoms JSONB,
    vital_signs JSONB,
    icd_codes TEXT[],
    -- AI analysis
    ai_findings JSONB,
    ai_confidence DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Statuses**: draft, submitted, in_progress, awaiting_review, completed, cancelled
**Priorities**: routine, urgent, emergency, stat
**Features**: Full diagnosis workflow, AI integration, timeline tracking

### **12. agent_reports (AI Agent Results)**
```sql
CREATE TABLE agent_reports (
    id SERIAL PRIMARY KEY,
    report_id VARCHAR(100) UNIQUE NOT NULL,
    analysis_job_id INTEGER REFERENCES analysis_jobs(id) ON DELETE CASCADE,
    diagnosis_id INTEGER REFERENCES diagnoses(id),
    agent_type VARCHAR(50) NOT NULL,
    agent_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    findings JSONB,
    recommendations JSONB,
    confidence_score DECIMAL(5,2),
    -- Agent-specific fields
    detected_abnormalities JSONB,
    drug_interactions JSONB,
    genetic_markers JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```
**Agent Types**: imaging_analysis, clinical_decision, drug_interaction, history_synthesis, precision_medicine, research
**Features**: Stores individual agent results, quality metrics

---

## **Database Initialization**

The database schema is automatically created when the backend starts using SQLAlchemy models.

### **Manual Initialization (if needed)**
```powershell
# Connect to database
docker-compose exec postgres psql -U meadi_user -d meadi_db

# Run initialization script
\i /docker-entrypoint-initdb.d/init.sql

# Verify tables
\dt
```

---

## **Redis Configuration**

### **Database Allocation**
- **DB 0**: Application cache (session data, temporary data)
- **DB 1**: Celery message broker (task queue)
- **DB 2**: Celery results backend (task results)

### **Test Redis Connection**
```powershell
# Connect to Redis
docker-compose exec redis redis-cli

# Test connection
ping
# Response: PONG

# Check databases
INFO keyspace

# Switch to DB 0
SELECT 0

# Exit
exit
```

---

## **Elasticsearch Setup**

### **Indices Created**
1. **patients_search**: Patient search with name, MRN, email
2. **medical_records_search**: Medical history full-text search
3. **reports_search**: Report content search
4. **analysis_jobs_search**: Analysis job search

### **Test Elasticsearch**
```powershell
# Check cluster health
curl http://localhost:9200/_cluster/health

# List all indices
curl http://localhost:9200/_cat/indices?v

# Create test index (done automatically by backend)
# No manual steps needed
```

---

## **Management Tools**

### **PgAdmin (PostgreSQL GUI)**
- **URL**: http://localhost:5050
- **Email**: admin@meadi.ai
- **Password**: admin_password (change in .env)
- **Connect to DB**:
  - Host: postgres
  - Port: 5432
  - Database: meadi_db
  - Username: meadi_user
  - Password: (from .env)

### **Flower (Celery Monitoring)**
- **URL**: http://localhost:5555
- **Features**: Monitor tasks, view worker status, see task history

### **Kibana (Elasticsearch GUI)**
- **URL**: http://localhost:5601
- **Features**: Search data, create visualizations, monitor indices

---

## **Common Operations**

### **Backup Database**
```powershell
# Create backup
docker-compose exec postgres pg_dump -U meadi_user meadi_db > backup.sql

# Or with timestamp
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
docker-compose exec postgres pg_dump -U meadi_user meadi_db > "backup_$timestamp.sql"
```

### **Restore Database**
```powershell
# Restore from backup
Get-Content backup.sql | docker-compose exec -T postgres psql -U meadi_user meadi_db
```

### **Reset Database (⚠️ DANGER)**
```powershell
# Stop services
docker-compose down

# Remove volumes (deletes all data!)
docker volume rm backend_postgres_data

# Restart
docker-compose up -d
```

### **View Logs**
```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f postgres
docker-compose logs -f redis
docker-compose logs -f elasticsearch

# Last 100 lines
docker-compose logs --tail=100 postgres
```

### **Service Commands**
```powershell
# Restart specific service
docker-compose restart postgres

# Stop all services
docker-compose stop

# Start all services
docker-compose start

# Remove all containers (keeps volumes)
docker-compose down

# Remove everything including volumes (⚠️ DELETES DATA)
docker-compose down -v
```

---

## **Troubleshooting**

### **PostgreSQL Connection Issues**
```powershell
# Check if PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Test connection from host
docker-compose exec postgres psql -U meadi_user -d meadi_db -c "SELECT 1;"

# Check port binding
netstat -an | findstr 5432
```

### **Redis Connection Issues**
```powershell
# Check if Redis is running
docker-compose ps redis

# Test connection
docker-compose exec redis redis-cli ping

# Check memory usage
docker-compose exec redis redis-cli INFO memory
```

### **Elasticsearch Issues**
```powershell
# Check if Elasticsearch is running
docker-compose ps elasticsearch

# Check cluster status
curl http://localhost:9200/_cluster/health

# Check logs
docker-compose logs elasticsearch

# Increase memory if needed (in docker-compose.yml)
# ES_JAVA_OPTS: "-Xms1g -Xmx1g"
```

### **Port Conflicts**
```powershell
# Check what's using port 5432
netstat -ano | findstr :5432

# Change port in docker-compose.yml if needed
ports:
  - "5433:5432"  # Use 5433 on host instead
```

---

## **Performance Tuning**

### **PostgreSQL**
```sql
# Check connection pool
SELECT count(*) FROM pg_stat_activity;

# Check slow queries
SELECT query, calls, total_time, mean_time 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;

# Vacuum database
VACUUM ANALYZE;
```

### **Redis**
```bash
# Check memory usage
INFO memory

# Get number of keys
DBSIZE

# Clear cache (DB 0)
SELECT 0
FLUSHDB
```

### **Elasticsearch**
```bash
# Check index size
GET /_cat/indices?v&s=store.size:desc

# Optimize index
POST /patients_search/_forcemerge?max_num_segments=1
```

---

## **Security Checklist**

- [ ] Change all default passwords in `.env`
- [ ] Use strong database passwords (16+ characters)
- [ ] Enable SSL for PostgreSQL in production
- [ ] Restrict PostgreSQL access to backend network only
- [ ] Enable Redis password authentication
- [ ] Disable Elasticsearch external access in production
- [ ] Set up regular automated backups
- [ ] Enable audit logging
- [ ] Use secrets management (Azure Key Vault, AWS Secrets Manager)
- [ ] Implement network policies for container communication

---

## **Next Steps**

1. ✅ Start Docker services: `docker-compose up -d`
2. ✅ Verify all services are healthy: `docker-compose ps`
3. ✅ Check database tables: Connect with PgAdmin or psql
4. ✅ Start backend API: `cd backend; python main.py`
5. ✅ Start frontend: `cd frontend; npm run dev`
6. ✅ Test complete workflow: Patient → Analysis → Report

---

## **Support**

For issues or questions:
- Check logs: `docker-compose logs -f`
- Review this documentation
- Check backend/DOCKER_SETUP_GUIDE.md for more details
- Review backend/ADVANCED_ARCHITECTURE_PLAN.md for API specifications
