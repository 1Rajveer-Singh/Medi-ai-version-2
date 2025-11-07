# 🏗️ Meadi-AI Advanced Backend Architecture Plan

## 📊 Executive Summary
Ultra-advanced, production-grade backend infrastructure with Docker-based databases (PostgreSQL, Elasticsearch, Redis) for the Meadi-AI medical analysis platform.

**Date Created:** November 6, 2025  
**Architecture Version:** 2.0  
**Status:** Implementation Plan

---

## 🎯 Architecture Goals

### Primary Objectives
1. **Zero Duplication** - Single source of truth for all endpoints
2. **Scalable Infrastructure** - Docker containerization for all services
3. **High Performance** - Redis caching, Elasticsearch search
4. **Data Integrity** - PostgreSQL for relational data
5. **Real-time Sync** - WebSocket support for live updates
6. **Complete API Coverage** - All frontend pages fully supported

### Technical Stack
- **Primary DB:** PostgreSQL 16 (Relational data, ACID compliance)
- **Search Engine:** Elasticsearch 8.11 (Full-text search, analytics)
- **Cache Layer:** Redis 7.2 (Session, real-time data, job queue)
- **API Framework:** FastAPI 0.104+ (Async, high performance)
- **Task Queue:** Celery + Redis (Background jobs)
- **Container:** Docker Compose (Orchestration)
- **ORM:** SQLAlchemy 2.0 (Database abstraction)

---

## 📐 Database Architecture

### 🐘 PostgreSQL Schema Design

#### Core Tables

**1. patients** (Primary patient records)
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
    
    -- Identity Information
    identity_type VARCHAR(50),
    identity_number VARCHAR(100),
    identity_expiry DATE,
    
    -- Contact Information
    email VARCHAR(255),
    phone VARCHAR(20),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    zip_code VARCHAR(20),
    country VARCHAR(100),
    
    -- Emergency Contact
    emergency_contact_name VARCHAR(200),
    emergency_contact_relationship VARCHAR(100),
    emergency_contact_phone VARCHAR(20),
    emergency_contact_email VARCHAR(255),
    
    -- Insurance
    insurance_provider VARCHAR(200),
    policy_number VARCHAR(100),
    group_number VARCHAR(100),
    insurance_expiry DATE,
    
    -- Previous Hospital
    previous_hospital_name VARCHAR(200),
    previous_hospital_city VARCHAR(100),
    previous_hospital_state VARCHAR(100),
    previous_hospital_mrn VARCHAR(100),
    
    -- Consents
    treatment_consent BOOLEAN DEFAULT false,
    data_sharing_consent BOOLEAN DEFAULT false,
    research_consent BOOLEAN DEFAULT false,
    
    -- Metadata
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    
    -- Full-text search
    search_vector TSVECTOR,
    
    CONSTRAINT valid_status CHECK (status IN ('active', 'inactive', 'archived', 'deceased'))
);

CREATE INDEX idx_patients_mrn ON patients(mrn);
CREATE INDEX idx_patients_name ON patients(last_name, first_name);
CREATE INDEX idx_patients_email ON patients(email);
CREATE INDEX idx_patients_phone ON patients(phone);
CREATE INDEX idx_patients_search ON patients USING GIN(search_vector);
```

**2. medical_records** (Patient medical history)
```sql
CREATE TABLE medical_records (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    record_type VARCHAR(50) NOT NULL, -- diagnosis, procedure, medication, allergy, vital_signs
    record_date TIMESTAMP NOT NULL,
    
    -- Record Details
    title VARCHAR(200) NOT NULL,
    description TEXT,
    severity VARCHAR(20), -- low, medium, high, critical
    status VARCHAR(20) DEFAULT 'active',
    
    -- Diagnosis specific
    icd_code VARCHAR(20),
    diagnosis_code VARCHAR(50),
    
    -- Medication specific
    medication_name VARCHAR(200),
    dosage VARCHAR(100),
    frequency VARCHAR(100),
    start_date DATE,
    end_date DATE,
    
    -- Procedure specific
    procedure_code VARCHAR(50),
    procedure_name VARCHAR(200),
    procedure_date DATE,
    
    -- Provider
    provider_name VARCHAR(200),
    provider_id VARCHAR(100),
    department VARCHAR(100),
    
    -- Metadata
    notes TEXT,
    attachments JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    
    CONSTRAINT valid_record_type CHECK (record_type IN ('diagnosis', 'procedure', 'medication', 'allergy', 'vital_signs', 'lab_result'))
);

