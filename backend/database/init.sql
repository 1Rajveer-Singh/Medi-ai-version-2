-- Meadi-AI Database Initialization Script
-- PostgreSQL 16+
-- Created: November 6, 2025

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- For fuzzy text search
CREATE EXTENSION IF NOT EXISTS "btree_gin"; -- For multi-column indexes

-- ============================================
-- 1. PATIENTS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS patients (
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
    country VARCHAR(100) DEFAULT 'USA',
    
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
    treatment_consent BOOLEAN DEFAULT FALSE,
    data_sharing_consent BOOLEAN DEFAULT FALSE,
    research_consent BOOLEAN DEFAULT FALSE,
    
    -- Metadata
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'archived', 'deceased')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    
    -- Full-text search
    search_vector TSVECTOR
);

-- Indexes for patients
CREATE INDEX IF NOT EXISTS idx_patients_mrn ON patients(mrn);
CREATE INDEX IF NOT EXISTS idx_patients_name ON patients(last_name, first_name);
CREATE INDEX IF NOT EXISTS idx_patients_email ON patients(email) WHERE email IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_patients_phone ON patients(phone) WHERE phone IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_patients_status ON patients(status);
CREATE INDEX IF NOT EXISTS idx_patients_created_at ON patients(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_patients_search ON patients USING GIN(search_vector);

-- Trigger to update search_vector
CREATE OR REPLACE FUNCTION patients_search_vector_update() RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector := 
        setweight(to_tsvector('english', COALESCE(NEW.first_name, '')), 'A') ||
        setweight(to_tsvector('english', COALESCE(NEW.last_name, '')), 'A') ||
        setweight(to_tsvector('english', COALESCE(NEW.mrn, '')), 'B') ||
        setweight(to_tsvector('english', COALESCE(NEW.email, '')), 'C');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER patients_search_vector_trigger
    BEFORE INSERT OR UPDATE ON patients
    FOR EACH ROW EXECUTE FUNCTION patients_search_vector_update();

-- ============================================
-- 2. MEDICAL RECORDS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS medical_records (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    record_type VARCHAR(50) NOT NULL CHECK (record_type IN ('diagnosis', 'procedure', 'medication', 'allergy', 'vital_signs', 'lab_result')),
    record_date TIMESTAMP NOT NULL,
    
    -- Record Details
    title VARCHAR(200) NOT NULL,
    description TEXT,
    severity VARCHAR(20) CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'resolved', 'chronic')),
    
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by VARCHAR(100)
);

-- Indexes for medical_records
CREATE INDEX IF NOT EXISTS idx_medical_records_patient ON medical_records(patient_id);
CREATE INDEX IF NOT EXISTS idx_medical_records_type ON medical_records(record_type);
CREATE INDEX IF NOT EXISTS idx_medical_records_date ON medical_records(record_date DESC);
CREATE INDEX IF NOT EXISTS idx_medical_records_status ON medical_records(status);
CREATE INDEX IF NOT EXISTS idx_medical_records_severity ON medical_records(severity) WHERE severity IS NOT NULL;

-- ============================================
-- 3. ANALYSIS JOBS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS analysis_jobs (
    id SERIAL PRIMARY KEY,
    job_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id) ON DELETE SET NULL,
    
    -- Job Configuration
    analysis_type VARCHAR(50) NOT NULL CHECK (analysis_type IN ('imaging', 'clinical', 'drug', 'comprehensive', 'custom')),
    priority VARCHAR(20) DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high', 'urgent')),
    requested_agents TEXT[],
    
    -- Input Data
    input_data JSONB NOT NULL,
    file_paths TEXT[],
    dicom_study_id VARCHAR(100),
    
    -- Job Status
    status VARCHAR(30) DEFAULT 'pending' CHECK (status IN ('pending', 'queued', 'processing', 'completed', 'failed', 'cancelled')),
    progress INTEGER DEFAULT 0 CHECK (progress >= 0 AND progress <= 100),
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by VARCHAR(100)
);

