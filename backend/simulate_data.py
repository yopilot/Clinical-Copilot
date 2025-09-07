"""
Data Simulation for Clinical Co-Pilot
Generates synthetic patient data for the risk forecasting model.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_patient_data(n_patients=200, n_days=365):
    """
    Generate synthetic patient data for training the risk forecasting model.
    
    Args:
        n_patients (int): Number of patients to generate
        n_days (int): Number of days of data per patient
    
    Returns:
        pd.DataFrame: Generated patient data
    """
    
    # Set random seed for reproducibility
    np.random.seed(42)
    random.seed(42)
    
    # Define diagnosis archetypes
    archetypes = ['Chronic_Diabetes', 'Heart_Failure', 'Stable', 'Hypertension', 'COPD']
    archetype_weights = [0.3, 0.2, 0.25, 0.15, 0.1]
    
    data = []
    
    for patient_id in range(1, n_patients + 1):
        # Generate static patient characteristics
        age = np.random.normal(65, 15)  # Mean age 65, std 15
        age = max(18, min(95, age))  # Clamp between 18-95
        
        gender = np.random.choice(['M', 'F'])
        diagnosis_archetype = np.random.choice(archetypes, p=archetype_weights)
        
        # Base vital signs influenced by archetype
        if diagnosis_archetype == 'Chronic_Diabetes':
            base_hr = np.random.normal(75, 8)
            base_bp_sys = np.random.normal(140, 15)
            base_glucose = np.random.normal(180, 30)
            risk_multiplier = 1.5
        elif diagnosis_archetype == 'Heart_Failure':
            base_hr = np.random.normal(85, 10)
            base_bp_sys = np.random.normal(120, 20)
            base_glucose = np.random.normal(110, 20)
            risk_multiplier = 2.0
        elif diagnosis_archetype == 'Hypertension':
            base_hr = np.random.normal(80, 8)
            base_bp_sys = np.random.normal(160, 20)
            base_glucose = np.random.normal(105, 15)
            risk_multiplier = 1.3
        elif diagnosis_archetype == 'COPD':
            base_hr = np.random.normal(90, 12)
            base_bp_sys = np.random.normal(135, 18)
            base_glucose = np.random.normal(115, 20)
            risk_multiplier = 1.7
        else:  # Stable
            base_hr = np.random.normal(70, 8)
            base_bp_sys = np.random.normal(125, 12)
            base_glucose = np.random.normal(95, 10)
            risk_multiplier = 0.5
        
        # Generate time series for this patient
        for day in range(n_days):
            time_idx = day
            
            # Add seasonal and trend components
            seasonal_hr = 5 * np.sin(2 * np.pi * day / 365)  # Annual cycle
            trend_hr = 0.01 * day  # Slight upward trend
            daily_noise_hr = np.random.normal(0, 5)
            
            seasonal_bp = 10 * np.sin(2 * np.pi * day / 365)
            trend_bp = 0.02 * day
            daily_noise_bp = np.random.normal(0, 8)
            
            seasonal_glucose = 15 * np.sin(2 * np.pi * day / 365)
            trend_glucose = 0.05 * day
            daily_noise_glucose = np.random.normal(0, 12)
            
            # Calculate final vitals
            heart_rate = base_hr + seasonal_hr + trend_hr + daily_noise_hr
            heart_rate = max(50, min(150, heart_rate))  # Physiological limits
            
            bp_systolic = base_bp_sys + seasonal_bp + trend_bp + daily_noise_bp
            bp_systolic = max(80, min(220, bp_systolic))
            
            blood_glucose = base_glucose + seasonal_glucose + trend_glucose + daily_noise_glucose
            blood_glucose = max(60, min(400, blood_glucose))
            
            # Calculate risk event probability based on multiple factors
            # Risk increases with extreme values and patient archetype
            hr_risk = 0 if 60 <= heart_rate <= 100 else 0.1
            bp_risk = 0 if bp_systolic <= 140 else 0.15 * (bp_systolic - 140) / 80
            glucose_risk = 0 if blood_glucose <= 126 else 0.1 * (blood_glucose - 126) / 100
            
            # Age risk factor
            age_risk = max(0, (age - 50) / 100)
            
            # Base daily risk
            base_risk = 0.02 * risk_multiplier
            total_risk = base_risk + hr_risk + bp_risk + glucose_risk + age_risk
            total_risk = min(0.8, total_risk)  # Cap at 80%
            
            # Generate risk event (binary outcome)
            risk_event = 1 if np.random.random() < total_risk else 0
            
            # Add some correlation to make events more likely to cluster
            if day > 0 and data and data[-1]['risk_event'] == 1:
                risk_event = 1 if np.random.random() < 0.3 else risk_event
            
            data.append({
                'patient_id': patient_id,
                'time_idx': time_idx,
                'heart_rate': round(heart_rate, 1),
                'bp_systolic': round(bp_systolic, 1),
                'blood_glucose': round(blood_glucose, 1),
                'age': round(age, 0),
                'gender': gender,
                'diagnosis_archetype': diagnosis_archetype,
                'risk_event': risk_event
            })
    
    return pd.DataFrame(data)

def main():
    """Generate and save synthetic patient data."""
    print("Generating synthetic patient data...")
    
    # Generate data
    df = generate_patient_data(n_patients=200, n_days=365)
    
    # Save to CSV
    output_path = 'patient_data.csv'
    df.to_csv(output_path, index=False)
    
    print(f"Data generated successfully!")
    print(f"Total records: {len(df)}")
    print(f"Patients: {df['patient_id'].nunique()}")
    print(f"Time range: {df['time_idx'].min()} to {df['time_idx'].max()} days")
    print(f"Risk events: {df['risk_event'].sum()} ({df['risk_event'].mean():.2%})")
    print(f"Data saved to: {output_path}")
    
    # Display summary statistics
    print("\nArchetype distribution:")
    print(df.groupby('diagnosis_archetype')['patient_id'].nunique().to_string())
    
    print("\nVital signs summary:")
    print(df[['heart_rate', 'bp_systolic', 'blood_glucose']].describe())

if __name__ == "__main__":
    main()