CREATE INDEX idx_medical_records_patient ON medical_records(patient_id);
CREATE INDEX idx_medical_records_type ON medical_records(record_type);
CREATE INDEX idx_medical_records_date ON medical_records(record_date DESC);
CREATE INDEX idx_medical_records_status ON medical_records(status);
```

**3. analysis_jobs** (AI analysis tracking)
```sql
CREATE TABLE analysis_jobs (
    id SERIAL PRIMARY KEY,
    job_id VARCHAR(100) UNIQUE NOT NULL, -- Celery task ID
    patient_id INTEGER REFERENCES patients(id) ON DELETE SET NULL,
    
    -- Job Configuration
    analysis_type VARCHAR(50) NOT NULL, -- imaging, clinical, drug, comprehensive
    priority VARCHAR(20) DEFAULT 'normal',
    requested_agents TEXT[], -- Array of agent names
    
    -- Input Data
    input_data JSONB NOT NULL,
    file_paths TEXT[],
    dicom_study_id VARCHAR(100),
    
    -- Job Status
    status VARCHAR(30) DEFAULT 'pending',
    progress INTEGER DEFAULT 0,
    current_step VARCHAR(100),
    
    -- Results
    results JSONB,
    confidence_score DECIMAL(5,2),
    findings_count INTEGER DEFAULT 0,
    recommendations_count INTEGER DEFAULT 0,
    
    -- Execution Details
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    duration_seconds INTEGER,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    
    CONSTRAINT valid_status CHECK (status IN ('pending', 'queued', 'processing', 'completed', 'failed', 'cancelled')),
    CONSTRAINT valid_priority CHECK (priority IN ('low', 'normal', 'high', 'urgent'))
);

CREATE INDEX idx_analysis_jobs_job_id ON analysis_jobs(job_id);
CREATE INDEX idx_analysis_jobs_patient ON analysis_jobs(patient_id);
CREATE INDEX idx_analysis_jobs_status ON analysis_jobs(status);
CREATE INDEX idx_analysis_jobs_type ON analysis_jobs(analysis_type);
CREATE INDEX idx_analysis_jobs_created ON analysis_jobs(created_at DESC);
```

**4. reports** (Generated PDF reports)
```sql
CREATE TABLE reports (
    id SERIAL PRIMARY KEY,
    report_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    analysis_job_id INTEGER REFERENCES analysis_jobs(id) ON DELETE SET NULL,
    
    -- Report Details
    report_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    
    -- File Information
    filename VARCHAR(255) NOT NULL,
    file_path TEXT NOT NULL,
    file_size BIGINT,
    file_format VARCHAR(20) DEFAULT 'pdf',
    
    -- Content
    content_summary TEXT,
    findings JSONB,
    recommendations JSONB,
    metadata JSONB,
    
    -- Classification
    priority VARCHAR(20),
    status VARCHAR(20) DEFAULT 'generated',
    tags TEXT[],
    
    -- Access Control
    is_confidential BOOLEAN DEFAULT true,
    shared_with TEXT[],
    access_count INTEGER DEFAULT 0,
    last_accessed_at TIMESTAMP,
    
    -- Timestamps
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    
    CONSTRAINT valid_report_type CHECK (report_type IN ('analysis', 'imaging', 'clinical', 'drug', 'comprehensive', 'custom'))
);

