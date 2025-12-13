-- Migration: Create Dashboard Support Tables
-- Purpose: Ensure tables required by the Dashboard (Diagnoses, Metrics, Notifications) exist and match Python models.

-- ============================================
-- 1. DIAGNOSES TABLE (Matches backend/models/diagnosis.py)
-- ============================================
DROP TABLE IF EXISTS diagnoses CASCADE;
CREATE TABLE diagnoses (
    id SERIAL PRIMARY KEY,
    diagnosis_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id) ON DELETE SET NULL,
    analysis_job_id INTEGER, -- Optional FK to analysis_jobs if it exists
    
    -- Basic Information
    title VARCHAR(200) NOT NULL,
    description TEXT,
    chief_complaint TEXT,
    
    -- Status and Priority
    status VARCHAR(50) DEFAULT 'draft' NOT NULL,
    priority VARCHAR(50) DEFAULT 'routine' NOT NULL,
    
    -- Clinical Information
    symptoms JSONB,
    vital_signs JSONB,
    medical_history TEXT,
    family_history TEXT,
    social_history TEXT,
    
    -- Diagnostic Codes
    icd_codes TEXT[],
    primary_diagnosis VARCHAR(200),
    secondary_diagnoses JSONB,
    
    -- Test Results
    lab_results JSONB,
    imaging_results JSONB,
    other_test_results JSONB,
    
    -- AI Analysis
    ai_findings JSONB,
    ai_confidence DECIMAL(5, 2),
    ai_recommendations JSONB,
    
    -- Clinical Assessment
    clinical_findings TEXT,
    differential_diagnoses JSONB,
    clinical_impression TEXT,
    treatment_plan TEXT,
    
    -- Provider Information
    ordering_physician VARCHAR(200),
    reviewing_physician VARCHAR(200),
    consulting_physicians JSONB,
    
    -- Timeline
    diagnosis_date TIMESTAMP NOT NULL,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    reviewed_at TIMESTAMP,
    
    -- Follow-up
    follow_up_required VARCHAR(10),
    follow_up_date TIMESTAMP,
    follow_up_notes TEXT,
    
    -- Images and Documents
    uploaded_images JSONB,
    uploaded_documents JSONB,
    
    -- Comments and Notes
    comments JSONB,
    internal_notes TEXT,
    
    -- Quality Metrics
    accuracy_score DECIMAL(5, 2),
    completeness_score DECIMAL(5, 2),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by VARCHAR(100),
    updated_by VARCHAR(100)
);

-- Indexes for diagnoses
CREATE INDEX IF NOT EXISTS idx_diagnoses_patient_id ON diagnoses(patient_id);
CREATE INDEX IF NOT EXISTS idx_diagnoses_diagnosis_id ON diagnoses(diagnosis_id);
CREATE INDEX IF NOT EXISTS idx_diagnoses_status ON diagnoses(status);
CREATE INDEX IF NOT EXISTS idx_diagnoses_date ON diagnoses(diagnosis_date);

