/**
 * API Service for Clinical Co-Pilot Frontend
 * Handles all communication with the backend API
 */

import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Response Error:', error);
    if (error.response) {
      // Server responded with error status
      console.error('Error Status:', error.response.status);
      console.error('Error Data:', error.response.data);
    } else if (error.request) {
      // Request was made but no response received
      console.error('No response received:', error.request);
    } else {
      // Something else happened
      console.error('Request setup error:', error.message);
    }
    return Promise.reject(error);
  }
);

export interface PatientSummary {
  patient_id: number;
  avg_risk_score: number;
  archetype_id: number;
  current_heart_rate: number;
  current_bp_systolic: number;
  current_blood_glucose: number;
}

export interface PatientDetail {
  patient_id: number;
  historical_data: any[];
  risk_forecast: number[];
  attention_weights: {
    temporal_attention: number[];
    time_steps: number[];
  };
  archetype_id: number;
}

export interface InterventionChange {
  feature: string;
  new_value: number;
}

export interface InterventionRequest {
  patient_id: number;
  changes: InterventionChange[];
}

export interface InterventionResponse {
  patient_id: number;
  new_risk_forecast: number[];
  original_forecast: number[];
}

export interface SuggestionRequest {
  patient_id: number;
  patient_data: any;
  risk_forecast: number[];
}

/**
 * Get all patients with summary information
 */
export const getPatients = async (): Promise<PatientSummary[]> => {
  try {
    const response = await api.get<PatientSummary[]>('/api/patients');
    return response.data;
  } catch (error) {
    console.error('Error fetching patients:', error);
    throw error;
  }
};

/**
 * Get detailed information for a specific patient
 */
export const getPatientDetail = async (patientId: number): Promise<PatientDetail> => {
  try {
    const response = await api.get<PatientDetail>(`/api/patient/${patientId}`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching patient ${patientId}:`, error);
    throw error;
  }
};

/**
 * Simulate intervention effects on patient risk
 */
export const simulateIntervention = async (
  request: InterventionRequest
): Promise<InterventionResponse> => {
  try {
    const response = await api.post<InterventionResponse>('/api/simulate_intervention', request);
    return response.data;
  } catch (error) {
    console.error('Error simulating intervention:', error);
    throw error;
  }
};

/**
 * Get AI-powered intervention suggestions
 */
export const suggestIntervention = async (
  request: SuggestionRequest
): Promise<{ suggestion: string }> => {
  try {
    const response = await api.post<{ suggestion: string }>('/api/suggest_intervention', request);
    return response.data;
  } catch (error) {
    console.error('Error getting intervention suggestion:', error);
    throw error;
  }
};

/**
 * Health check endpoint
 */
export const healthCheck = async (): Promise<any> => {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    console.error('Error checking health:', error);
    throw error;
  }
};

export default api;