CREATE INDEX idx_reports_report_id ON reports(report_id);
CREATE INDEX idx_reports_patient ON reports(patient_id);
CREATE INDEX idx_reports_type ON reports(report_type);
CREATE INDEX idx_reports_created ON reports(created_at DESC);
CREATE INDEX idx_reports_tags ON reports USING GIN(tags);
```

**5. imaging_studies** (DICOM and medical imaging)
```sql
CREATE TABLE imaging_studies (
    id SERIAL PRIMARY KEY,
    study_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    
    -- DICOM Metadata
    study_instance_uid VARCHAR(255),
    series_instance_uid VARCHAR(255),
    accession_number VARCHAR(100),
    
    -- Study Details
    modality VARCHAR(20), -- CT, MRI, X-RAY, ULTRASOUND, PET
    body_part VARCHAR(100),
    study_description TEXT,
    study_date DATE,
    study_time TIME,
    
    -- Technical Details
    manufacturer VARCHAR(100),
    model_name VARCHAR(100),
    slice_thickness DECIMAL(10,2),
    image_count INTEGER,
    
    -- File Storage
    file_paths TEXT[],
    storage_location TEXT,
    file_size BIGINT,
    
    -- Analysis
    analysis_status VARCHAR(30) DEFAULT 'pending',
    analysis_results JSONB,
    ai_findings JSONB,
    radiologist_notes TEXT,
    
    -- Quality Metrics
    image_quality VARCHAR(20),
    contrast_used BOOLEAN,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    uploaded_by VARCHAR(100),
    
    CONSTRAINT valid_modality CHECK (modality IN ('CT', 'MRI', 'X-RAY', 'ULTRASOUND', 'PET', 'MAMMOGRAPHY', 'OTHER'))
);

CREATE INDEX idx_imaging_studies_patient ON imaging_studies(patient_id);
CREATE INDEX idx_imaging_studies_study_id ON imaging_studies(study_id);
CREATE INDEX idx_imaging_studies_modality ON imaging_studies(modality);
CREATE INDEX idx_imaging_studies_date ON imaging_studies(study_date DESC);
```

**6. notifications** (User notifications)
```sql
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    notification_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Target
    user_id VARCHAR(100) NOT NULL,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    
    -- Notification Details
    type VARCHAR(50) NOT NULL, -- analysis_complete, report_ready, alert, info
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    priority VARCHAR(20) DEFAULT 'normal',
    
    -- Related Entities
    related_entity_type VARCHAR(50),
    related_entity_id VARCHAR(100),
    
    -- Actions
    action_url TEXT,
    action_label VARCHAR(100),
    
    -- Status
    is_read BOOLEAN DEFAULT false,
    is_archived BOOLEAN DEFAULT false,
    read_at TIMESTAMP,
    
    -- Delivery
    delivery_channels TEXT[], -- ['web', 'email', 'sms']
    sent_at TIMESTAMP,
    
    -- Metadata
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    
    CONSTRAINT valid_type CHECK (type IN ('analysis_complete', 'report_ready', 'alert', 'info', 'warning', 'error')),
    CONSTRAINT valid_priority CHECK (priority IN ('low', 'normal', 'high', 'urgent'))
);

CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_patient ON notifications(patient_id);
CREATE INDEX idx_notifications_read ON notifications(is_read, created_at DESC);
CREATE INDEX idx_notifications_type ON notifications(type);
```

**7. audit_logs** (System audit trail)
```sql
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    
    -- Event Details
    event_type VARCHAR(50) NOT NULL,
    event_action VARCHAR(50) NOT NULL,
    event_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Actor
    user_id VARCHAR(100),
    user_email VARCHAR(255),
    ip_address VARCHAR(50),
    user_agent TEXT,
    
    -- Target
    entity_type VARCHAR(50),
    entity_id VARCHAR(100),
    
    -- Changes
    old_values JSONB,
    new_values JSONB,
    changes JSONB,
    
    -- Context
    request_id VARCHAR(100),
    session_id VARCHAR(100),
    api_endpoint TEXT,
    http_method VARCHAR(10),
    
    -- Result
    status VARCHAR(20),
    error_message TEXT,
    
    -- Metadata
    metadata JSONB,
    
    CONSTRAINT valid_event_type CHECK (event_type IN ('patient', 'analysis', 'report', 'user', 'system', 'security'))
);

CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(event_timestamp DESC);
CREATE INDEX idx_audit_logs_event ON audit_logs(event_type, event_action);
```

**8. system_metrics** (Performance monitoring)
```sql
CREATE TABLE system_metrics (
    id SERIAL PRIMARY KEY,
    
    -- Timestamp
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- API Metrics
    endpoint TEXT,
    http_method VARCHAR(10),
    response_time_ms INTEGER,
    status_code INTEGER,
    request_count INTEGER DEFAULT 1,
    
    -- System Resources
    cpu_usage DECIMAL(5,2),
    memory_usage DECIMAL(5,2),
    disk_usage DECIMAL(5,2),
    
    -- Database Metrics
    db_connection_count INTEGER,
    db_query_time_ms INTEGER,
    db_active_queries INTEGER,
    
    -- Cache Metrics
    cache_hit_rate DECIMAL(5,2),
    cache_memory_usage BIGINT,
    
    -- Job Queue Metrics
    pending_jobs INTEGER,
    active_jobs INTEGER,
    failed_jobs INTEGER,
    
    -- Metadata
    node_id VARCHAR(100),
    metadata JSONB
);

CREATE INDEX idx_system_metrics_recorded ON system_metrics(recorded_at DESC);
CREATE INDEX idx_system_metrics_endpoint ON system_metrics(endpoint);
```

---

### 🔍 Elasticsearch Indices

**1. patients_search** (Fast patient lookup)
```json
{
  "mappings": {
    "properties": {
      "patient_id": { "type": "integer" },
      "mrn": { "type": "keyword" },
      "full_name": { "type": "text", "analyzer": "standard" },
      "first_name": { "type": "text" },
      "last_name": { "type": "text" },
      "email": { "type": "keyword" },
      "phone": { "type": "keyword" },
      "date_of_birth": { "type": "date" },
      "status": { "type": "keyword" },
      "tags": { "type": "keyword" },
      "created_at": { "type": "date" },
      "suggest": {
        "type": "completion",
        "analyzer": "standard"
      }
    }
  }
}
```

**2. medical_records_search** (Medical history search)
```json
{
  "mappings": {
    "properties": {
      "record_id": { "type": "integer" },
      "patient_id": { "type": "integer" },
      "record_type": { "type": "keyword" },
      "title": { "type": "text" },
      "description": { "type": "text" },
      "icd_code": { "type": "keyword" },
      "medication_name": { "type": "text" },
      "procedure_name": { "type": "text" },
      "provider_name": { "type": "text" },
      "record_date": { "type": "date" },
      "severity": { "type": "keyword" },
      "tags": { "type": "keyword" }
    }
  }
}
```

**3. reports_search** (Report full-text search)
```json
{
  "mappings": {
    "properties": {
      "report_id": { "type": "keyword" },
      "patient_id": { "type": "integer" },
      "title": { "type": "text" },
      "content_summary": { "type": "text" },
      "report_type": { "type": "keyword" },
      "findings": { "type": "nested" },
      "recommendations": { "type": "nested" },
      "tags": { "type": "keyword" },
      "generated_at": { "type": "date" },
      "priority": { "type": "keyword" }
    }
  }
}
```

**4. analysis_jobs_search** (Job tracking and analytics)
```json
{
  "mappings": {
    "properties": {
      "job_id": { "type": "keyword" },
      "patient_id": { "type": "integer" },
      "analysis_type": { "type": "keyword" },
      "status": { "type": "keyword" },
      "priority": { "type": "keyword" },
      "confidence_score": { "type": "float" },
      "duration_seconds": { "type": "integer" },
      "created_at": { "type": "date" },
      "completed_at": { "type": "date" }
    }
  }
}
```

---

### 🔴 Redis Data Structures

**1. Session Management**
```
Key: session:{session_id}
Type: Hash
TTL: 24 hours
Fields:
  - user_id
  - email
  - role
  - permissions
  - created_at
  - last_activity
```

**2. Analysis Job Status**
```
Key: job:{job_id}
Type: Hash
TTL: 7 days
Fields:
  - status
  - progress
  - current_step
  - started_at
  - estimated_completion
