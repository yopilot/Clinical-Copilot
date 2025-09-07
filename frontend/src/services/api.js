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

/**
 * Get all patients with summary information
 */
export const getPatients = async () => {
  try {
    const response = await api.get('/api/patients');
    return response.data;
  } catch (error) {
    console.error('Error fetching patients:', error);
    throw error;
  }
};

/**
 * Get detailed information for a specific patient
 */
export const getPatientDetail = async (patientId) => {
  try {
    const response = await api.get(`/api/patient/${patientId}`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching patient ${patientId}:`, error);
    throw error;
  }
};

/**
 * Simulate intervention effects on patient risk
 */
export const simulateIntervention = async (request) => {
  try {
    const response = await api.post('/api/simulate_intervention', request);
    return response.data;
  } catch (error) {
    console.error('Error simulating intervention:', error);
    throw error;
  }
};

/**
 * Get AI-powered intervention suggestions
 */
export const suggestIntervention = async (request) => {
  try {
    const response = await api.post('/api/suggest_intervention', request);
    return response.data;
  } catch (error) {
    console.error('Error getting intervention suggestion:', error);
    throw error;
  }
};

/**
 * Health check endpoint
 */
export const healthCheck = async () => {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    console.error('Error checking health:', error);
    throw error;
  }
};

export default api;