-- Indexes for analysis_jobs
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_job_id ON analysis_jobs(job_id);
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_patient ON analysis_jobs(patient_id) WHERE patient_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_status ON analysis_jobs(status);
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_type ON analysis_jobs(analysis_type);
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_created ON analysis_jobs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_priority_status ON analysis_jobs(priority, status);

-- ============================================
-- 4. REPORTS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS reports (
    id SERIAL PRIMARY KEY,
    report_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    analysis_job_id INTEGER REFERENCES analysis_jobs(id) ON DELETE SET NULL,
    
    -- Report Details
    report_type VARCHAR(50) NOT NULL CHECK (report_type IN ('analysis', 'imaging', 'clinical', 'drug', 'comprehensive', 'custom')),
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
    priority VARCHAR(20) CHECK (priority IN ('low', 'normal', 'high', 'urgent')),
    status VARCHAR(20) DEFAULT 'generated' CHECK (status IN ('generated', 'reviewed', 'archived', 'deleted')),
    tags TEXT[],
    
    -- Access Control
    is_confidential BOOLEAN DEFAULT TRUE,
    shared_with TEXT[],
    access_count INTEGER DEFAULT 0,
    last_accessed_at TIMESTAMP,
    
    -- Timestamps
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by VARCHAR(100)
);

-- Indexes for reports
CREATE INDEX IF NOT EXISTS idx_reports_report_id ON reports(report_id);
CREATE INDEX IF NOT EXISTS idx_reports_patient ON reports(patient_id);
CREATE INDEX IF NOT EXISTS idx_reports_analysis_job ON reports(analysis_job_id) WHERE analysis_job_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_reports_type ON reports(report_type);
CREATE INDEX IF NOT EXISTS idx_reports_created ON reports(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_reports_tags ON reports USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_reports_status ON reports(status);

-- ============================================
-- 5. IMAGING STUDIES TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS imaging_studies (
    id SERIAL PRIMARY KEY,
    study_id VARCHAR(100) UNIQUE NOT NULL,
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    
    -- DICOM Metadata
    study_instance_uid VARCHAR(255),
    series_instance_uid VARCHAR(255),
    accession_number VARCHAR(100),
    
    -- Study Details
    modality VARCHAR(20) CHECK (modality IN ('CT', 'MRI', 'X-RAY', 'ULTRASOUND', 'PET', 'MAMMOGRAPHY', 'OTHER')),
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
    analysis_status VARCHAR(30) DEFAULT 'pending' CHECK (analysis_status IN ('pending', 'processing', 'completed', 'failed')),
    analysis_results JSONB,
    ai_findings JSONB,
    radiologist_notes TEXT,
    
    -- Quality Metrics
    image_quality VARCHAR(20),
    contrast_used BOOLEAN,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    uploaded_by VARCHAR(100)
);

-- Indexes for imaging_studies
CREATE INDEX IF NOT EXISTS idx_imaging_studies_patient ON imaging_studies(patient_id);
CREATE INDEX IF NOT EXISTS idx_imaging_studies_study_id ON imaging_studies(study_id);
CREATE INDEX IF NOT EXISTS idx_imaging_studies_modality ON imaging_studies(modality);
CREATE INDEX IF NOT EXISTS idx_imaging_studies_date ON imaging_studies(study_date DESC);
CREATE INDEX IF NOT EXISTS idx_imaging_studies_status ON imaging_studies(analysis_status);

-- ============================================
-- 6. NOTIFICATIONS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    notification_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Target
    user_id VARCHAR(100) NOT NULL,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    
    -- Notification Details
    type VARCHAR(50) NOT NULL CHECK (type IN ('analysis_complete', 'report_ready', 'alert', 'info', 'warning', 'error')),
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    priority VARCHAR(20) DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high', 'urgent')),
    
    -- Related Entities
    related_entity_type VARCHAR(50),
    related_entity_id VARCHAR(100),
    
    -- Actions
    action_url TEXT,
    action_label VARCHAR(100),
    
    -- Status
    is_read BOOLEAN DEFAULT FALSE,
    is_archived BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMP,
    
    -- Delivery
    delivery_channels TEXT[],
    sent_at TIMESTAMP,
    
    -- Metadata
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    expires_at TIMESTAMP
);

