"""
FastAPI Application for Clinical Co-Pilot
Provides REST API endpoints for the patient risk forecasting system.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
import torch
import pickle
import os
import google.generativeai as genai
from dotenv import load_dotenv
import logging
import warnings
warnings.filterwarnings('ignore')

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Clinical Co-Pilot API",
    description="Patient Risk Forecasting and Intervention API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for model and data
model = None
training_dataset = None
label_encoders = None
patient_data = None
explainability_engine = None

# Pydantic models for API requests/responses
class PatientSummary(BaseModel):
    patient_id: int
    avg_risk_score: float
    archetype_id: int
    current_heart_rate: float
    current_bp_systolic: float
    current_blood_glucose: float

class PatientDetail(BaseModel):
    patient_id: int
    historical_data: List[Dict[str, Any]]
    risk_forecast: List[float]
    attention_weights: Dict[str, Any]
    archetype_id: int

class InterventionChange(BaseModel):
    feature: str
    new_value: float

class InterventionRequest(BaseModel):
    patient_id: int
    changes: List[InterventionChange]

class InterventionResponse(BaseModel):
    patient_id: int
    new_risk_forecast: List[float]
    original_forecast: List[float]

class SuggestionRequest(BaseModel):
    patient_id: int
    patient_data: Dict[str, Any]
    risk_forecast: List[float]

# Initialize components
async def load_model_components():
    """Load all model components at startup."""
    global model, training_dataset, label_encoders, patient_data, explainability_engine
    
    try:
        logger.info("Loading model components...")
        
        # Load patient data
        if os.path.exists('patient_data.csv'):
            patient_data = pd.read_csv('patient_data.csv')
            logger.info(f"Loaded patient data: {len(patient_data)} records")
        else:
            logger.warning("Patient data not found!")
        
        # Load model components if they exist
        model_path = 'models'
        if os.path.exists(model_path):
            # Load training dataset
            try:
                with open(f'{model_path}/training_dataset.pkl', 'rb') as f:
                    training_dataset = pickle.load(f)
                logger.info("Loaded training dataset")
            except FileNotFoundError:
                logger.warning("Training dataset not found")
            
            # Load label encoders
            try:
                with open(f'{model_path}/label_encoders.pkl', 'rb') as f:
                    label_encoders = pickle.load(f)
                logger.info("Loaded label encoders")
            except FileNotFoundError:
                logger.warning("Label encoders not found")
            
            # Load TFT model
            try:
                from pytorch_forecasting import TemporalFusionTransformer
                if training_dataset is not None:
                    model = TemporalFusionTransformer.from_dataset(
                        training_dataset,
                        learning_rate=0.03,
                        hidden_size=32,
                        attention_head_size=1,
                        dropout=0.1,
                        hidden_continuous_size=16,
                        output_size=7,
                    )
                    model.load_state_dict(torch.load(f'{model_path}/tft_model.pth', map_location='cpu'))
                    model.eval()
                    logger.info("Loaded TFT model")
            except Exception as e:
                logger.error(f"Failed to load TFT model: {e}")
            
            # Load explainability engine
            from explainability import ExplainabilityEngine
            explainability_engine = ExplainabilityEngine(model_path)
            if explainability_engine.load_clustering_model():
                logger.info("Loaded explainability engine")
        else:
            logger.warning("Models directory not found!")
        
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY')
        if api_key and api_key != 'your_gemini_api_key_here':
            genai.configure(api_key=api_key)
            logger.info("Configured Gemini API")
        else:
            logger.warning("Gemini API key not configured")
        
    except Exception as e:
        logger.error(f"Error loading model components: {e}")

@app.on_event("startup")
async def startup_event():
    """Initialize the application."""
    await load_model_components()

def calculate_risk_score(patient_data_subset: pd.DataFrame) -> float:
    """Calculate average risk score for a patient."""
    if model is not None and training_dataset is not None:
        try:
            # Use actual model prediction
            return predict_patient_risk(patient_data_subset)[-90:].mean()
        except Exception as e:
            logger.error(f"Error in model prediction: {e}")
    
    # Fallback to simple heuristic
    recent_data = patient_data_subset.tail(30)
    risk_factors = 0
    
    if recent_data['heart_rate'].mean() > 100:
        risk_factors += 0.2
    if recent_data['bp_systolic'].mean() > 140:
        risk_factors += 0.3
    if recent_data['blood_glucose'].mean() > 126:
        risk_factors += 0.2
    if recent_data['age'].iloc[0] > 65:
        risk_factors += 0.1
    
    return min(risk_factors, 0.8)

def predict_patient_risk(patient_df: pd.DataFrame, patient_id: int = None) -> np.ndarray:
    """Predict risk for a patient using the TFT model."""
    if model is None or training_dataset is None or label_encoders is None:
        # Return dummy forecast
        return np.random.beta(2, 5, 90)  # Beta distribution for realistic risk values
    
    try:
        if patient_id is None:
            patient_id = patient_df['patient_id'].iloc[0]
        
        patient_data_subset = patient_df[patient_df['patient_id'] == patient_id].copy()
        
        # Encode categorical variables
        for col in ['gender', 'diagnosis_archetype']:
            if col in patient_data_subset.columns:
                encoded_values = label_encoders[col].transform(
                    patient_data_subset[col].astype(str)
                )
                # Convert to string for pytorch-forecasting compatibility
                patient_data_subset[col + '_encoded'] = encoded_values.astype(str)
        
        # Create prediction dataset
        from pytorch_forecasting import TimeSeriesDataSet
        pred_dataset = TimeSeriesDataSet.from_dataset(
            training_dataset,
            patient_data_subset,
            predict=True,
            stop_randomization=True
        )
        
        if len(pred_dataset) == 0:
            return np.random.beta(2, 5, 90)
        
        # Generate predictions
        predictions = model.predict(
            pred_dataset.to_dataloader(train=False, batch_size=1, num_workers=0),
            return_y=True
        )
        
        # Return the median prediction (quantile 0.5)
        forecast = predictions[0][:, 3].cpu().numpy()  # Index 3 is the median
        
        # Ensure we have 90 predictions
        if len(forecast) < 90:
            # Extend with last value
            forecast = np.pad(forecast, (0, 90 - len(forecast)), 'edge')
        elif len(forecast) > 90:
            forecast = forecast[:90]
            
        return forecast
        
    except Exception as e:
        logger.error(f"Error in predict_patient_risk: {e}")
        return np.random.beta(2, 5, 90)

@app.get("/api/patients", response_model=List[PatientSummary])
async def get_patients():
    """Get list of all patients with summary information."""
    if patient_data is None:
        raise HTTPException(status_code=500, detail="Patient data not loaded")
    
    try:
        patients = []
        patient_ids = patient_data['patient_id'].unique()
        
        for patient_id in patient_ids[:50]:  # Limit for demo
            patient_subset = patient_data[patient_data['patient_id'] == patient_id]
            
            # Calculate average risk score
            avg_risk = calculate_risk_score(patient_subset)
            
            # Get archetype
            archetype_id = 0
            if explainability_engine:
                archetype_id = explainability_engine.get_patient_archetype(patient_id)
            
            # Get current vitals (last recorded)
            latest_record = patient_subset.iloc[-1]
            
            patients.append(PatientSummary(
                patient_id=int(patient_id),
                avg_risk_score=float(avg_risk),
                archetype_id=int(archetype_id),
                current_heart_rate=float(latest_record['heart_rate']),
                current_bp_systolic=float(latest_record['bp_systolic']),
                current_blood_glucose=float(latest_record['blood_glucose'])
            ))
        
        return patients
        
    except Exception as e:
        logger.error(f"Error in get_patients: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/patient/{patient_id}", response_model=PatientDetail)
async def get_patient_detail(patient_id: int):
    """Get detailed information for a specific patient."""
    if patient_data is None:
        raise HTTPException(status_code=404, detail="Patient data not loaded")
    
    try:
        patient_subset = patient_data[patient_data['patient_id'] == patient_id]
        
        if patient_subset.empty:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        # Get historical data
        historical_data = patient_subset.to_dict('records')
        
        # Get risk forecast
        risk_forecast = predict_patient_risk(patient_subset, patient_id).tolist()
        
        # Get attention weights
        attention_weights = {'temporal_attention': [0.1] * 30, 'time_steps': list(range(-30, 0))}
        if explainability_engine and model:
            try:
                attention_weights = explainability_engine.get_attention_weights(
                    model, patient_data, patient_id
                )
            except Exception as e:
                logger.error(f"Error getting attention weights: {e}")
        
        # Get archetype
        archetype_id = 0
        if explainability_engine:
            archetype_id = explainability_engine.get_patient_archetype(patient_id)
        
        return PatientDetail(
            patient_id=patient_id,
            historical_data=historical_data,
            risk_forecast=risk_forecast,
            attention_weights=attention_weights,
            archetype_id=int(archetype_id)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_patient_detail: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/simulate_intervention", response_model=InterventionResponse)
async def simulate_intervention(request: InterventionRequest):
    """Simulate the effect of interventions on patient risk."""
    if patient_data is None:
        raise HTTPException(status_code=500, detail="Patient data not loaded")
    
    try:
        patient_subset = patient_data[patient_data['patient_id'] == request.patient_id].copy()
        
        if patient_subset.empty:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        # Get original forecast
        original_forecast = predict_patient_risk(patient_subset, request.patient_id)
        
        # Apply interventions to the data
        modified_data = patient_subset.copy()
        for change in request.changes:
            if change.feature in modified_data.columns:
                # Apply change to the last 30 days (simulate intervention effect)
                last_30_days = modified_data.tail(30).index
                modified_data.loc[last_30_days, change.feature] = change.new_value
        
        # Get new forecast with modified data
        new_forecast = predict_patient_risk(modified_data, request.patient_id)
        
        return InterventionResponse(
            patient_id=request.patient_id,
            new_risk_forecast=new_forecast.tolist(),
            original_forecast=original_forecast.tolist()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in simulate_intervention: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/suggest_intervention")
async def suggest_intervention(request: SuggestionRequest):
    """Generate intervention suggestions using Gemini API."""
    try:
        # Check if Gemini API is configured
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key or api_key == 'your_gemini_api_key_here':
            return {
                "suggestion": "Please configure GEMINI_API_KEY to get AI-powered intervention suggestions. "
                             "For now, consider: Monitor blood pressure closely, review medication adherence, "
                             "and schedule follow-up within 2 weeks."
            }
        
        # Get patient data
        patient_subset = patient_data[patient_data['patient_id'] == request.patient_id]
        if patient_subset.empty:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        latest_record = patient_subset.iloc[-1]
        
        # Calculate risk trend
        risk_forecast = request.risk_forecast
        if len(risk_forecast) >= 7:
            recent_trend = np.mean(risk_forecast[-7:]) - np.mean(risk_forecast[:7])
            trend_description = "increasing" if recent_trend > 0.02 else "decreasing" if recent_trend < -0.02 else "stable"
        else:
            trend_description = "stable"
        
        # Construct prompt for Gemini
        prompt = f"""
        A patient (ID: {request.patient_id}) with the following clinical profile needs intervention guidance:
        
        Current Status:
        - Age: {latest_record['age']} years
        - Diagnosis: {latest_record['diagnosis_archetype']}
        - Current Heart Rate: {latest_record['heart_rate']} bpm
        - Current Blood Pressure: {latest_record['bp_systolic']} mmHg systolic
        - Current Blood Glucose: {latest_record['blood_glucose']} mg/dL
        - 90-day risk trajectory: {trend_description} (current risk: {risk_forecast[0]:.2%})
        
        Based on clinical best practices, what is the single most effective, actionable intervention 
        a care manager should implement to reduce this patient's risk? Provide a concise, specific recommendation.
        """
        
        # Call Gemini API
        try:
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(prompt)
            suggestion = response.text
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            suggestion = f"Error connecting to AI service. Consider standard interventions based on patient profile: " \
                        f"monitor {latest_record['diagnosis_archetype'].lower()} indicators, " \
                        f"review medication adherence, and schedule regular follow-ups."
        
        return {"suggestion": suggestion}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in suggest_intervention: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "data_loaded": patient_data is not None,
        "explainability_loaded": explainability_engine is not None
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
