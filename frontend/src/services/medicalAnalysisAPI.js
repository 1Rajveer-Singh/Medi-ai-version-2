/**
 * Medical AI Analysis API Service
 * Connects AnalyzePage to backend Jupyter notebook endpoints
 */

import axios from 'axios';
import toast from 'react-hot-toast';

// API Configuration
const API_BASE_URL = 'http://localhost:8000';
const API_VERSION = 'v1';

class MedicalAnalysisAPI {
  constructor() {
    this.client = axios.create({
      baseURL: `${API_BASE_URL}/api/${API_VERSION}`,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      }
    });

    // Request interceptor for auth
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response) {
          console.error('API Error:', {
            status: error.response.status,
            data: error.response.data,
            url: error.config?.url
          });
        } else if (error.request) {
          console.error('Network Error:', error.message);
        } else {
          console.error('API Error:', error.message);
        }
        return Promise.reject(error);
      }
    );
  }

  // ==================== Workflow Management ====================

  /**
   * Create new AI analysis workflow
   */
  async createWorkflow(workflowData) {
    try {
      const response = await this.client.post('/workflows', workflowData);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to create workflow: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Get workflow status and results
   */
  async getWorkflowStatus(workflowId) {
    try {
      const response = await this.client.get(`/workflows/${workflowId}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to get workflow status: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Cancel running workflow
   */
  async cancelWorkflow(workflowId) {
    try {
      const response = await this.client.delete(`/workflows/${workflowId}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to cancel workflow: ${error.response?.data?.detail || error.message}`);
    }
  }

  // ==================== File Upload & Management ====================

  /**
   * Upload medical files (images, documents)
   */
  async uploadMedicalFiles(files, patientId, metadata = {}) {
    try {
      const formData = new FormData();
      
      // Add files to form data
      files.forEach((file, index) => {
        formData.append('files', file);
      });
      
      // Add metadata
      formData.append('patient_id', patientId);
      formData.append('metadata', JSON.stringify(metadata));

      const response = await this.client.post('/medical-images/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          console.log(`Upload Progress: ${percentCompleted}%`);
        }
      });

      return response.data;
    } catch (error) {
      throw new Error(`Failed to upload files: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Get uploaded files for patient
   */
  async getPatientFiles(patientId) {
    try {
      const response = await this.client.get(`/medical-images/patient/${patientId}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to get patient files: ${error.response?.data?.detail || error.message}`);
    }
  }

  // ==================== Diagnosis Management ====================

  /**
   * Create new diagnosis request
   */
  async createDiagnosis(diagnosisData) {
    try {
      const response = await this.client.post('/diagnosis', diagnosisData);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to create diagnosis: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Get diagnosis results
   */
  async getDiagnosis(diagnosisId) {
    try {
      const response = await this.client.get(`/diagnosis/${diagnosisId}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to get diagnosis: ${error.response?.data?.detail || error.message}`);
    }
  }

  // ==================== Patient Management ====================

  /**
   * Create or update patient information
   */
  async savePatientInfo(patientData) {
    try {
      const response = await this.client.post('/patients', patientData);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to save patient info: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Get patient information
   */
  async getPatientInfo(patientId) {
    try {
      const response = await this.client.get(`/patients/${patientId}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to get patient info: ${error.response?.data?.detail || error.message}`);
    }
  }

  // ==================== System Metrics ====================

  /**
   * Get system health and performance metrics
   */
  async getSystemMetrics() {
    try {
      const response = await this.client.get('/system-metrics');
      return response.data;
    } catch (error) {
      throw new Error(`Failed to get system metrics: ${error.response?.data?.detail || error.message}`);
    }
  }

  // ==================== Specialized Analysis Functions ====================

  /**
   * Start comprehensive medical analysis workflow
   */
  async startComprehensiveAnalysis(analysisRequest) {
    const workflowData = {
      workflow_type: 'comprehensive_medical_analysis',
      patient_id: analysisRequest.patientId,
      priority: analysisRequest.priority || 'routine',
      clinical_context: {
        patient_demographics: analysisRequest.patientInfo,
        presenting_symptoms: analysisRequest.symptoms || [],
        vital_signs: analysisRequest.vitalSigns || {}
      },
      imaging_data: analysisRequest.imageFiles?.map(file => ({
        filename: file.name,
        size: file.size,
        type: file.type,
        modality: analysisRequest.modality || 'unknown'
      })) || [],
      medical_history: analysisRequest.medicalHistory || {},
      medications: analysisRequest.medications || [],
      preferences: {
        analysis_depth: 'comprehensive',
        explainable_ai_enabled: true,
        research_protocols_enabled: true,
        second_opinion_required: false,
        specialty_focus: analysisRequest.specialtyFocus
      }
    };

    return await this.createWorkflow(workflowData);
  }

  /**
   * Start medical imaging analysis
   */
  async startImagingAnalysis(analysisRequest) {
    const workflowData = {
      workflow_type: 'medical_imaging_analysis',
      patient_id: analysisRequest.patientId,
      priority: analysisRequest.priority || 'routine',
      imaging_data: analysisRequest.imageFiles?.map(file => ({
        filename: file.name,
        size: file.size,
        type: file.type,
        modality: analysisRequest.modality || 'CT'
      })) || [],
      preferences: {
        analysis_focus: 'imaging',
        modality_specific: true,
        explainable_ai_enabled: true
      }
    };

    return await this.createWorkflow(workflowData);
  }

  /**
   * Start clinical decision support analysis
   */
  async startClinicalAnalysis(analysisRequest) {
    const workflowData = {
      workflow_type: 'clinical_decision_support',
      patient_id: analysisRequest.patientId,
      priority: analysisRequest.priority || 'routine',
      clinical_context: {
        patient_demographics: analysisRequest.patientInfo,
        presenting_symptoms: analysisRequest.symptoms || [],
        vital_signs: analysisRequest.vitalSigns || {}
      },
      medical_history: analysisRequest.medicalHistory || {},
      medications: analysisRequest.medications || [],
      preferences: {
        analysis_focus: 'clinical_decision',
        evidence_based: true,
        guideline_adherence: true
      }
    };

    return await this.createWorkflow(workflowData);
  }

  /**
   * Start drug safety analysis
   */
  async startDrugSafetyAnalysis(analysisRequest) {
    const workflowData = {
      workflow_type: 'drug_interaction_analysis',
      patient_id: analysisRequest.patientId,
      priority: analysisRequest.priority || 'urgent',
      medications: analysisRequest.medications || [],
      clinical_context: {
        patient_demographics: analysisRequest.patientInfo,
        allergies: analysisRequest.allergies || [],
        medical_conditions: analysisRequest.medicalConditions || []
      },
      preferences: {
        analysis_focus: 'drug_safety',
        interaction_severity: 'all',
        alternative_suggestions: true
      }
    };

    return await this.createWorkflow(workflowData);
  }

  // ==================== Patient Management ====================

  /**
   * Generate unique MRN (Medical Record Number)
   */
  async generateUniqueMRN() {
    try {
      const response = await this.client.post('/patients/generate-mrn');
      return response.data;
    } catch (error) {
      throw new Error(`Failed to generate MRN: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Get patients with pagination and filters
   */
  async getPatients({ page = 1, limit = 10, filter = 'all', search = '' } = {}) {
    try {
      const params = new URLSearchParams({
        page: page.toString(),
        limit: limit.toString(),
        ...(filter !== 'all' && { filter }),
        ...(search && { search })
      });
      
      const response = await this.client.get(`/patients?${params}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to fetch patients: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Get single patient by ID
   */
  async getPatient(patientId) {
    try {
      const response = await this.client.get(`/patients/${patientId}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to fetch patient: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Create new patient with optional photo upload
   */
  async createPatient(patientData, photoFile = null) {
    try {
      // Always use FormData because backend expects patient_data as a form field
      const formData = new FormData();
      formData.append('patient_data', JSON.stringify(patientData));
      
      if (photoFile) {
        formData.append('photo', photoFile);
      }
      
      // Explicitly set Content-Type to multipart/form-data to override the default application/json
      // Axios/Browser will automatically append the boundary
      const response = await this.client.post('/patients', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 60000, // 60 second timeout for uploads
      });
      return response.data;
    } catch (error) {
      console.error('Create patient error details:', {
        message: error.message,
        code: error.code,
        status: error.response?.status,
        statusText: error.response?.statusText,
        data: error.response?.data,
        config: {
          url: error.config?.url,
          method: error.config?.method,
        }
      });
      
      // Check for network errors
      if (error.code === 'ERR_NETWORK' || error.message === 'Network Error') {
        throw new Error('Network Error: Please ensure the backend server is running on http://localhost:8000');
      }
      
      let errorDetail = error.response?.data?.detail || error.message;
      if (typeof errorDetail === 'object') {
        try {
            errorDetail = JSON.stringify(errorDetail);
        } catch (e) {
            errorDetail = "Unknown error object";
        }
      }
      throw new Error(`Failed to create patient: ${errorDetail}`);
    }
  }

  /**
   * Update existing patient with optional photo upload
   */
  async updatePatient(patientId, patientData, photoFile = null) {
    try {
      // Always use FormData because backend expects patient_data as a form field
      const formData = new FormData();
      formData.append('patient_data', JSON.stringify(patientData));
      
      if (photoFile) {
        formData.append('photo', photoFile);
      }
      
      // Explicitly set Content-Type to multipart/form-data to override the default application/json
      // Axios/Browser will automatically append the boundary
      const response = await this.client.put(`/patients/${patientId}`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        }
      });
      return response.data;
    } catch (error) {
      console.error('Update patient error details:', {
        status: error.response?.status,
        statusText: error.response?.statusText,
        data: error.response?.data,
        message: error.message
      });
      
      let errorDetail = error.response?.data?.detail || error.message;
      if (typeof errorDetail === 'object') {
        try {
            errorDetail = JSON.stringify(errorDetail);
        } catch (e) {
            errorDetail = "Unknown error object";
        }
      }
      throw new Error(`Failed to update patient: ${errorDetail}`);
    }
  }

  /**
   * Upload patient photo separately
   */
  async uploadPatientPhoto(patientId, photoFile) {
    try {
      const formData = new FormData();
      formData.append('photo', photoFile);
      
      const response = await this.client.post(`/patients/${patientId}/photo`, formData);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to upload photo: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Get patient photo URL
   */
  getPatientPhotoURL(patientId) {
    return `${API_BASE_URL}/api/${API_VERSION}/patients/${patientId}/photo`;
  }

  /**
   * Delete patient photo
   */
  async deletePatientPhoto(patientId) {
    try {
      const response = await this.client.delete(`/patients/${patientId}/photo`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to delete photo: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Delete patient
   */
  async deletePatient(patientId) {
    try {
      const response = await this.client.delete(`/patients/${patientId}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to delete patient: ${error.response?.data?.detail || error.message}`);
    }
  }

  /**
   * Search patients
   */
  async searchPatients(query, filters = {}) {
    try {
      const params = new URLSearchParams({
        q: query,
        ...filters
      });
      
      const response = await this.client.get(`/patients/search?${params}`);
      return response.data;
    } catch (error) {
      throw new Error(`Failed to search patients: ${error.response?.data?.detail || error.message}`);
    }
  }
}

// Create singleton instance
const medicalAnalysisAPI = new MedicalAnalysisAPI();

export default medicalAnalysisAPI;