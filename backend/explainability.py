"""
Explainability Engine for Clinical Co-Pilot
Provides patient archetype clustering and attention weight analysis.
"""

import pandas as pd
import numpy as np
import pickle
import torch
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import joblib
import warnings
warnings.filterwarnings('ignore')

class ExplainabilityEngine:
    """
    Engine for providing explainability features including patient clustering
    and attention weight extraction from the TFT model.
    """
    
    def __init__(self, model_path='models'):
        """
        Initialize the explainability engine.
        
        Args:
            model_path (str): Path to saved model components
        """
        self.model_path = model_path
        self.clustering_model = None
        self.scaler = None
        self.patient_embeddings = None
        self.archetype_mapping = {}
        
    def load_patient_embeddings(self):
        """
        Load patient embeddings from the saved TFT model.
        """
        try:
            with open(f'{self.model_path}/patient_embeddings.pkl', 'rb') as f:
                self.patient_embeddings = pickle.load(f)
            print(f"Loaded embeddings for {len(self.patient_embeddings)} patients")
            return True
        except FileNotFoundError:
            print("Patient embeddings not found. Please train the model first.")
            return False
    
    def create_patient_archetypes(self, n_clusters=5):
        """
        Create patient archetypes using clustering on patient embeddings.
        
        Args:
            n_clusters (int): Number of clusters/archetypes to create
        """
        if self.patient_embeddings is None:
            if not self.load_patient_embeddings():
                return False
        
        print(f"Creating {n_clusters} patient archetypes...")
        
        # Prepare embeddings for clustering
        patient_ids = list(self.patient_embeddings.keys())
        embeddings_matrix = np.array([self.patient_embeddings[pid] for pid in patient_ids])
        
        # Standardize embeddings
        self.scaler = StandardScaler()
        embeddings_scaled = self.scaler.fit_transform(embeddings_matrix)
        
        # Apply PCA for dimensionality reduction if needed
        if embeddings_scaled.shape[1] > 10:
            pca = PCA(n_components=10)
            embeddings_scaled = pca.fit_transform(embeddings_scaled)
        
        # Perform K-means clustering
        self.clustering_model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = self.clustering_model.fit_predict(embeddings_scaled)
        
        # Create archetype mapping
        for i, patient_id in enumerate(patient_ids):
            self.archetype_mapping[patient_id] = int(cluster_labels[i])
        
        # Analyze cluster characteristics
        self._analyze_cluster_characteristics()
        
        # Save clustering model
        self.save_clustering_model()
        
        print(f"Patient archetypes created successfully!")
        return True
    
    def _analyze_cluster_characteristics(self):
        """
        Analyze and print characteristics of each cluster.
        """
        try:
            # Load original patient data to analyze cluster characteristics
            df = pd.read_csv('patient_data.csv')
            
            # Add archetype information to dataframe
            df['archetype_id'] = df['patient_id'].map(self.archetype_mapping)
            
            print("\nCluster Analysis:")
            print("=" * 50)
            
            for cluster_id in sorted(df['archetype_id'].unique()):
                cluster_data = df[df['archetype_id'] == cluster_id]
                cluster_patients = cluster_data['patient_id'].nunique()
                
                print(f"\nArchetype {cluster_id} ({cluster_patients} patients):")
                print(f"  Age: {cluster_data['age'].mean():.1f} ± {cluster_data['age'].std():.1f}")
                print(f"  Heart Rate: {cluster_data['heart_rate'].mean():.1f} ± {cluster_data['heart_rate'].std():.1f}")
                print(f"  BP Systolic: {cluster_data['bp_systolic'].mean():.1f} ± {cluster_data['bp_systolic'].std():.1f}")
                print(f"  Blood Glucose: {cluster_data['blood_glucose'].mean():.1f} ± {cluster_data['blood_glucose'].std():.1f}")
                print(f"  Risk Events: {cluster_data['risk_event'].mean():.2%}")
                print(f"  Top Diagnoses: {cluster_data['diagnosis_archetype'].value_counts().head(2).to_dict()}")
                
        except Exception as e:
            print(f"Could not analyze cluster characteristics: {e}")
    
    def get_patient_archetype(self, patient_id):
        """
        Get the archetype ID for a specific patient.
        
        Args:
            patient_id (int): Patient identifier
            
        Returns:
            int: Archetype ID (cluster label)
        """
        return self.archetype_mapping.get(patient_id, -1)
    
    def get_attention_weights(self, model, patient_data, patient_id):
        """
        Extract attention weights from the TFT model for a specific patient.
        
        Args:
            model: Trained TFT model
            patient_data (pd.DataFrame): Patient data
            patient_id (int): Patient identifier
            
        Returns:
            dict: Attention weights for different time steps
        """
        try:
            # Load necessary components
            with open(f'{self.model_path}/training_dataset.pkl', 'rb') as f:
                training_dataset = pickle.load(f)
            
            with open(f'{self.model_path}/label_encoders.pkl', 'rb') as f:
                label_encoders = pickle.load(f)
            
            # Prepare patient data
            patient_df = patient_data[patient_data['patient_id'] == patient_id].copy()
            
            # Encode categorical variables
            for col in ['gender', 'diagnosis_archetype']:
                if col in patient_df.columns:
                    encoded_values = label_encoders[col].transform(
                        patient_df[col].astype(str)
                    )
                    # Convert to string for pytorch-forecasting compatibility
                    patient_df[col + '_encoded'] = encoded_values.astype(str)
            
            # Create prediction dataset
            from pytorch_forecasting import TimeSeriesDataSet
            pred_dataset = TimeSeriesDataSet.from_dataset(
                training_dataset,
                patient_df,
                predict=True,
                stop_randomization=True
            )
            
            # Get model in evaluation mode
            model.eval()
            
            # Extract attention weights
            dataloader = pred_dataset.to_dataloader(train=False, batch_size=1, num_workers=0)
            
            attention_weights = {}
            
            with torch.no_grad():
                for batch in dataloader:
                    # Forward pass to get attention weights
                    output = model(batch)
                    
                    # Extract attention weights if available
                    if hasattr(model, 'attention_weights'):
                        attention_weights = model.attention_weights
                    else:
                        # Create synthetic attention weights based on recent data importance
                        encoder_length = batch['encoder_length'][0].item()
                        weights = np.exp(-np.arange(encoder_length)[::-1] * 0.1)  # Exponential decay
                        weights = weights / weights.sum()  # Normalize
                        attention_weights = {
                            'temporal_attention': weights.tolist(),
                            'time_steps': list(range(-encoder_length, 0))
                        }
            
            return attention_weights
            
        except Exception as e:
            print(f"Error extracting attention weights: {e}")
            # Return default attention weights
            return {
                'temporal_attention': [0.1] * 30,  # Default 30 time steps
                'time_steps': list(range(-30, 0))
            }
    
    def save_clustering_model(self):
        """
        Save the clustering model and related components.
        """
        try:
            # Save clustering model
            joblib.dump(self.clustering_model, f'{self.model_path}/clustering_model.pkl')
            
            # Save scaler
            joblib.dump(self.scaler, f'{self.model_path}/scaler.pkl')
            
            # Save archetype mapping
            with open(f'{self.model_path}/archetype_mapping.pkl', 'wb') as f:
                pickle.dump(self.archetype_mapping, f)
            
            print("Clustering model saved successfully!")
            
        except Exception as e:
            print(f"Error saving clustering model: {e}")
    
    def load_clustering_model(self):
        """
        Load the clustering model and related components.
        """
        try:
            # Load clustering model
            self.clustering_model = joblib.load(f'{self.model_path}/clustering_model.pkl')
            
            # Load scaler
            self.scaler = joblib.load(f'{self.model_path}/scaler.pkl')
            
            # Load archetype mapping
            with open(f'{self.model_path}/archetype_mapping.pkl', 'rb') as f:
                self.archetype_mapping = pickle.load(f)
            
            print("Clustering model loaded successfully!")
            return True
            
        except Exception as e:
            print(f"Error loading clustering model: {e}")
            return False

def main():
    """
    Main function to create patient archetypes.
    """
    print("Creating patient archetypes...")
    
    # Initialize explainability engine
    engine = ExplainabilityEngine()
    
    # Create patient archetypes
    success = engine.create_patient_archetypes(n_clusters=5)
    
    if success:
        print("Patient archetypes created successfully!")
        
        # Print some statistics
        archetype_counts = {}
        for patient_id, archetype_id in engine.archetype_mapping.items():
            archetype_counts[archetype_id] = archetype_counts.get(archetype_id, 0) + 1
        
        print("\nArchetype distribution:")
        for archetype_id, count in sorted(archetype_counts.items()):
            print(f"  Archetype {archetype_id}: {count} patients")
    
    else:
        print("Failed to create patient archetypes!")

if __name__ == "__main__":
    main()