-- Indexes for notifications
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_patient ON notifications(patient_id) WHERE patient_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_notifications_read ON notifications(is_read, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notifications_type ON notifications(type);
CREATE INDEX IF NOT EXISTS idx_notifications_expires ON notifications(expires_at) WHERE expires_at IS NOT NULL;

-- ============================================
-- 7. AUDIT LOGS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    
    -- Event Details
    event_type VARCHAR(50) NOT NULL CHECK (event_type IN ('patient', 'analysis', 'report', 'user', 'system', 'security')),
    event_action VARCHAR(50) NOT NULL,
    event_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    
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
    metadata JSONB
);

-- Indexes for audit_logs (optimized for compliance queries)
CREATE INDEX IF NOT EXISTS idx_audit_logs_user ON audit_logs(user_id) WHERE user_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(event_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_audit_logs_event ON audit_logs(event_type, event_action);

-- Partition audit_logs by month for better performance
-- (Optional: Implement partitioning in production)

-- ============================================
-- 8. SYSTEM METRICS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS system_metrics (
    id SERIAL PRIMARY KEY,
    
    -- Timestamp
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    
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

-- Indexes for system_metrics
CREATE INDEX IF NOT EXISTS idx_system_metrics_recorded ON system_metrics(recorded_at DESC);
CREATE INDEX IF NOT EXISTS idx_system_metrics_endpoint ON system_metrics(endpoint) WHERE endpoint IS NOT NULL;

-- ============================================
-- VIEWS FOR COMMON QUERIES
-- ============================================

-- View: Recent patient activity
CREATE OR REPLACE VIEW patient_recent_activity AS
SELECT 
    p.id AS patient_id,
    p.mrn,
    p.first_name,
    p.last_name,
    COUNT(DISTINCT aj.id) AS total_analyses,
    COUNT(DISTINCT r.id) AS total_reports,
    MAX(aj.created_at) AS last_analysis_date,
    MAX(r.created_at) AS last_report_date
FROM patients p
LEFT JOIN analysis_jobs aj ON p.id = aj.patient_id
LEFT JOIN reports r ON p.id = r.patient_id
WHERE p.status = 'active'
GROUP BY p.id, p.mrn, p.first_name, p.last_name;

-- View: Analysis job summary
CREATE OR REPLACE VIEW analysis_job_summary AS
SELECT 
    DATE(created_at) AS date,
    analysis_type,
    status,
    COUNT(*) AS job_count,
    AVG(duration_seconds) AS avg_duration,
    AVG(confidence_score) AS avg_confidence
FROM analysis_jobs
WHERE created_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY DATE(created_at), analysis_type, status;

-- ============================================
-- FUNCTIONS FOR BUSINESS LOGIC
-- ============================================

-- Function: Update patient updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to patients
CREATE TRIGGER update_patients_updated_at
    BEFORE UPDATE ON patients
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Apply trigger to medical_records
CREATE TRIGGER update_medical_records_updated_at
    BEFORE UPDATE ON medical_records
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Apply trigger to imaging_studies
CREATE TRIGGER update_imaging_studies_updated_at
    BEFORE UPDATE ON imaging_studies
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- SEED DATA (Optional)
-- ============================================

-- Insert sample patient
INSERT INTO patients (
    mrn, first_name, last_name, date_of_birth, gender, 
    blood_type, email, phone, status
) VALUES (
    'MRN-2025-0001', 'John', 'Doe', '1980-01-15', 'Male',
    'O+', 'john.doe@example.com', '+1-555-0100', 'active'
) ON CONFLICT (mrn) DO NOTHING;

-- Success message
DO $$
BEGIN
    RAISE NOTICE 'Meadi-AI database initialized successfully!';
    RAISE NOTICE 'Tables created: 8';
    RAISE NOTICE 'Views created: 2';
    RAISE NOTICE 'Indexes created: 40+';
END $$;
