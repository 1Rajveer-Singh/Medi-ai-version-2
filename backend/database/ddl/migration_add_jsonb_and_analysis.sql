-- Migration: Add JSONB columns and create analysis table
-- Date: 2025-11-07

BEGIN;

-- ============================================
-- PART 1: Add JSONB columns to patients table
-- ============================================

-- Add emergency_contact JSONB column (consolidates existing emergency_contact_* columns)
ALTER TABLE public.patients 
ADD COLUMN IF NOT EXISTS emergency_contact JSONB;

-- Add insurance JSONB column (consolidates existing insurance_* columns)
ALTER TABLE public.patients 
ADD COLUMN IF NOT EXISTS insurance JSONB;

-- Add previous_hospital JSONB column (consolidates existing previous_* columns)
ALTER TABLE public.patients 
ADD COLUMN IF NOT EXISTS previous_hospital JSONB;

-- Add consent JSONB column (consolidates existing consent columns)
ALTER TABLE public.patients 
ADD COLUMN IF NOT EXISTS consent JSONB;

-- Migrate existing data into JSONB columns
UPDATE public.patients SET
  emergency_contact = jsonb_build_object(
    'full_name', emergency_contact_name,
    'phone', emergency_contact_phone,
    'relationship', emergency_contact_relationship,
    'email', emergency_contact_email
  )
WHERE emergency_contact IS NULL 
  AND (emergency_contact_name IS NOT NULL OR emergency_contact_phone IS NOT NULL);

UPDATE public.patients SET
  insurance = jsonb_build_object(
    'provider', insurance_provider,
    'policy_number', insurance_policy_number,
    'group_number', insurance_group_number,
    'expiry', insurance_expiry
  )
WHERE insurance IS NULL 
  AND (insurance_provider IS NOT NULL OR insurance_policy_number IS NOT NULL);

UPDATE public.patients SET
  previous_hospital = jsonb_build_object(
    'treated_before', previously_treated,
    'hospital_name', previous_hospital_name,
    'previous_patient_id', previous_hospital_mrn,
    'previous_reports_urls', '[]'::jsonb,
    'city', previous_hospital_city,
    'state', previous_hospital_state,
    'diagnosis', previous_diagnosis,
    'treatment', previous_treatment_received,
    'last_visit', previous_last_visit_date,
    'records_available', previous_medical_records_available
  )
WHERE previous_hospital IS NULL 
  AND previously_treated = true;

UPDATE public.patients SET
  consent = jsonb_build_object(
    'ai_analysis', ai_assist_consent,
    'data_sharing', data_sharing_consent,
    'research_participation', research_participation_consent,
    'method', consent_method,
    'signature_name', consent_signature,
    'timestamp', consent_timestamp,
    'treatment_consent', treatment_consent,
    'research_consent', research_consent
  )
WHERE consent IS NULL;

-- Add GIN indexes for JSONB columns
CREATE INDEX IF NOT EXISTS idx_patients_emergency_contact_gin 
ON public.patients USING GIN (emergency_contact);

CREATE INDEX IF NOT EXISTS idx_patients_insurance_gin 
ON public.patients USING GIN (insurance);

CREATE INDEX IF NOT EXISTS idx_patients_previous_hospital_gin 
ON public.patients USING GIN (previous_hospital);

CREATE INDEX IF NOT EXISTS idx_patients_consent_gin 
ON public.patients USING GIN (consent);

-- Add patient_id column (MRN format) as alias/reference
-- Note: Keeping existing 'id' as internal primary key, 'mrn' as the MRN identifier
-- The spec wants patient_id as VARCHAR with MRN format, but your existing table uses 'mrn'
-- We'll add patient_id as a generated column or use mrn directly

-- Add constraint to ensure mrn follows MRN-YYYY-###### format if not already present
DO $$ 
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint 
    WHERE conname = 'patients_mrn_format'
  ) THEN
    ALTER TABLE public.patients 
    ADD CONSTRAINT patients_mrn_format 
    CHECK (mrn ~ '^MRN-[0-9]{4}-[0-9]{6}$');
  END IF;
END $$;

-- ============================================
-- PART 2: Create analysis table
-- ============================================

CREATE TABLE IF NOT EXISTS public.analysis (
  analysis_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  patient_id VARCHAR(50) NOT NULL, -- References patients.mrn
  age INTEGER NOT NULL,
  presenting_symptoms TEXT NOT NULL,
  medical_history TEXT,
  current_medications TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT fk_analysis_patient 
    FOREIGN KEY (patient_id) 
    REFERENCES public.patients(mrn) 
    ON DELETE RESTRICT
);

-- Add index on patient_id for fast lookups
CREATE INDEX IF NOT EXISTS idx_analysis_patient_id 
ON public.analysis (patient_id);

-- Attach update_timestamp trigger to analysis table
DROP TRIGGER IF EXISTS trg_update_timestamp_analysis ON public.analysis;
CREATE TRIGGER trg_update_timestamp_analysis
BEFORE UPDATE ON public.analysis
FOR EACH ROW
EXECUTE FUNCTION public.update_timestamp();

-- ============================================
-- PART 3: Update users table to match spec
-- ============================================

-- Add full_name column (computed from first_name + last_name)
ALTER TABLE public.users 
ADD COLUMN IF NOT EXISTS full_name TEXT 
GENERATED ALWAYS AS (first_name || ' ' || last_name) STORED;

-- Add is_active column (maps to status)
ALTER TABLE public.users 
ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE;

-- Update is_active based on existing status
UPDATE public.users 
SET is_active = (status::text = 'active')
WHERE is_active IS NULL;

-- Add role constraint if not present (your existing role uses enum 'userrole')
-- The spec wants role to be one of: admin, doctor, nurse, staff, guest
-- We'll keep your existing enum but document the mapping

-- Add comment to document role mapping
COMMENT ON COLUMN public.users.role IS 
'User role: admin, doctor, nurse, staff, guest. Maps to userrole enum.';

COMMIT;

-- ============================================
-- Verification queries
-- ============================================

-- Verify JSONB columns exist
SELECT 
  column_name, 
  data_type 
FROM information_schema.columns 
WHERE table_name = 'patients' 
  AND column_name IN ('emergency_contact', 'insurance', 'previous_hospital', 'consent');

-- Verify analysis table created
SELECT table_name 
FROM information_schema.tables 
WHERE table_name = 'analysis' 
  AND table_schema = 'public';

-- Verify users table updates
SELECT 
  column_name, 
  data_type 
FROM information_schema.columns 
WHERE table_name = 'users' 
  AND column_name IN ('full_name', 'is_active');
