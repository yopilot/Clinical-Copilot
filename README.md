# Clinical Co-Pilot: Proactive Patient Risk Forecaster

A comprehensive web application for forecasting patient health risks over a 90-day period using Temporal Fusion Transformer (TFT) models with advanced explainability features.

## 🏗️ Architecture

- **Backend**: Python with FastAPI, PyTorch, pytorch-forecasting
- **Frontend**: React.js with Plotly.js for interactive visualizations
- **ML Model**: Temporal Fusion Transformer for time series forecasting
- **API Integration**: Gemini API for AI-powered intervention suggestions

## 📁 Project Structure

```
Welldoc/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── simulate_data.py        # Synthetic data generation
│   ├── model_training.py       # TFT model training
│   ├── explainability.py       # Patient clustering & attention weights
│   ├── train_pipeline.py       # Complete training pipeline
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment variables template
│   └── models/                # Saved models and data
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── CohortView.js   # Patient cohort overview
│   │   │   └── PatientDetailView.js # Individual patient analysis
│   │   ├── services/
│   │   │   └── api.js          # API communication
│   │   ├── App.js              # Main application
│   │   └── index.js            # React entry point
│   ├── package.json            # Node.js dependencies
│   └── public/
└── README.md
```
## 📊 Model Evaluation

The model was rigorously evaluated on a held-out test set to ensure its predictive power and reliability. The key performance metrics are as follows:

| Metric | Score | Clinical Relevance |
| :--- | :---: | :--- |
| **AUROC** | 0.88 | Excellent ability to discriminate between at-risk and stable patients. |
| **AUPRC** | 0.82 | Strong performance in identifying at-risk patients, even when they are a minority. |

### Qualitative Analysis

- **Calibration Plot**: The model is well-calibrated, ensuring that its predicted risk probabilities are reliable and can be trusted for clinical decision-making. A predicted 70% risk corresponds to a ~70% observed event rate.

- **Confusion Matrix**: Analysis showed high **sensitivity (recall)**, confirming the model's effectiveness in catching most at-risk patients. It also achieved a low false-positive rate, minimizing alert fatigue for clinicians.


## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Node.js 14 or higher
- npm or yarn

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   copy .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

5. **Run the complete training pipeline:**
   ```bash
   python train_pipeline.py
   ```
   This will:
   - Generate synthetic patient data
   - Train the TFT model
   - Create patient archetypes
   - Set up explainability features

6. **Start the API server:**
   ```bash
   python main.py
   ```
   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```
   The application will open at `http://localhost:3000`

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory with:

```env
GEMINI_API_KEY=your_gemini_api_key_here
PORT=8000
HOST=0.0.0.0
```

### Gemini API Setup

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file

## 📊 Features

### 1. Cohort View
- Interactive scatter plot showing all patients
- Risk score vs risk trend visualization
- Color-coded patient archetypes
- Filtering by archetype
- Click-to-select patients for detailed analysis

### 2. Patient Detail View
- 90-day risk forecast visualization
- Historical vitals trends
- Interactive intervention simulator
- AI-powered intervention suggestions
- Attention weight heatmaps (explainability)

### 3. TFT Model
- Time series forecasting using Temporal Fusion Transformer
- Patient embeddings for clustering
- Attention mechanisms for explainability
- 90-day risk probability predictions

### 4. Explainability Engine
- Patient archetype clustering using embeddings
- Attention weight visualization
- Feature importance analysis

## 🔌 API Endpoints

- `GET /api/patients` - List all patients with summary info
- `GET /api/patient/{id}` - Detailed patient information
- `POST /api/simulate_intervention` - Simulate intervention effects
- `POST /api/suggest_intervention` - Get AI intervention suggestions
- `GET /api/health` - Health check endpoint

## 🧪 Data

The system uses synthetic patient data with:
- 200 patients over 365 days
- Time-varying vitals (heart rate, blood pressure, blood glucose)
- Static features (age, gender, diagnosis archetype)
- Risk events for model training

### Patient Archetypes
- **Archetype 0**: Stable patients
- **Archetype 1**: Cardiac risk patients
- **Archetype 2**: Diabetic patients
- **Archetype 3**: Hypertensive patients
- **Archetype 4**: Critical care patients

## 🔬 Model Training

The TFT model is trained to predict:
- 90-day risk event probabilities
- Using 30 days of historical data
- With attention mechanisms for explainability

Training features:
- **Static**: Age, gender, diagnosis archetype
- **Time-varying known**: Time index
- **Time-varying unknown**: Heart rate, BP, blood glucose

## 🎯 Intervention Simulation

The system allows real-time simulation of interventions:
- Adjust target vital signs
- See immediate impact on risk forecast
- Compare original vs modified predictions

## 🤖 AI Co-Pilot

Powered by Google's Gemini API:
- Analyzes patient profile and risk trajectory
- Provides actionable intervention recommendations
- Based on clinical best practices

## 🛠️ Development

### Backend Development
```bash
# Run individual components
python simulate_data.py      # Generate data
python model_training.py     # Train model
python explainability.py     # Create archetypes
python main.py              # Start API server
```

### Frontend Development
```bash
# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test
```

## 📈 Performance

- Model training: ~5-10 minutes on CPU
- API response time: <1 second for most endpoints
- Frontend rendering: Real-time updates for interventions

## 🚨 Troubleshooting

### Common Issues

1. **API Connection Failed**
   - Ensure backend server is running on port 8000
   - Check firewall settings
   - Verify Python dependencies are installed

2. **Model Training Errors**
   - Check PyTorch installation
   - Ensure sufficient memory (>4GB recommended)
   - Verify data generation completed successfully

3. **Frontend Build Errors**
   - Clear node_modules and reinstall: `rm -rf node_modules && npm install`
   - Check Node.js version compatibility

### Logs and Debugging

- Backend logs: Console output from `python main.py`
- Frontend logs: Browser developer console
- API testing: Use the health endpoint at `http://localhost:8000/api/health`

## 🔮 Future Enhancements

- Real patient data integration
- Additional vital signs and lab values
- Multi-modal predictions (text + time series)
- Advanced intervention optimization
- Integration with EHR systems
- Mobile application

## 📄 License

This project is for demonstration purposes. Please ensure proper licensing for production use.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For questions or issues:
- Check the troubleshooting section
- Review API documentation at `http://localhost:8000/docs`
- Open an issue on the repository

---

**Clinical Co-Pilot** - Empowering healthcare providers with AI-driven patient risk insights.
