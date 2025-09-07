/**
 * Patient Detail View Component
 * Displays detailed patient information with risk forecasting and intervention simulation
 */

import React, { useState, useEffect } from 'react';
import Plot from 'react-plotly.js';
import { getPatientDetail, simulateIntervention, suggestIntervention } from '../services/api';

const PatientDetailView = ({ patientId, onBack }) => {
  const [patient, setPatient] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [interventionLoading, setInterventionLoading] = useState(false);
  const [suggestionLoading, setSuggestionLoading] = useState(false);
  const [suggestion, setSuggestion] = useState('');
  const [originalForecast, setOriginalForecast] = useState([]);
  const [modifiedForecast, setModifiedForecast] = useState([]);
  const [interventions, setInterventions] = useState({
    heart_rate: 0,
    bp_systolic: 0,
    blood_glucose: 0
  });

  useEffect(() => {
    if (patientId) {
      loadPatientDetail();
    }
  }, [patientId]);

  const loadPatientDetail = async () => {
    try {
      setLoading(true);
      const data = await getPatientDetail(patientId);
      setPatient(data);
      setOriginalForecast(data.risk_forecast);
      setModifiedForecast(data.risk_forecast);
      
      // Set default intervention values to current patient values
      if (data.historical_data && data.historical_data.length > 0) {
        const latest = data.historical_data[data.historical_data.length - 1];
        setInterventions({
          heart_rate: latest.heart_rate || 75,
          bp_systolic: latest.bp_systolic || 120,
          blood_glucose: latest.blood_glucose || 100
        });
      }
      
      setError(null);
    } catch (err) {
      setError('Failed to load patient details');
      console.error('Error loading patient detail:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleInterventionChange = async (feature, value) => {
    const newInterventions = { ...interventions, [feature]: parseFloat(value) };
    setInterventions(newInterventions);
    
    // Simulate intervention effect
    try {
      setInterventionLoading(true);
      const changes = Object.entries(newInterventions).map(([key, val]) => ({
        feature: key,
        new_value: val
      }));
      
      const response = await simulateIntervention({
        patient_id: patientId,
        changes: changes
      });
      
      setModifiedForecast(response.new_risk_forecast);
    } catch (err) {
      console.error('Error simulating intervention:', err);
    } finally {
      setInterventionLoading(false);
    }
  };

  const handleGetSuggestion = async () => {
    try {
      setSuggestionLoading(true);
      const response = await suggestIntervention({
        patient_id: patientId,
        patient_data: patient.historical_data[patient.historical_data.length - 1],
        risk_forecast: patient.risk_forecast
      });
      setSuggestion(response.suggestion);
    } catch (err) {
      console.error('Error getting suggestion:', err);
      setSuggestion('Error getting AI suggestion. Please try again.');
    } finally {
      setSuggestionLoading(false);
    }
  };

  const getRiskLevel = (riskScore) => {
    if (riskScore < 0.3) return { level: 'Low', color: 'text-green-600' };
    if (riskScore < 0.6) return { level: 'Medium', color: 'text-yellow-600' };
    return { level: 'High', color: 'text-red-600' };
  };

  const getArchetypeName = (archetypeId) => {
    const names = ['Stable', 'Cardiac Risk', 'Diabetic', 'Hypertensive', 'Critical'];
    return names[archetypeId] || 'Unknown';
  };

  const prepareChartData = () => {
    if (!patient) return [];

    const days = Array.from({ length: 90 }, (_, i) => i + 1);
    
    const data = [
      {
        x: days,
        y: originalForecast,
        type: 'scatter',
        mode: 'lines',
        name: 'Original Risk Forecast',
        line: { color: '#3b82f6', width: 2 },
        hovertemplate: 'Day %{x}<br>Risk: %{y:.1%}<extra>Original</extra>'
      }
    ];

    // Add modified forecast if different from original
    if (modifiedForecast && modifiedForecast !== originalForecast) {
      data.push({
        x: days,
        y: modifiedForecast,
        type: 'scatter',
        mode: 'lines',
        name: 'Modified Risk Forecast',
        line: { color: '#22c55e', width: 2, dash: 'dash' },
        hovertemplate: 'Day %{x}<br>Risk: %{y:.1%}<extra>Modified</extra>'
      });
    }

    return data;
  };

  const prepareHistoricalData = () => {
    if (!patient || !patient.historical_data) return [];

    const recentData = patient.historical_data.slice(-60); // Last 60 days
    const days = recentData.map(d => d.time_idx);

    return [
      {
        x: days,
        y: recentData.map(d => d.heart_rate),
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Heart Rate',
        yaxis: 'y',
        line: { color: '#ef4444' },
        marker: { size: 4 }
      },
      {
        x: days,
        y: recentData.map(d => d.bp_systolic),
        type: 'scatter',
        mode: 'lines+markers',
        name: 'BP Systolic',
        yaxis: 'y2',
        line: { color: '#8b5cf6' },
        marker: { size: 4 }
      },
      {
        x: days,
        y: recentData.map(d => d.blood_glucose),
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Blood Glucose',
        yaxis: 'y3',
        line: { color: '#f59e0b' },
        marker: { size: 4 }
      }
    ];
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        <span className="ml-3 text-gray-600">Loading patient details...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <div className="flex">
          <div className="flex-shrink-0">
            <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="ml-3">
            <h3 className="text-sm font-medium text-red-800">Error</h3>
            <div className="mt-2 text-sm text-red-700">
              <p>{error}</p>
            </div>
            <div className="mt-4 space-x-2">
              <button
                onClick={loadPatientDetail}
                className="bg-red-100 px-3 py-2 rounded-md text-sm font-medium text-red-800 hover:bg-red-200"
              >
                Retry
              </button>
              <button
                onClick={onBack}
                className="bg-gray-100 px-3 py-2 rounded-md text-sm font-medium text-gray-800 hover:bg-gray-200"
              >
                Back to Cohort
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!patient) return null;

  const latestData = patient.historical_data[patient.historical_data.length - 1];
  const currentRisk = originalForecast[0] || 0;
  const riskInfo = getRiskLevel(currentRisk);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex justify-between items-start">
          <div>
            <div className="flex items-center space-x-4">
              <button
                onClick={onBack}
                className="flex items-center text-primary-600 hover:text-primary-700"
              >
                <svg className="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                </svg>
                Back to Cohort
              </button>
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mt-2">Patient {patientId}</h2>
            <div className="mt-2 flex items-center space-x-4">
              <span className={`text-lg font-semibold ${riskInfo.color}`}>
                {riskInfo.level} Risk ({(currentRisk * 100).toFixed(1)}%)
              </span>
              <span className="px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                {getArchetypeName(patient.archetype_id)}
              </span>
            </div>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-500">Current Vitals</div>
            <div className="mt-1 space-y-1 text-sm">
              <div>HR: {latestData.heart_rate.toFixed(1)} bpm</div>
              <div>BP: {latestData.bp_systolic.toFixed(1)} mmHg</div>
              <div>Glucose: {latestData.blood_glucose.toFixed(1)} mg/dL</div>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Chart */}
        <div className="lg:col-span-2 space-y-6">
          {/* Risk Forecast Chart */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">90-Day Risk Forecast</h3>
            <Plot
              data={prepareChartData()}
              layout={{
                title: '',
                xaxis: {
                  title: 'Days',
                  gridcolor: '#f3f4f6'
                },
                yaxis: {
                  title: 'Risk Probability',
                  tickformat: '.0%',
                  range: [0, 1],
                  gridcolor: '#f3f4f6'
                },
                plot_bgcolor: '#fafafa',
                paper_bgcolor: 'white',
                font: {
                  family: 'Inter, system-ui, sans-serif',
                  size: 12
                },
                legend: {
                  orientation: 'h',
                  y: -0.2,
                  x: 0.5,
                  xanchor: 'center'
                },
                margin: {
                  l: 60,
                  r: 40,
                  t: 40,
                  b: 80
                }
              }}
              config={{
                displayModeBar: true,
                displaylogo: false,
                modeBarButtonsToRemove: ['pan2d', 'lasso2d']
              }}
              style={{ width: '100%', height: '400px' }}
            />
          </div>

          {/* Historical Vitals */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Historical Vitals (Last 60 Days)</h3>
            <Plot
              data={prepareHistoricalData()}
              layout={{
                title: '',
                xaxis: {
                  title: 'Days',
                  gridcolor: '#f3f4f6'
                },
                yaxis: {
                  title: 'Heart Rate (bpm)',
                  titlefont: { color: '#ef4444' },
                  tickfont: { color: '#ef4444' },
                  gridcolor: '#f3f4f6'
                },
                yaxis2: {
                  title: 'BP Systolic (mmHg)',
                  titlefont: { color: '#8b5cf6' },
                  tickfont: { color: '#8b5cf6' },
                  overlaying: 'y',
                  side: 'right'
                },
                yaxis3: {
                  title: 'Blood Glucose (mg/dL)',
                  titlefont: { color: '#f59e0b' },
                  tickfont: { color: '#f59e0b' },
                  overlaying: 'y',
                  side: 'right',
                  position: 0.15
                },
                plot_bgcolor: '#fafafa',
                paper_bgcolor: 'white',
                font: {
                  family: 'Inter, system-ui, sans-serif',
                  size: 12
                },
                legend: {
                  orientation: 'h',
                  y: -0.2,
                  x: 0.5,
                  xanchor: 'center'
                },
                margin: {
                  l: 60,
                  r: 100,
                  t: 40,
                  b: 80
                }
              }}
              config={{
                displayModeBar: true,
                displaylogo: false,
                modeBarButtonsToRemove: ['pan2d', 'lasso2d']
              }}
              style={{ width: '100%', height: '400px' }}
            />
          </div>
        </div>

        {/* Right Sidebar */}
        <div className="space-y-6">
          {/* Intervention Simulator */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Intervention Simulator</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Target Heart Rate: {interventions.heart_rate.toFixed(1)} bpm
                </label>
                <input
                  type="range"
                  min="50"
                  max="120"
                  step="1"
                  value={interventions.heart_rate}
                  onChange={(e) => handleInterventionChange('heart_rate', e.target.value)}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>50</span>
                  <span>120</span>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Target BP Systolic: {interventions.bp_systolic.toFixed(1)} mmHg
                </label>
                <input
                  type="range"
                  min="90"
                  max="180"
                  step="1"
                  value={interventions.bp_systolic}
                  onChange={(e) => handleInterventionChange('bp_systolic', e.target.value)}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>90</span>
                  <span>180</span>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Target Blood Glucose: {interventions.blood_glucose.toFixed(1)} mg/dL
                </label>
                <input
                  type="range"
                  min="70"
                  max="300"
                  step="1"
                  value={interventions.blood_glucose}
                  onChange={(e) => handleInterventionChange('blood_glucose', e.target.value)}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>70</span>
                  <span>300</span>
                </div>
              </div>

              {interventionLoading && (
                <div className="text-center text-sm text-gray-500">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary-600 inline-block mr-2"></div>
                  Simulating intervention...
                </div>
              )}
            </div>
          </div>

          {/* AI Co-Pilot Suggestions */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">AI Co-Pilot Suggestions</h3>
            
            <button
              onClick={handleGetSuggestion}
              disabled={suggestionLoading}
              className="w-full bg-primary-600 text-white px-4 py-2 rounded-md hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed mb-4"
            >
              {suggestionLoading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white inline-block mr-2"></div>
                  Generating...
                </>
              ) : (
                'Get AI Suggestion'
              )}
            </button>

            {suggestion && (
              <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
                <div className="flex">
                  <div className="flex-shrink-0">
                    <svg className="h-5 w-5 text-blue-400" viewBox="0 0 20 20" fill="currentColor">
                      <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
                    </svg>
                  </div>
                  <div className="ml-3">
                    <h4 className="text-sm font-medium text-blue-800">AI Recommendation</h4>
                    <div className="mt-2 text-sm text-blue-700">
                      <p>{suggestion}</p>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Risk Summary */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Risk Summary</h3>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Current Risk:</span>
                <span className={`text-sm font-medium ${riskInfo.color}`}>
                  {(currentRisk * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">7-Day Average:</span>
                <span className="text-sm font-medium text-gray-900">
                  {(originalForecast.slice(0, 7).reduce((a, b) => a + b, 0) / 7 * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">30-Day Average:</span>
                <span className="text-sm font-medium text-gray-900">
                  {(originalForecast.slice(0, 30).reduce((a, b) => a + b, 0) / 30 * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">90-Day Average:</span>
                <span className="text-sm font-medium text-gray-900">
                  {(originalForecast.reduce((a, b) => a + b, 0) / originalForecast.length * 100).toFixed(1)}%
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PatientDetailView;