-- ============================================
-- 2. SYSTEM METRICS TABLE (Matches backend/models/system_metric.py)
-- ============================================
DROP TABLE IF EXISTS system_metrics CASCADE;
CREATE TABLE system_metrics (
    id SERIAL PRIMARY KEY,
    
    -- Metric Identifier
    metric_name VARCHAR(100) NOT NULL,
    metric_type VARCHAR(50) NOT NULL,
    
    -- Metric Value
    value DECIMAL(20, 4) NOT NULL,
    unit VARCHAR(50),
    
    -- Context
    service VARCHAR(100),
    component VARCHAR(100),
    
    -- API Metrics
    endpoint VARCHAR(500),
    http_method VARCHAR(10),
    status_code INTEGER,
    response_time_ms INTEGER,
    
    -- Database Metrics
    query_count INTEGER,
    slow_query_count INTEGER,
    connection_pool_size INTEGER,
    active_connections INTEGER,
    
    -- Cache Metrics
    cache_hits INTEGER,
    cache_misses INTEGER,
    cache_hit_rate DECIMAL(5, 2),
    
    -- Celery/Queue Metrics
    queue_length INTEGER,
    active_tasks INTEGER,
    completed_tasks INTEGER,
    failed_tasks INTEGER,
    avg_task_duration_seconds DECIMAL(10, 2),
    
    -- AI Agent Metrics
    agent_name VARCHAR(100),
    agent_status VARCHAR(50),
    predictions_count INTEGER,
    avg_confidence_score DECIMAL(5, 2),
    
    -- System Resources
    cpu_usage_percent DECIMAL(5, 2),
    memory_usage_mb INTEGER,
    disk_usage_gb DECIMAL(10, 2),
    network_io_mb DECIMAL(10, 2),
    
    -- Health Status
    is_healthy BOOLEAN DEFAULT TRUE,
    error_count INTEGER DEFAULT 0,
    warning_count INTEGER DEFAULT 0,
    
    -- Additional Data
    tags JSONB,
    extra_data JSONB,
    
    -- Timestamp
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_system_metrics_name ON system_metrics(metric_name);
CREATE INDEX IF NOT EXISTS idx_system_metrics_timestamp ON system_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_system_metrics_service ON system_metrics(service);

-- ============================================
-- 3. NOTIFICATIONS TABLE (Matches backend/models/notification.py)
-- ============================================
DROP TABLE IF EXISTS notifications CASCADE;
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    notification_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Foreign Keys
    user_id INTEGER NOT NULL, -- Assuming users table exists
    patient_id INTEGER REFERENCES patients(id) ON DELETE SET NULL,
    analysis_job_id INTEGER,
    
    -- Notification Details
    type VARCHAR(50) NOT NULL,
    category VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    
    -- Action and Links
    action_url VARCHAR(500),
    action_label VARCHAR(100),
    
    -- Priority
    priority INTEGER DEFAULT 0,
    is_urgent BOOLEAN DEFAULT FALSE,
    
    -- Read Status
    is_read BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMP,
    
    -- Delivery Channels
    channels JSONB,
    
    -- Delivery Status
    email_sent BOOLEAN DEFAULT FALSE,
    email_sent_at TIMESTAMP,
    email_error TEXT,
    
    sms_sent BOOLEAN DEFAULT FALSE,
    sms_sent_at TIMESTAMP,
    sms_error TEXT,
    
    push_sent BOOLEAN DEFAULT FALSE,
    push_sent_at TIMESTAMP,
    push_error TEXT,
    
    -- Additional Data
    extra_data JSONB,
    
    -- Expiry
    expires_at TIMESTAMP,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_type ON notifications(type);
CREATE INDEX IF NOT EXISTS idx_notifications_category ON notifications(category);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read);

-- ============================================
-- 4. AUDIT LOGS TABLE (Matches backend/models/audit_log.py)
-- ============================================
DROP TABLE IF EXISTS audit_logs CASCADE;
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    
    -- Foreign Keys
    user_id INTEGER,
    
    -- Action Details
    action VARCHAR(50) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id VARCHAR(100),
    resource_name VARCHAR(200),
    
    -- Description
    description TEXT NOT NULL,
    
    -- Changes
    old_values JSONB,
    new_values JSONB,
    changed_fields JSONB,
    
    -- Request Details
    ip_address INET,
    user_agent TEXT,
    request_method VARCHAR(10),
    request_path VARCHAR(500),
    request_id VARCHAR(100),
    
    -- Result
    status_code INTEGER,
    success VARCHAR(10),
    error_message TEXT,
    
    -- Performance
    duration_ms INTEGER,
    
    -- Metadata
    tags JSONB,
    extra_data JSONB,
    
    -- Timestamp
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);
CREATE INDEX IF NOT EXISTS idx_audit_logs_resource_type ON audit_logs(resource_type);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);
