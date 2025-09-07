#!/bin/bash

echo "==============================================="
echo "Clinical Co-Pilot Setup Script"
echo "==============================================="
echo ""

echo "Setting up the complete Clinical Co-Pilot application..."
echo "This script will set up both backend and frontend components."
echo ""

echo "Step 1: Setting up Python backend..."
cd backend

echo "Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "Error creating virtual environment. Please ensure Python 3 is installed."
    exit 1
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error installing Python dependencies."
    exit 1
fi

echo "Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo ""
    echo "IMPORTANT: Please edit backend/.env and add your GEMINI_API_KEY"
    echo "You can get an API key from: https://makersuite.google.com/app/apikey"
    echo ""
fi

echo ""
echo "Step 2: Running training pipeline..."
echo "This may take 5-10 minutes..."
python train_pipeline.py
if [ $? -ne 0 ]; then
    echo "Error in training pipeline."
    exit 1
fi

echo ""
echo "Step 3: Setting up React frontend..."
cd ../frontend

echo "Installing Node.js dependencies..."
npm install
if [ $? -ne 0 ]; then
    echo "Error installing Node.js dependencies. Please ensure Node.js is installed."
    exit 1
fi

echo ""
echo "==============================================="
echo "Setup Complete!"
echo "==============================================="
echo ""
echo "To start the application:"
echo ""
echo "1. Start the backend (in backend directory):"
echo "   source venv/bin/activate"
echo "   python main.py"
echo ""
echo "2. Start the frontend (in frontend directory):"
echo "   npm start"
echo ""
echo "The application will be available at:"
echo "- Frontend: http://localhost:3000"
echo "- Backend API: http://localhost:8000"
echo "- API Documentation: http://localhost:8000/docs"
echo ""
echo "Don't forget to add your GEMINI_API_KEY to backend/.env for AI suggestions!"
echo ""
