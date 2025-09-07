# Backend Setup Instructions

## Environment Setup

1. **Create Virtual Environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # macOS/Linux
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set Environment Variables**
   ```bash
   copy .env.example .env
   # Edit .env file and add your GEMINI_API_KEY
   ```

## Running the Application

### Option 1: Complete Pipeline (Recommended for first run)
```bash
python train_pipeline.py
```
This will run all steps in sequence.

### Option 2: Manual Steps
```bash
# Step 1: Generate synthetic data
python simulate_data.py

# Step 2: Train the TFT model
python model_training.py

# Step 3: Create patient archetypes
python explainability.py

# Step 4: Start the API server
python main.py
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/health

## Model Files

After training, the following files will be created in the `models/` directory:
- `tft_model.pth` - Trained TFT model weights
- `training_dataset.pkl` - Dataset configuration
- `label_encoders.pkl` - Categorical encoders
- `patient_embeddings.pkl` - Patient embeddings for clustering
- `clustering_model.pkl` - Trained clustering model
- `archetype_mapping.pkl` - Patient to archetype mapping

## Troubleshooting

### PyTorch Installation Issues
If you encounter PyTorch installation issues:
```bash
# For CPU only
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# For CUDA (if you have GPU)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Memory Issues
If training fails due to memory:
- Reduce batch size in `model_training.py` (line with `batch_size=32`)
- Reduce model size parameters
- Close other applications

### Gemini API Issues
- Ensure your API key is valid
- Check your quota at Google AI Studio
- The system will work without Gemini but won't provide AI suggestions
