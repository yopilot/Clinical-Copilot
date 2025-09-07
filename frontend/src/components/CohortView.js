/**
 * Cohort View Component
 * Displays all patients in an interactive scatter plot
 */

import React, { useState, useEffect } from 'react';
import Plot from 'react-plotly.js';
import { getPatients } from '../services/api';

const CohortView = ({ onPatientSelect }) => {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedArchetype, setSelectedArchetype] = useState('all');

  useEffect(() => {
    loadPatients();
  }, []);

  const loadPatients = async () => {
    try {
      setLoading(true);
      const data = await getPatients();
      setPatients(data);
      setError(null);
    } catch (err) {
      setError('Failed to load patient data');
      console.error('Error loading patients:', err);
    } finally {
      setLoading(false);
    }
  };

  const calculateRiskTrend = (patient) => {
    // Simulate risk trend calculation
    // In a real implementation, this would be calculated from the risk forecast
    return (Math.random() - 0.5) * 0.4; // Random trend between -0.2 and 0.2
  };

  const getRiskLevel = (riskScore) => {
    if (riskScore < 0.3) return 'Low';
    if (riskScore < 0.6) return 'Medium';
    return 'High';
  };

  const getRiskColor = (riskScore) => {
    if (riskScore < 0.3) return '#22c55e'; // Green
    if (riskScore < 0.6) return '#f59e0b'; // Yellow
    return '#ef4444'; // Red
  };

  const getArchetypeColor = (archetypeId) => {
    const colors = ['#3b82f6', '#8b5cf6', '#22c55e', '#f59e0b', '#ef4444'];
    return colors[archetypeId] || '#6b7280';
  };

  const getArchetypeName = (archetypeId) => {
    const names = ['Stable', 'Cardiac Risk', 'Diabetic', 'Hypertensive', 'Critical'];
    return names[archetypeId] || 'Unknown';
  };

  const filteredPatients = selectedArchetype === 'all' 
    ? patients 
    : patients.filter(p => p.archetype_id === parseInt(selectedArchetype));

  const prepareScatterData = () => {
    const archetypeGroups = {};
    
    filteredPatients.forEach(patient => {
      const archetype = patient.archetype_id;
      if (!archetypeGroups[archetype]) {
        archetypeGroups[archetype] = {
          x: [],
          y: [],
          text: [],
          customdata: [],
          name: `Archetype ${archetype}: ${getArchetypeName(archetype)}`,
          type: 'scatter',
          mode: 'markers',
          marker: {
            color: getArchetypeColor(archetype),
            size: 12,
            opacity: 0.7,
            line: {
              color: 'white',
              width: 1
            }
          },
          hovertemplate: '<b>Patient ID:</b> %{customdata.patient_id}<br>' +
                        '<b>Risk Score:</b> %{x:.1%}<br>' +
                        '<b>Risk Trend:</b> %{y:.1%}<br>' +
                        '<b>Archetype:</b> %{customdata.archetype}<br>' +
                        '<b>Heart Rate:</b> %{customdata.hr} bpm<br>' +
                        '<b>BP Systolic:</b> %{customdata.bp} mmHg<br>' +
                        '<b>Blood Glucose:</b> %{customdata.glucose} mg/dL<br>' +
                        '<extra></extra>'
        };
      }
      
      const riskTrend = calculateRiskTrend(patient);
      
      archetypeGroups[archetype].x.push(patient.avg_risk_score);
      archetypeGroups[archetype].y.push(riskTrend);
      archetypeGroups[archetype].text.push(`Patient ${patient.patient_id}`);
      archetypeGroups[archetype].customdata.push({
        patient_id: patient.patient_id,
        archetype: getArchetypeName(patient.archetype_id),
        hr: patient.current_heart_rate.toFixed(1),
        bp: patient.current_bp_systolic.toFixed(1),
        glucose: patient.current_blood_glucose.toFixed(1)
      });
    });
    
    return Object.values(archetypeGroups);
  };

  const handlePlotClick = (data) => {
    if (data.points && data.points.length > 0) {
      const point = data.points[0];
      const patientId = point.customdata.patient_id;
      onPatientSelect(patientId);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        <span className="ml-3 text-gray-600">Loading patients...</span>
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
            <div className="mt-4">
              <button
                onClick={loadPatients}
                className="bg-red-100 px-3 py-2 rounded-md text-sm font-medium text-red-800 hover:bg-red-200"
              >
                Retry
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Patient Cohort Overview</h2>
            <p className="mt-1 text-gray-600">
              Click on any patient to view detailed risk analysis and intervention options
            </p>
          </div>
          <div className="flex items-center space-x-4">
            <div className="text-sm text-gray-500">
              Total Patients: <span className="font-medium text-gray-900">{filteredPatients.length}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
        <div className="flex items-center space-x-4">
          <label className="text-sm font-medium text-gray-700">Filter by Archetype:</label>
          <select
            value={selectedArchetype}
            onChange={(e) => setSelectedArchetype(e.target.value)}
            className="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
          >
            <option value="all">All Archetypes</option>
            {[0, 1, 2, 3, 4].map(id => (
              <option key={id} value={id}>
                Archetype {id}: {getArchetypeName(id)}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Scatter Plot */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="mb-4">
          <h3 className="text-lg font-semibold text-gray-900">Risk Score vs Risk Trend</h3>
          <p className="text-sm text-gray-600">
            X-axis: Current 90-day average risk score | Y-axis: Risk trend (positive = increasing risk)
          </p>
        </div>
        
        <Plot
          data={prepareScatterData()}
          layout={{
            title: '',
            xaxis: {
              title: 'Current Risk Score (%)',
              tickformat: '.0%',
              range: [0, 1],
              gridcolor: '#f3f4f6',
              zerolinecolor: '#e5e7eb'
            },
            yaxis: {
              title: 'Risk Trend (%)',
              tickformat: '.1%',
              range: [-0.3, 0.3],
              gridcolor: '#f3f4f6',
              zerolinecolor: '#e5e7eb'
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
              b: 100
            },
            hovermode: 'closest'
          }}
          config={{
            displayModeBar: true,
            displaylogo: false,
            modeBarButtonsToRemove: ['pan2d', 'lasso2d', 'autoScale2d', 'resetScale2d']
          }}
          style={{ width: '100%', height: '500px' }}
          onClick={handlePlotClick}
        />
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">
              {filteredPatients.filter(p => p.avg_risk_score < 0.3).length}
            </div>
            <div className="text-sm text-gray-600">Low Risk Patients</div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="text-center">
            <div className="text-2xl font-bold text-yellow-600">
              {filteredPatients.filter(p => p.avg_risk_score >= 0.3 && p.avg_risk_score < 0.6).length}
            </div>
            <div className="text-sm text-gray-600">Medium Risk Patients</div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="text-center">
            <div className="text-2xl font-bold text-red-600">
              {filteredPatients.filter(p => p.avg_risk_score >= 0.6).length}
            </div>
            <div className="text-sm text-gray-600">High Risk Patients</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CohortView;
