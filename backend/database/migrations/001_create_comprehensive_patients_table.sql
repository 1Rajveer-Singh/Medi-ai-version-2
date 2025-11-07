-- =====================================================
-- COMPREHENSIVE PATIENT TABLE MIGRATION
-- For Meadi-AI Patient Management System
-- =====================================================
-- This migration creates a complete patient table with ALL fields
-- used in the SimplePatientsPage.jsx frontend form
-- Image storage: C:\Users\rkste\Desktop\Meadi-ai\img
-- =====================================================

-- Drop existing table if exists (BE CAREFUL IN PRODUCTION!)
DROP TABLE IF EXISTS patients CASCADE;

-- Drop existing enums if they exist
DROP TYPE IF EXISTS patient_status CASCADE;
DROP TYPE IF EXISTS gender_type CASCADE;
DROP TYPE IF EXISTS consent_method_type CASCADE;
DROP TYPE IF EXISTS blood_type_enum CASCADE;

-- Create custom ENUM types
CREATE TYPE patient_status AS ENUM ('active', 'inactive', 'archived', 'deceased');
CREATE TYPE gender_type AS ENUM ('male', 'female', 'other', 'prefer_not_to_say');
CREATE TYPE consent_method_type AS ENUM ('digital_signature', 'written', 'verbal');
CREATE TYPE blood_type_enum AS ENUM ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-', 'Unknown');

-- =====================================================
-- MAIN PATIENTS TABLE
-- =====================================================
CREATE TABLE patients (
    -- ========== PRIMARY KEY ==========
    id SERIAL PRIMARY KEY,
    
    -- ========== MEDICAL RECORD NUMBER (MRN) ==========
    -- Unique identifier for patient (e.g., MRN-2025-123456789)
    mrn VARCHAR(50) UNIQUE NOT NULL,
    
    -- ========== BASIC INFORMATION ==========
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100),
    date_of_birth DATE,
    gender gender_type NOT NULL,
    blood_type blood_type_enum DEFAULT 'Unknown',
    
    -- Profile photo stored in img folder
    profile_photo_url VARCHAR(500),  -- Relative path: img/patients/MRN-2025-123456789.jpg
    profile_photo_filename VARCHAR(255),  -- Original filename
    
    -- ========== IDENTITY DOCUMENTS ==========
    aadhaar_number VARCHAR(12),  -- 12-digit Aadhaar number
    pan_number VARCHAR(10),  -- PAN card number (ABCDE1234F format)
    
    -- Generic identity fields (for other document types)
    identity_type VARCHAR(50),
    identity_number VARCHAR(100),
    identity_expiry TIMESTAMP,
    
    -- ========== CONTACT INFORMATION ==========
    phone VARCHAR(20) NOT NULL,  -- Required field
    email VARCHAR(255),
    address_line1 TEXT,
    address_line2 TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    zip_code VARCHAR(20),
    country VARCHAR(100) DEFAULT 'India',
    
    -- Full address text (for backward compatibility)
    address TEXT,
    
    -- ========== EMERGENCY CONTACT ==========
    emergency_contact_name VARCHAR(200),
    emergency_contact_relationship VARCHAR(100),
    emergency_contact_phone VARCHAR(20),
    emergency_contact_email VARCHAR(255),
    
    -- ========== INSURANCE INFORMATION ==========
    insurance_provider VARCHAR(200),
    insurance_policy_number VARCHAR(100),
    insurance_group_number VARCHAR(100),
    insurance_expiry TIMESTAMP,
    
    -- ========== PREVIOUS HOSPITAL INFORMATION ==========
    previously_treated BOOLEAN DEFAULT FALSE,
    previous_hospital_name VARCHAR(200),
    previous_hospital_city VARCHAR(100),
    previous_hospital_state VARCHAR(100),
    previous_hospital_mrn VARCHAR(100),
    previous_diagnosis TEXT,
    previous_treatment_received TEXT,
    previous_last_visit_date DATE,
    previous_medical_records_available BOOLEAN DEFAULT FALSE,
    
    -- ========== CONSENT INFORMATION ==========
    ai_assist_consent BOOLEAN DEFAULT FALSE NOT NULL,  -- Required consent
    data_sharing_consent BOOLEAN DEFAULT FALSE,
    research_participation_consent BOOLEAN DEFAULT FALSE,
    
    consent_method consent_method_type DEFAULT 'digital_signature',
    consent_signature VARCHAR(200),  -- Digital signature (typed name)
    consent_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Legacy consent fields
    treatment_consent BOOLEAN DEFAULT FALSE,
    research_consent BOOLEAN DEFAULT FALSE,
    
    -- ========== MEDICAL INFORMATION ==========
    allergies TEXT[],  -- Array of allergies
    current_medications JSONB,  -- JSON array of current medications
    chronic_conditions JSONB,  -- JSON array of chronic conditions
    medical_history TEXT[],  -- Array of medical history items
    
    -- Vital statistics
    height_cm INTEGER,
    weight_kg NUMERIC(5, 2),
    bmi NUMERIC(5, 2),
    
    -- Lifestyle
    smoking_status VARCHAR(50),  -- 'never', 'former', 'current'
    alcohol_use VARCHAR(50),  -- 'none', 'occasional', 'moderate', 'heavy'
    
    -- ========== CLINICAL NOTES & TAGS ==========
    notes TEXT,
    tags TEXT[],  -- Array of tags for categorization
    priority_level VARCHAR(20) DEFAULT 'normal',  -- 'low', 'normal', 'high', 'critical'
    
    -- ========== STATUS & METADATA ==========
    status patient_status DEFAULT 'active' NOT NULL,
    
    -- Audit trail
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    
    -- Last activity tracking
    last_visit_date TIMESTAMP,
    last_appointment_date TIMESTAMP,
    next_appointment_date TIMESTAMP,
    
    -- ========== ADDITIONAL METADATA ==========
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_vip BOOLEAN DEFAULT FALSE,
    preferred_language VARCHAR(50) DEFAULT 'English',
    communication_preferences JSONB,  -- Email, SMS, Phone preferences
    
    -- Data quality & completeness
    profile_completeness_score INTEGER DEFAULT 0,  -- 0-100 score
    data_verification_status VARCHAR(50) DEFAULT 'pending',  -- 'pending', 'verified', 'incomplete'
    
    -- Soft delete support
    deleted_at TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    -- Full-text search vector (for fast searching)
    search_vector TSVECTOR
);

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================

