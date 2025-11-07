/**
 * Reports API Client
 * Handles PDF generation and retrieval from backend
 */
import axios from './axios';

const REPORTS_BASE = '/api/v1/reports';

/**
 * Generate PDF report from analysis results
 */
export const generatePDFReport = async (data) => {
  try {
    const response = await axios.post(`${REPORTS_BASE}/generate-pdf`, data);
    return response.data;
  } catch (error) {
    console.error('Failed to generate PDF report:', error);
    throw error;
  }
};

/**
 * List all saved reports
 */
export const listReports = async (filters = {}) => {
  try {
    const params = new URLSearchParams();
    if (filters.limit) params.append('limit', filters.limit);
    if (filters.patient_id) params.append('patient_id', filters.patient_id);
    if (filters.analysis_type) params.append('analysis_type', filters.analysis_type);
    
    const response = await axios.get(`${REPORTS_BASE}/list?${params.toString()}`);
    return response.data;
  } catch (error) {
    console.error('Failed to list reports:', error);
    throw error;
  }
};

/**
 * Download a specific report
 */
export const downloadReport = async (reportId) => {
  try {
    const response = await axios.get(`${REPORTS_BASE}/download/${reportId}`, {
      responseType: 'blob'
    });
    return response.data;
  } catch (error) {
    console.error('Failed to download report:', error);
    throw error;
  }
};

/**
 * Delete a report
 */
export const deleteReport = async (reportId) => {
  try {
    const response = await axios.delete(`${REPORTS_BASE}/delete/${reportId}`);
    return response.data;
  } catch (error) {
    console.error('Failed to delete report:', error);
    throw error;
  }
};

/**
 * Get report statistics
 */
export const getReportStats = async () => {
  try {
    const response = await axios.get(`${REPORTS_BASE}/stats`);
    return response.data;
  } catch (error) {
    console.error('Failed to get report stats:', error);
    throw error;
  }
};

/**
 * Helper function to trigger browser download
 */
export const triggerDownload = (blob, filename) => {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
};

export default {
  generatePDFReport,
  listReports,
  downloadReport,
  deleteReport,
  getReportStats,
  triggerDownload
};
