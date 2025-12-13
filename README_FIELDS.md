# Project Fields & API Documentation

## Overview

This document outlines the data fields used in the Frontend (`patients` and `analysis` pages) and compares them with the Backend Database Schema. It highlights discrepancies and the plan to upgrade the data flow.

## 1. Patients Page (`SimplePatientsPage.jsx`)

### Frontend Fields

The frontend collects the following data structure:

- **Basic Information**: `mrn`, `first_name`, `last_name`, `date_of_birth`, `gender`, `profile_photo_url`, `blood_type`
- **Identity Documents**: `aadhaar_number`, `pan_number`
- **Contact Information**: `phone`, `email`, `address_line1`, `city`, `state`, `zip_code`, `country`
- **Emergency Contact**: `name`, `phone`, `relationship`
- **Insurance Information**: `insurance_provider`, `policy_number`
- **Previous Hospital**: `previously_treated`, `hospital_name`, `previous_diagnosis`, `treatment_received`, `last_visit_date`, `medical_records_available`
- **Consent Information**: `ai_assist_consent`, `data_sharing_consent`, `research_participation_consent`, `consent_method`, `consent_timestamp`, `consent_signature`
- **Medical Information**: `allergies`, `current_medications`, `chronic_conditions`, `medical_history`, `height_cm`, `weight_kg`, `bmi`, `smoking_status`, `alcohol_use`
- **Clinical Data**: `notes`, `tags`, `priority_level`

### Database Schema (`patients` table)

**Current State (from `create_tables.sql`):**

- Columns: `patient_id`, `first_name`, `last_name`, `date_of_birth`, `gender`, `phone`, `profile_photo_url`, `email`, `aadhaar_number`, `pan_number`, `address_line1`, `city`, `state`, `zip_code`, `country`.
- JSONB Columns: `emergency_contact`, `insurance`, `previous_hospital`, `consent`.

**Discrepancy:**

1.  **Missing Columns**: The database is missing specific columns for `medical_information` (allergies, medications, etc.) and `clinical_data` (notes, priority).
2.  **Structure Mismatch**: The Backend Model (`Patient` in `patient_enhanced.py`) uses flattened columns (e.g., `emergency_contact_name`) while the initial SQL used JSONB. The API expects the flattened model.

### Upgrade Plan

We will upgrade the `patients` table to match the `Patient` model in `backend/models/patient_enhanced.py`. This involves adding columns for:

- Emergency Contact details (flattened)
- Insurance details (flattened)
- Previous Hospital details (flattened)
- Consent details (flattened)
- Medical Information (arrays/JSONB)
- Clinical Data
- Metadata (status, timestamps, etc.)

## 2. Analysis Page (`AnalyzePage.jsx`)

### Frontend Fields

The frontend sends:

- `patient_id`
- `analysis_type`
- `medical_images`
- `medications`
- `symptoms`
- `diagnosis_keywords`
- `lab_results`
- `medical_history`

### Database Schema (`analysis` table)

- Columns: `analysis_id`, `patient_id`, `age`, `presenting_symptoms`, `medical_history`, `current_medications`.

### Upgrade Plan

- Ensure `medical_history` and `current_medications` can store the structured data sent by the frontend (likely as JSONB or Text).
- The `analysis` table seems generally compatible but might need JSONB conversion for richer data storage.

## 3. Image Handling

- **Location**: `C:\Users\naman\OneDrive\Desktop\Medi-ai-version-2\img\patients`
- **Status**: The backend utility `image_storage.py` is configured to use this path. The API `patients_enhanced.py` uses this utility.
- **Action**: Verify the path resolution and ensure the API correctly handles file uploads.

## 4. Agent Data

- **Requirement**: Store agent-specific data in `backend/agents/Agent data/<Agent Name>/`.
- **Action**: Create the directory structure and implement logic to save/load this data, connecting it to the patient ID.