-- Primary search indexes
CREATE INDEX idx_patients_mrn ON patients(mrn);
CREATE INDEX idx_patients_first_name ON patients(first_name);
CREATE INDEX idx_patients_last_name ON patients(last_name);
CREATE INDEX idx_patients_email ON patients(email);
CREATE INDEX idx_patients_phone ON patients(phone);
CREATE INDEX idx_patients_status ON patients(status);

-- Composite index for name search
CREATE INDEX idx_patients_full_name ON patients(first_name, last_name);

-- Date indexes
CREATE INDEX idx_patients_dob ON patients(date_of_birth);
CREATE INDEX idx_patients_created_at ON patients(created_at);
CREATE INDEX idx_patients_last_visit ON patients(last_visit_date);

-- Identity document indexes
CREATE INDEX idx_patients_aadhaar ON patients(aadhaar_number) WHERE aadhaar_number IS NOT NULL;
CREATE INDEX idx_patients_pan ON patients(pan_number) WHERE pan_number IS NOT NULL;

-- Location indexes
CREATE INDEX idx_patients_city ON patients(city);
CREATE INDEX idx_patients_state ON patients(state);

-- Consent & status indexes
CREATE INDEX idx_patients_ai_consent ON patients(ai_assist_consent);
CREATE INDEX idx_patients_data_sharing ON patients(data_sharing_consent);

-- Soft delete index
CREATE INDEX idx_patients_not_deleted ON patients(is_deleted) WHERE is_deleted = FALSE;

-- Full-text search index
CREATE INDEX idx_patients_search_vector ON patients USING GIN(search_vector);

-- =====================================================
-- TRIGGERS FOR AUTO-UPDATE
-- =====================================================

-- Trigger function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_patients_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
CREATE TRIGGER trigger_update_patients_updated_at
    BEFORE UPDATE ON patients
    FOR EACH ROW
    EXECUTE FUNCTION update_patients_updated_at();

