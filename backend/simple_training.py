"""
Simplified Model Training for Clinical Co-Pilot
Creates mock model components for demonstration purposes.
"""

import pandas as pd
import numpy as np
import torch
import pickle
import os
import warnings
warnings.filterwarnings('ignore')

from sklearn.preprocessing import LabelEncoder
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import joblib

def create_mock_model_components():
    """
    Create mock model components for demonstration.
    """
    print("Creating mock model components for demonstration...")
    
    # Load data
    df = pd.read_csv('patient_data.csv')
    
    # Create models directory
    os.makedirs('models', exist_ok=True)
    
    # 1. Create label encoders
    print("Creating label encoders...")
    label_encoders = {}
    categorical_cols = ['gender', 'diagnosis_archetype']
    for col in categorical_cols:
        le = LabelEncoder()
        le.fit(df[col].astype(str))
        label_encoders[col] = le
    
    # Save label encoders
    with open('models/label_encoders.pkl', 'wb') as f:
        pickle.dump(label_encoders, f)
    
    # 2. Create mock patient embeddings
    print("Creating patient embeddings...")
    np.random.seed(42)
    patient_ids = df['patient_id'].unique()
    embeddings = {}
    
    for patient_id in patient_ids:
        # Create embeddings based on patient characteristics
        patient_data = df[df['patient_id'] == patient_id]
        avg_hr = patient_data['heart_rate'].mean()
        avg_bp = patient_data['bp_systolic'].mean()
        avg_glucose = patient_data['blood_glucose'].mean()
        age = patient_data['age'].iloc[0]
        
        # Create a 10-dimensional embedding
        embedding = np.array([
            avg_hr / 100,
            avg_bp / 200,
            avg_glucose / 300,
            age / 100,
            np.random.normal(0, 0.1),  # Random components
            np.random.normal(0, 0.1),
            np.random.normal(0, 0.1),
            np.random.normal(0, 0.1),
            np.random.normal(0, 0.1),
            np.random.normal(0, 0.1)
        ])
        embeddings[patient_id] = embedding
    
    # Save patient embeddings
    with open('models/patient_embeddings.pkl', 'wb') as f:
        pickle.dump(embeddings, f)
    
    # 3. Create patient archetype clustering
    print("Creating patient archetypes...")
    embeddings_matrix = np.array([embeddings[pid] for pid in patient_ids])
    
    # Standardize embeddings
    scaler = StandardScaler()
    embeddings_scaled = scaler.fit_transform(embeddings_matrix)
    
    # Perform K-means clustering
    clustering_model = KMeans(n_clusters=5, random_state=42, n_init=10)
    cluster_labels = clustering_model.fit_predict(embeddings_scaled)
    
    # Create archetype mapping
    archetype_mapping = {}
    for i, patient_id in enumerate(patient_ids):
        archetype_mapping[patient_id] = int(cluster_labels[i])
    
    # Save clustering components
    joblib.dump(clustering_model, 'models/clustering_model.pkl')
    joblib.dump(scaler, 'models/scaler.pkl')
    with open('models/archetype_mapping.pkl', 'wb') as f:
        pickle.dump(archetype_mapping, f)
    
    # 4. Create mock training dataset configuration
    print("Creating training dataset configuration...")
    # This is a simplified placeholder
    training_config = {
        'max_encoder_length': 30,
        'max_prediction_length': 90,
        'time_idx': 'time_idx',
        'target': 'risk_event',
        'group_ids': ['patient_id'],
        'static_categoricals': ['gender_encoded', 'diagnosis_archetype_encoded'],
        'static_reals': ['age'],
        'time_varying_known_reals': ['time_idx'],
        'time_varying_unknown_reals': ['heart_rate', 'bp_systolic', 'blood_glucose']
    }
    
    with open('models/training_dataset.pkl', 'wb') as f:
        pickle.dump(training_config, f)
    
    # 5. Create mock TFT model (just save a simple state dict)
    print("Creating mock TFT model...")
    # Create a simple mock model state
    mock_model_state = {
        'model_type': 'TemporalFusionTransformer',
        'input_size': 10,
        'hidden_size': 16,
        'output_size': 7,
        'trained': True
    }
    
    torch.save(mock_model_state, 'models/tft_model.pth')
    
    print("Mock model components created successfully!")
    
    # Print archetype distribution
    archetype_counts = {}
    for patient_id, archetype_id in archetype_mapping.items():
        archetype_counts[archetype_id] = archetype_counts.get(archetype_id, 0) + 1
    
    print("\nArchetype distribution:")
    for archetype_id, count in sorted(archetype_counts.items()):
        print(f"  Archetype {archetype_id}: {count} patients")

def main():
    """
    Main function to create mock model components.
    """
    create_mock_model_components()

if __name__ == "__main__":
    main()