```

**3. Real-time Notifications**
```
Key: notifications:{user_id}
Type: List
Limit: 100 items
Fields: JSON strings of notification objects
```

**4. Rate Limiting**
```
Key: ratelimit:{user_id}:{endpoint}
Type: String
TTL: 60 seconds
Value: Request count
```

**5. Cache: Patient Data**
```
Key: cache:patient:{patient_id}
Type: String (JSON)
TTL: 5 minutes
Value: Full patient object
```

**6. Cache: Report List**
```
Key: cache:reports:list:{filters_hash}
Type: String (JSON)
TTL: 2 minutes
Value: Paginated report list
```

**7. WebSocket Connections**
```
Key: ws:connections:{user_id}
Type: Set
Members: Connection IDs
```

**8. Celery Task Queue**
```
Queue Names:
  - celery:default (Default priority)
  - celery:high (High priority)
  - celery:low (Low priority)
```

---

## 🌐 Complete API Endpoint Map

### Frontend Page → Backend API Mapping

#### **1. LandingPage.jsx**
```
No API calls needed (Static content)
```

#### **2. SimpleDashboard.jsx**
```javascript
GET /api/v1/dashboard/overview
  → Response: {
      total_patients, active_analyses, reports_generated,
      recent_activity[], system_health{}
    }

GET /api/v1/dashboard/stats
  → Response: {
      today_stats{}, week_stats{}, month_stats{}
    }

GET /api/v1/dashboard/recent-analyses
  → Query: limit=5
  → Response: [{job_id, patient_name, type, status, created_at}]

GET /api/v1/dashboard/recent-reports
  → Query: limit=5
  → Response: [{report_id, title, patient_name, generated_at}]
```

#### **3. SimplePatientsPage.jsx**
```javascript
GET /api/v1/patients
  → Query: page, limit, search, status, sort
  → Response: {
      patients: [], total, page, pages
    }

GET /api/v1/patients/{patient_id}
  → Response: Full patient object

POST /api/v1/patients
  → Body: Patient data
  → Response: Created patient object

PUT /api/v1/patients/{patient_id}
  → Body: Updated fields
  → Response: Updated patient object

DELETE /api/v1/patients/{patient_id}
  → Response: {success: true}

GET /api/v1/patients/{patient_id}/medical-history
  → Response: [{record_type, date, description}]

GET /api/v1/patients/search
  → Query: q (search term)
  → Response: [{id, mrn, name, highlights}]
```

#### **4. AnalyzePage.jsx**
```javascript
POST /api/v1/analysis/upload-dicom
  → Body: FormData with DICOM files
  → Response: {study_id, file_count, preview_url}

POST /api/v1/analysis/start
  → Body: {
      patient_id, analysis_type, files[],
      requested_agents[], priority
    }
  → Response: {
      job_id, status, estimated_duration
    }

GET /api/v1/analysis/job/{job_id}
  → Response: {
      job_id, status, progress, current_step,
      results, confidence, findings[]
    }

GET /api/v1/analysis/job/{job_id}/stream
  → WebSocket endpoint for real-time updates

POST /api/v1/analysis/cancel/{job_id}
  → Response: {success: true}

GET /api/v1/analysis/history
  → Query: patient_id, limit, offset
  → Response: [{job_id, type, status, created_at}]
```

#### **5. ReportsPage.jsx**
```javascript
POST /api/v1/reports/generate-pdf
  → Body: {
      patient_id, analysis_job_id, data{}
    }
  → Response: {
      report_id, filename, file_path
    }

GET /api/v1/reports/list
  → Query: limit, offset, type, patient_id, date_from, date_to
  → Response: [{
      report_id, title, patient_name, type,
      file_size, generated_at
    }]

GET /api/v1/reports/download/{report_id}
  → Response: File stream (PDF)

DELETE /api/v1/reports/delete/{report_id}
  → Response: {success: true}

GET /api/v1/reports/stats
  → Response: {
      total_reports, total_size, by_type{}
    }

GET /api/v1/reports/{report_id}/preview
  → Response: {
      metadata, summary, preview_images[]
    }

GET /api/v1/reports/search
  → Query: q, filters{}
  → Response: [{report_id, title, highlights}]
```

#### **6. InsightsPage.jsx**
```javascript
GET /api/v1/insights/overview
  → Response: {
      key_metrics[], trends[], predictions[]
    }