-- Trigger function to update full-text search vector
CREATE OR REPLACE FUNCTION update_patients_search_vector()
RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector := 
        setweight(to_tsvector('english', COALESCE(NEW.mrn, '')), 'A') ||
        setweight(to_tsvector('english', COALESCE(NEW.first_name, '')), 'A') ||
        setweight(to_tsvector('english', COALESCE(NEW.last_name, '')), 'A') ||
        setweight(to_tsvector('english', COALESCE(NEW.email, '')), 'B') ||
        setweight(to_tsvector('english', COALESCE(NEW.phone, '')), 'B') ||
        setweight(to_tsvector('english', COALESCE(NEW.city, '')), 'C') ||
        setweight(to_tsvector('english', COALESCE(NEW.state, '')), 'C') ||
        setweight(to_tsvector('english', COALESCE(NEW.notes, '')), 'D');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger for search vector
CREATE TRIGGER trigger_update_patients_search_vector
    BEFORE INSERT OR UPDATE ON patients
    FOR EACH ROW
    EXECUTE FUNCTION update_patients_search_vector();

-- Trigger function to calculate profile completeness
CREATE OR REPLACE FUNCTION calculate_profile_completeness()
RETURNS TRIGGER AS $$
DECLARE
    completeness INTEGER := 0;
    total_fields INTEGER := 25;  -- Total important fields
BEGIN
    -- Basic information (5 fields)
    IF NEW.first_name IS NOT NULL AND NEW.first_name != '' THEN completeness := completeness + 4; END IF;
    IF NEW.last_name IS NOT NULL AND NEW.last_name != '' THEN completeness := completeness + 4; END IF;
    IF NEW.date_of_birth IS NOT NULL THEN completeness := completeness + 4; END IF;
    IF NEW.gender IS NOT NULL THEN completeness := completeness + 4; END IF;
    IF NEW.blood_type IS NOT NULL AND NEW.blood_type != 'Unknown' THEN completeness := completeness + 4; END IF;
    
    -- Contact information (5 fields)
    IF NEW.phone IS NOT NULL AND NEW.phone != '' THEN completeness := completeness + 4; END IF;
    IF NEW.email IS NOT NULL AND NEW.email != '' THEN completeness := completeness + 4; END IF;
    IF NEW.address_line1 IS NOT NULL AND NEW.address_line1 != '' THEN completeness := completeness + 4; END IF;
    IF NEW.city IS NOT NULL AND NEW.city != '' THEN completeness := completeness + 4; END IF;
    IF NEW.state IS NOT NULL AND NEW.state != '' THEN completeness := completeness + 4; END IF;
    
    -- Identity documents (2 fields)
    IF NEW.aadhaar_number IS NOT NULL AND NEW.aadhaar_number != '' THEN completeness := completeness + 4; END IF;
    IF NEW.pan_number IS NOT NULL AND NEW.pan_number != '' THEN completeness := completeness + 4; END IF;
    
    -- Emergency contact (3 fields)
    IF NEW.emergency_contact_name IS NOT NULL AND NEW.emergency_contact_name != '' THEN completeness := completeness + 4; END IF;
    IF NEW.emergency_contact_phone IS NOT NULL AND NEW.emergency_contact_phone != '' THEN completeness := completeness + 4; END IF;
    IF NEW.emergency_contact_relationship IS NOT NULL AND NEW.emergency_contact_relationship != '' THEN completeness := completeness + 4; END IF;
    
    -- Insurance (2 fields)
    IF NEW.insurance_provider IS NOT NULL AND NEW.insurance_provider != '' THEN completeness := completeness + 4; END IF;
    IF NEW.insurance_policy_number IS NOT NULL AND NEW.insurance_policy_number != '' THEN completeness := completeness + 4; END IF;
    
    -- Medical information (3 fields)
    IF NEW.allergies IS NOT NULL AND array_length(NEW.allergies, 1) > 0 THEN completeness := completeness + 4; END IF;
    IF NEW.current_medications IS NOT NULL THEN completeness := completeness + 4; END IF;
    IF NEW.chronic_conditions IS NOT NULL THEN completeness := completeness + 4; END IF;
    
    -- Consent (2 fields)
    IF NEW.ai_assist_consent = TRUE THEN completeness := completeness + 4; END IF;
    IF NEW.data_sharing_consent = TRUE THEN completeness := completeness + 4; END IF;
    
    -- Profile photo (1 field)
    IF NEW.profile_photo_url IS NOT NULL AND NEW.profile_photo_url != '' THEN completeness := completeness + 4; END IF;
    
    -- Previous hospital (2 fields)
    IF NEW.previously_treated = TRUE THEN
        IF NEW.previous_hospital_name IS NOT NULL AND NEW.previous_hospital_name != '' THEN completeness := completeness + 4; END IF;
        IF NEW.previous_diagnosis IS NOT NULL AND NEW.previous_diagnosis != '' THEN completeness := completeness + 4; END IF;
    ELSE
        completeness := completeness + 8;  -- Give credit if not previously treated
    END IF;
    
    -- Cap at 100
    IF completeness > 100 THEN completeness := 100; END IF;
    
    NEW.profile_completeness_score := completeness;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger for profile completeness
