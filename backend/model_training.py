"""
Model Training for Clinical Co-Pilot
Implements and trains the Temporal Fusion Transformer (TFT) model for patient risk forecasting.
"""

import pandas as pd
import numpy as np
import torch
import pickle
import warnings
warnings.filterwarnings('ignore')

from pytorch_forecasting import TimeSeriesDataSet, TemporalFusionTransformer
from pytorch_forecasting.data import GroupNormalizer
from pytorch_forecasting.metrics import QuantileLoss
import pytorch_lightning as pl
from pytorch_lightning.callbacks import EarlyStopping, LearningRateMonitor
from sklearn.preprocessing import LabelEncoder
import os

class TFTRiskForecaster:
    """
    Temporal Fusion Transformer for patient risk forecasting.
    """
    
    def __init__(self):
        self.model = None
        self.training_data = None
        self.validation_data = None
        self.label_encoders = {}
        self.patient_embeddings = None
        
    def prepare_data(self, df, max_encoder_length=30, max_prediction_length=90):
        """
        Prepare data for TFT training.
        
        Args:
            df (pd.DataFrame): Raw patient data
            max_encoder_length (int): Length of input sequence
            max_prediction_length (int): Length of forecast horizon
        """
        print("Preparing data for TFT training...")
        
        # Encode categorical variables
        categorical_cols = ['gender', 'diagnosis_archetype']
        for col in categorical_cols:
            le = LabelEncoder()
            encoded_values = le.fit_transform(df[col].astype(str))
            # Convert to string for pytorch-forecasting compatibility
            df[col + '_encoded'] = encoded_values.astype(str)
            self.label_encoders[col] = le
        
        # Ensure we have enough data for each patient
        patient_counts = df.groupby('patient_id')['time_idx'].count()
        valid_patients = patient_counts[patient_counts >= max_encoder_length + max_prediction_length].index
        df = df[df['patient_id'].isin(valid_patients)].copy()
        
        print(f"Valid patients after filtering: {len(valid_patients)}")
        
        # Create training cutoff (80% of time series for training)
        max_time = df['time_idx'].max()
        training_cutoff = int(max_time * 0.8)
        
        # Define the TimeSeriesDataSet
        self.training_data = TimeSeriesDataSet(
            df[df['time_idx'] <= training_cutoff],
            time_idx='time_idx',
            target='risk_event',
            group_ids=['patient_id'],
            min_encoder_length=max_encoder_length // 2,
            max_encoder_length=max_encoder_length,
            min_prediction_length=1,
            max_prediction_length=max_prediction_length,
            static_categoricals=['gender_encoded', 'diagnosis_archetype_encoded'],
            static_reals=['age'],
            time_varying_known_reals=['time_idx'],
            time_varying_unknown_reals=['heart_rate', 'bp_systolic', 'blood_glucose'],
            target_normalizer=GroupNormalizer(groups=['patient_id']),
            add_relative_time_idx=True,
            add_target_scales=True,
            add_encoder_length=True,
            allow_missing_timesteps=True
        )
        
        # Create validation dataset
        self.validation_data = TimeSeriesDataSet.from_dataset(
            self.training_data,
            df,
            predict=True,
            stop_randomization=True
        )
        
        print(f"Training samples: {len(self.training_data)}")
        print(f"Validation samples: {len(self.validation_data)}")
        
        return self.training_data, self.validation_data
    
    def train_model(self, max_epochs=50, gpus=0, batch_size=64):
        """
        Train the TFT model.
        
        Args:
            max_epochs (int): Maximum training epochs
            gpus (int): Number of GPUs to use (ignored, using CPU)
            batch_size (int): Training batch size
        """
        print("Training TFT model...")
        
        # Create data loaders
        train_dataloader = self.training_data.to_dataloader(
            train=True, batch_size=batch_size, num_workers=0
        )
        val_dataloader = self.validation_data.to_dataloader(
            train=False, batch_size=batch_size * 10, num_workers=0
        )
        
        # Configure model
        self.model = TemporalFusionTransformer.from_dataset(
            self.training_data,
            learning_rate=0.03,
            hidden_size=16,  # Smaller for proof of concept
            attention_head_size=1,
            dropout=0.1,
            hidden_continuous_size=8,
            output_size=7,  # 7 quantiles
            loss=QuantileLoss(),
            reduce_on_plateau_patience=4,
        )
        
        print(f"Model size: {self.model.size()}")
        
        # Setup trainer with compatible configuration
        trainer = pl.Trainer(
            max_epochs=max_epochs,
            enable_progress_bar=True,
            enable_model_summary=True,
            gradient_clip_val=0.1,
            limit_train_batches=0.1,  # Use only 10% of data for faster training
            limit_val_batches=0.2,   # Use 20% of validation data
            accelerator="cpu",
            devices=1,
            logger=False,  # Disable logging for simplicity
            enable_checkpointing=False  # Disable checkpointing
        )
        
        # Train model
        trainer.fit(
            self.model,
            train_dataloaders=train_dataloader,
            val_dataloaders=val_dataloader,
        )
        
        print("Model training completed!")
        
    def extract_patient_embeddings(self):
        """
        Extract patient embeddings from the trained model for clustering.
        """
        print("Extracting patient embeddings...")
        
        # Get a sample of data to extract embeddings
        sample_data = self.validation_data.to_dataloader(
            train=False, batch_size=len(self.validation_data), num_workers=0
        )
        
        self.model.eval()
        embeddings = {}
        
        with torch.no_grad():
            for batch in sample_data:
                # Extract embeddings from the model
                # This gets the static variable embeddings
                static_embedding = self.model.static_variable_selection(batch)
                
                # Get patient IDs from the batch
                patient_ids = batch['groups'].squeeze().numpy()
                embeddings_batch = static_embedding.cpu().numpy()
                
                for i, patient_id in enumerate(patient_ids):
                    if patient_id not in embeddings:
                        embeddings[patient_id] = embeddings_batch[i]
        
        self.patient_embeddings = embeddings
        print(f"Extracted embeddings for {len(embeddings)} patients")
        
        return embeddings
    
    def save_model(self, model_path='models'):
        """
        Save the trained model and associated components.
        
        Args:
            model_path (str): Directory to save models
        """
        os.makedirs(model_path, exist_ok=True)
        
        # Save the model
        torch.save(self.model.state_dict(), f'{model_path}/tft_model.pth')
        
        # Save the training dataset (needed for predictions)
        with open(f'{model_path}/training_dataset.pkl', 'wb') as f:
            pickle.dump(self.training_data, f)
        
        # Save label encoders
        with open(f'{model_path}/label_encoders.pkl', 'wb') as f:
            pickle.dump(self.label_encoders, f)
        
        # Save patient embeddings
        with open(f'{model_path}/patient_embeddings.pkl', 'wb') as f:
            pickle.dump(self.patient_embeddings, f)
        
        print(f"Model and components saved to {model_path}/")
    
    def predict_patient_risk(self, patient_data, patient_id):
        """
        Generate 90-day risk forecast for a specific patient.
        
        Args:
            patient_data (pd.DataFrame): Historical data for the patient
            patient_id (int): Patient identifier
            
        Returns:
            np.array: 90-day risk forecast
        """
        if self.model is None:
            raise ValueError("Model not trained yet!")
        
        # Prepare patient data for prediction
        patient_df = patient_data[patient_data['patient_id'] == patient_id].copy()
        
        # Encode categorical variables
        for col in ['gender', 'diagnosis_archetype']:
            if col in patient_df.columns:
                patient_df[col + '_encoded'] = self.label_encoders[col].transform(
                    patient_df[col].astype(str)
                )
        
        # Create prediction dataset
        pred_dataset = TimeSeriesDataSet.from_dataset(
            self.training_data,
            patient_df,
            predict=True,
            stop_randomization=True
        )
        
        # Generate predictions
        predictions = self.model.predict(
            pred_dataset.to_dataloader(train=False, batch_size=1, num_workers=0),
            return_y=True
        )
        
        # Return the median prediction (quantile 0.5)
        return predictions[0][:, 3].cpu().numpy()  # Index 3 is the median

def main():
    """
    Main training pipeline.
    """
    # Load data
    print("Loading patient data...")
    df = pd.read_csv('patient_data.csv')
    
    # Initialize and train model
    forecaster = TFTRiskForecaster()
    
    # Prepare data
    training_data, validation_data = forecaster.prepare_data(df)
    
    # Train model
    forecaster.train_model(max_epochs=50, batch_size=32)
    
    # Extract embeddings
    forecaster.extract_patient_embeddings()
    
    # Save everything
    forecaster.save_model()
    
    print("Training pipeline completed successfully!")

if __name__ == "__main__":
    main()