GET /api/v1/insights/trends
  → Query: period, metric_type
  → Response: {
      labels[], datasets[], comparison{}
    }

GET /api/v1/insights/patient-analytics
  → Query: patient_id
  → Response: {
      health_score, risk_factors[], timeline[]
    }

GET /api/v1/insights/system-performance
  → Response: {
      api_latency[], success_rate, throughput
    }

GET /api/v1/insights/ai-performance
  → Response: {
      accuracy_by_agent[], confidence_distribution
    }
```

#### **7. SafetyPage.jsx / EnhancedSafetyPage.jsx**
```javascript
POST /api/v1/safety/drug-interaction-check
  → Body: {
      patient_id, medications[], new_medication
    }
  → Response: {
      interactions[], severity, recommendations[]
    }

GET /api/v1/safety/patient-alerts/{patient_id}
  → Response: {
      allergies[], contraindications[], warnings[]
    }

POST /api/v1/safety/adverse-event-report
  → Body: {
      patient_id, event_type, description, severity
    }
  → Response: {report_id, status}

GET /api/v1/safety/drug-database/search
  → Query: q (drug name)
  → Response: [{
      drug_name, interactions[], side_effects[]
    }]
```

#### **8. Agent Pages (AgentImageAnalysis, AgentDrugInteraction, etc.)**
```javascript
POST /api/v1/agents/{agent_name}/analyze
  → Body: {
      patient_id, input_data{}, options{}
    }
  → Response: {
      task_id, status, preliminary_results
    }

GET /api/v1/agents/{agent_name}/status/{task_id}
  → Response: {
      status, progress, results, confidence
    }

GET /api/v1/agents/available
  → Response: [{
      agent_name, description, capabilities[],
      status, version
    }]

GET /api/v1/agents/{agent_name}/history
  → Query: patient_id, limit
  → Response: [{
      task_id, patient_name, results, created_at
    }]
```

#### **9. ProfilePage.jsx**
```javascript
GET /api/v1/users/profile
  → Response: {
      user_id, email, name, role, preferences{}
    }

PUT /api/v1/users/profile
  → Body: {name, email, preferences}
  → Response: Updated profile

PUT /api/v1/users/password
  → Body: {old_password, new_password}
  → Response: {success: true}

GET /api/v1/users/activity-log
  → Query: limit, offset
  → Response: [{
      action, timestamp, details
    }]
```

#### **10. SettingsPage.jsx**
```javascript
GET /api/v1/settings/system
  → Response: {
      ai_config{}, notifications{}, security{}
    }

PUT /api/v1/settings/system
  → Body: Updated settings
  → Response: {success: true}

GET /api/v1/settings/integrations
  → Response: [{
      service_name, status, config{}
    }]

POST /api/v1/settings/integrations/test
  → Body: {service_name, credentials}
  → Response: {connected: true, message}
```

#### **11. AIConfigurationPage.jsx**
```javascript
GET /api/v1/ai/config
  → Response: {
      models[], agents[], thresholds{}
    }

PUT /api/v1/ai/config
  → Body: Updated config
  → Response: {success: true}

POST /api/v1/ai/models/test
  → Body: {model_name, test_data}
  → Response: {
      results, accuracy, latency
    }

GET /api/v1/ai/models/performance
  → Response: [{
      model_name, accuracy, avg_latency
    }]
```

#### **12. TeamCollaborationPage.jsx**
```javascript
GET /api/v1/team/members
  → Response: [{
      user_id, name, role, status, last_active
    }]

POST /api/v1/team/invite
  → Body: {email, role}
  → Response: {invite_id, status}

GET /api/v1/team/shared-cases
  → Response: [{
      case_id, patient_name, shared_by, members[]
    }]

POST /api/v1/team/share-case
  → Body: {patient_id, user_ids[], permissions}
  → Response: {share_id, access_link}

GET /api/v1/team/chat/{case_id}
  → Response: [{
      message_id, user_name, message, timestamp
    }]

POST /api/v1/team/chat/{case_id}
  → Body: {message}
  → Response: {message_id, timestamp}