CREATE TRIGGER trigger_calculate_profile_completeness
    BEFORE INSERT OR UPDATE ON patients
    FOR EACH ROW
    EXECUTE FUNCTION calculate_profile_completeness();

-- =====================================================
-- COMMENTS FOR DOCUMENTATION
-- =====================================================

COMMENT ON TABLE patients IS 'Comprehensive patient records table for Meadi-AI medical system';
COMMENT ON COLUMN patients.mrn IS 'Medical Record Number - Unique identifier (e.g., MRN-2025-123456789)';
COMMENT ON COLUMN patients.profile_photo_url IS 'Relative path to profile photo in img folder (e.g., img/patients/MRN-2025-123456789.jpg)';
COMMENT ON COLUMN patients.aadhaar_number IS '12-digit Aadhaar number (Indian national ID)';
COMMENT ON COLUMN patients.pan_number IS 'PAN card number (ABCDE1234F format)';
COMMENT ON COLUMN patients.ai_assist_consent IS 'Required consent for AI-assisted medical analysis';
COMMENT ON COLUMN patients.profile_completeness_score IS 'Auto-calculated score (0-100) indicating profile completeness';
COMMENT ON COLUMN patients.search_vector IS 'Full-text search vector for fast patient search';

-- =====================================================
-- GRANT PERMISSIONS (adjust as needed)
-- =====================================================

-- Grant permissions to application user (adjust username as needed)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON patients TO your_app_user;
-- GRANT USAGE, SELECT ON SEQUENCE patients_id_seq TO your_app_user;

-- =====================================================
-- SAMPLE DATA FOR TESTING (OPTIONAL)
-- =====================================================

-- Insert a sample patient
INSERT INTO patients (
    mrn, first_name, last_name, date_of_birth, gender, blood_type,
    phone, email, address_line1, city, state, zip_code, country,
    emergency_contact_name, emergency_contact_phone, emergency_contact_relationship,
    ai_assist_consent, consent_method, consent_signature,
    status, created_by
) VALUES (
    'MRN-2025-000001',
    'John',
    'Doe',
    '1985-06-15',
    'male',
    'O+',
    '+91-9876543210',
    'john.doe@example.com',
    '123 Main Street',
    'Mumbai',
    'Maharashtra',
    '400001',
    'India',
    'Jane Doe',
    '+91-9876543211',
    'Spouse',
    TRUE,
    'digital_signature',
    'John Doe',
    'active',
    'system'
);

-- =====================================================
-- VERIFICATION QUERIES
-- =====================================================

-- Check table structure
-- SELECT column_name, data_type, character_maximum_length, is_nullable, column_default
-- FROM information_schema.columns
-- WHERE table_name = 'patients'
-- ORDER BY ordinal_position;

-- Check indexes
-- SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'patients';

-- Check triggers
-- SELECT trigger_name, event_manipulation, event_object_table, action_statement
-- FROM information_schema.triggers WHERE event_object_table = 'patients';

-- Test full-text search
-- SELECT mrn, first_name, last_name, email
-- FROM patients
-- WHERE search_vector @@ to_tsquery('english', 'john | doe');

-- =====================================================
-- END OF MIGRATION
-- =====================================================
