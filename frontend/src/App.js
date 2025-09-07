/**
 * Main App Component for Clinical Co-Pilot
 * Manages routing and global state
 */

import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import CohortView from './components/CohortView';
import PatientDetailView from './components/PatientDetailView';
import { healthCheck } from './services/api';
import './App.css';

function App() {
  const [apiStatus, setApiStatus] = useState('checking');
  const [selectedPatientId, setSelectedPatientId] = useState(null);

  useEffect(() => {
    checkApiConnection();
  }, []);

  const checkApiConnection = async () => {
    try {
      await healthCheck();
      setApiStatus('connected');
    } catch (error) {
      setApiStatus('disconnected');
      console.error('API connection failed:', error);
    }
  };

  const handlePatientSelect = (patientId) => {
    setSelectedPatientId(patientId);
  };

  const handleBackToCohort = () => {
    setSelectedPatientId(null);
  };

  if (apiStatus === 'checking') {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Connecting to Clinical Co-Pilot...</p>
        </div>
      </div>
    );
  }

  if (apiStatus === 'disconnected') {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md mx-auto p-6">
          <div className="bg-red-100 rounded-full h-16 w-16 flex items-center justify-center mx-auto mb-4">
            <svg className="h-8 w-8 text-red-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.464 0L3.34 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">API Connection Failed</h2>
          <p className="text-gray-600 mb-4">
            Unable to connect to the Clinical Co-Pilot API. Please ensure the backend server is running.
          </p>
          <button
            onClick={checkApiConnection}
            className="bg-primary-600 text-white px-4 py-2 rounded-md hover:bg-primary-700 transition-colors"
          >
            Retry Connection
          </button>
          <div className="mt-4 text-sm text-gray-500">
            <p>Expected API URL: http://localhost:8000</p>
            <p>Make sure to run: <code className="bg-gray-100 px-1 rounded">python main.py</code></p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <header className="bg-white shadow-sm border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-4">
              <div className="flex items-center">
                <h1 className="text-2xl font-bold text-gray-900">Clinical Co-Pilot</h1>
                <span className="ml-3 px-2 py-1 text-xs font-medium bg-green-100 text-green-800 rounded-full">
                  Connected
                </span>
              </div>
              <div className="text-sm text-gray-500">
                Patient Risk Forecasting System
              </div>
            </div>
          </div>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <Routes>
            <Route 
              path="/" 
              element={
                selectedPatientId ? (
                  <PatientDetailView 
                    patientId={selectedPatientId} 
                    onBack={handleBackToCohort}
                  />
                ) : (
                  <CohortView onPatientSelect={handlePatientSelect} />
                )
              } 
            />
            <Route 
              path="/patient/:id" 
              element={
                <PatientDetailView 
                  patientId={selectedPatientId} 
                  onBack={handleBackToCohort}
                />
              } 
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