```

#### **13. NotificationPanel.jsx**
```javascript
GET /api/v1/notifications
  → Query: limit, offset, is_read
  → Response: [{
      notification_id, type, title, message,
      created_at, is_read
    }]

PUT /api/v1/notifications/{notification_id}/read
  → Response: {success: true}

PUT /api/v1/notifications/mark-all-read
  → Response: {count: 10}

DELETE /api/v1/notifications/{notification_id}
  → Response: {success: true}

GET /api/v1/notifications/unread-count
  → Response: {count: 5}

GET /api/v1/notifications/stream
  → WebSocket for real-time notifications
```

---

## 🐳 Docker Compose Configuration

### Complete docker-compose.yml

```yaml
version: '3.8'

services:
  # PostgreSQL - Primary Database
  postgres:
    image: postgres:16-alpine
    container_name: meadi-postgres
    environment:
      POSTGRES_DB: meadi_db
      POSTGRES_USER: meadi_user
      POSTGRES_PASSWORD: meadi_secure_password_2025
      PGDATA: /var/lib/postgresql/data/pgdata
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backend/database/init.sql:/docker-entrypoint-initdb.d/init.sql
    networks:
      - meadi-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U meadi_user -d meadi_db"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  # Redis - Cache & Queue
  redis:
    image: redis:7.2-alpine
    container_name: meadi-redis
    command: redis-server --appendonly yes --requirepass meadi_redis_password_2025
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - meadi-network
    healthcheck:
      test: ["CMD", "redis-cli", "--raw", "incr", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  # Elasticsearch - Search Engine
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
    container_name: meadi-elasticsearch
    environment:
      - discovery.type=single-node
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
      - xpack.security.enabled=false
      - xpack.security.enrollment.enabled=false
    ports:
      - "9200:9200"
      - "9300:9300"
    volumes:
      - elasticsearch_data:/usr/share/elasticsearch/data
    networks:
      - meadi-network
    healthcheck:
      test: ["CMD-SHELL", "curl -f http://localhost:9200/_cluster/health || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 5
    restart: unless-stopped
    mem_limit: 1g

  # Kibana - Elasticsearch UI (Optional)
  kibana:
    image: docker.elastic.co/kibana/kibana:8.11.0
    container_name: meadi-kibana
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    ports:
      - "5601:5601"
    networks:
      - meadi-network
    depends_on:
      - elasticsearch
    restart: unless-stopped

  # FastAPI Backend
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: meadi-backend
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload
    environment:
      - DATABASE_URL=postgresql://meadi_user:meadi_secure_password_2025@postgres:5432/meadi_db
      - REDIS_URL=redis://:meadi_redis_password_2025@redis:6379/0
      - ELASTICSEARCH_URL=http://elasticsearch:9200
      - CELERY_BROKER_URL=redis://:meadi_redis_password_2025@redis:6379/1
      - CELERY_RESULT_BACKEND=redis://:meadi_redis_password_2025@redis:6379/2
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
      - ./Output:/app/Output
      - ./DATA:/app/DATA
    networks:
      - meadi-network
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      elasticsearch:
        condition: service_healthy
    restart: unless-stopped

  # Celery Worker
  celery-worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: meadi-celery-worker
    command: celery -A celery_app worker --loglevel=info --concurrency=4
    environment:
      - DATABASE_URL=postgresql://meadi_user:meadi_secure_password_2025@postgres:5432/meadi_db
      - REDIS_URL=redis://:meadi_redis_password_2025@redis:6379/0
      - ELASTICSEARCH_URL=http://elasticsearch:9200
      - CELERY_BROKER_URL=redis://:meadi_redis_password_2025@redis:6379/1
      - CELERY_RESULT_BACKEND=redis://:meadi_redis_password_2025@redis:6379/2
    volumes:
      - ./backend:/app
      - ./DATA:/app/DATA
    networks:
      - meadi-network
    depends_on:
      - postgres
      - redis
      - backend
    restart: unless-stopped

  # Celery Beat (Scheduled Tasks)
  celery-beat:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: meadi-celery-beat
    command: celery -A celery_app beat --loglevel=info
    environment:
      - DATABASE_URL=postgresql://meadi_user:meadi_secure_password_2025@postgres:5432/meadi_db
      - REDIS_URL=redis://:meadi_redis_password_2025@redis:6379/0
      - CELERY_BROKER_URL=redis://:meadi_redis_password_2025@redis:6379/1
      - CELERY_RESULT_BACKEND=redis://:meadi_redis_password_2025@redis:6379/2
    volumes:
      - ./backend:/app
    networks:
      - meadi-network
    depends_on:
      - postgres
      - redis
      - backend
    restart: unless-stopped

  # Flower - Celery Monitoring
  flower:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: meadi-flower
    command: celery -A celery_app flower --port=5555
    environment:
      - CELERY_BROKER_URL=redis://:meadi_redis_password_2025@redis:6379/1
      - CELERY_RESULT_BACKEND=redis://:meadi_redis_password_2025@redis:6379/2
    ports:
      - "5555:5555"
    networks:
      - meadi-network
    depends_on:
      - redis
      - celery-worker
    restart: unless-stopped

  # Nginx - Reverse Proxy (Optional)
  nginx:
    image: nginx:alpine
    container_name: meadi-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
    networks:
      - meadi-network
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
    driver: local
  redis_data:
    driver: local
  elasticsearch_data:
    driver: local

networks:
  meadi-network:
    driver: bridge
```

---

## 📦 Implementation Checklist

### Phase 1: Database Setup (Week 1)
- [ ] Create PostgreSQL schema with all 8 tables
- [ ] Set up database migrations (Alembic)
- [ ] Create Elasticsearch indices
- [ ] Configure Redis data structures
- [ ] Write seed data scripts
- [ ] Set up database backup strategy

### Phase 2: Docker Infrastructure (Week 1)
- [ ] Create docker-compose.yml
- [ ] Write Dockerfiles for backend services
- [ ] Configure environment variables
- [ ] Set up volume mounts
- [ ] Test container orchestration
- [ ] Configure health checks

### Phase 3: Core API Development (Week 2-3)
- [ ] Implement all patient endpoints
- [ ] Implement analysis job endpoints
- [ ] Implement report generation endpoints
- [ ] Implement search endpoints (Elasticsearch)
- [ ] Implement notification system
- [ ] Add WebSocket support for real-time updates

### Phase 4: Advanced Features (Week 3-4)
- [ ] Implement caching layer (Redis)
- [ ] Add rate limiting
- [ ] Set up audit logging
- [ ] Implement full-text search
- [ ] Add system metrics collection
- [ ] Create admin dashboard endpoints

### Phase 5: Integration & Testing (Week 4-5)
- [ ] Update all frontend API calls
- [ ] Test end-to-end workflows
- [ ] Load testing and optimization
- [ ] Security audit
- [ ] Documentation generation
- [ ] Deployment preparation

---

## 🔐 Security Considerations

1. **Authentication**: JWT tokens with Redis session management
2. **Authorization**: Role-based access control (RBAC)
3. **Data Encryption**: TLS for all connections, encrypted fields in DB
4. **Audit Trail**: Complete logging of all data access
5. **Rate Limiting**: Redis-based rate limiting per user/endpoint
6. **Input Validation**: Pydantic models for all requests
7. **SQL Injection**: SQLAlchemy ORM prevents direct SQL
8. **CORS**: Configured for frontend domain only

---

## 📊 Performance Targets

- API Response Time: < 200ms (95th percentile)
- Database Query Time: < 50ms (average)
- Cache Hit Rate: > 80%
- Analysis Job Processing: < 5 minutes (average)
- Report Generation: < 10 seconds
- Concurrent Users: 1000+
- Requests per Second: 500+

---

## 🚀 Next Steps

1. **Review this architecture plan** - Validate with stakeholders
2. **Set up Docker environment** - Run `docker-compose up`
3. **Create database migrations** - Use Alembic
4. **Implement core endpoints** - Start with patients and analysis
5. **Update frontend integration** - Connect to new API structure

---

**Architecture Version:** 2.0  
**Last Updated:** November 6, 2025  
**Status:** Ready for Implementation
