@echo off
echo ===============================================
echo Clinical Co-Pilot Setup Script (Conda Version)
echo ===============================================
echo.

echo Setting up the complete Clinical Co-Pilot application...
echo This script will set up both backend and frontend components using Conda.
echo.

echo Step 1: Setting up Python backend with Conda...
cd backend

echo Creating conda environment...
conda create -n clinical-copilot python=3.9 -y
if %errorlevel% neq 0 (
    echo Error creating conda environment.
    pause
    exit /b 1
)

echo Activating conda environment...
call conda activate clinical-copilot

echo Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error installing Python dependencies.
    pause
    exit /b 1
)

echo Setting up environment variables...
if not exist .env (
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit backend\.env and add your GEMINI_API_KEY
    echo You can get an API key from: https://makersuite.google.com/app/apikey
    echo.
)

echo.
echo Step 2: Running training pipeline...
echo This may take 5-10 minutes...
python train_pipeline.py
if %errorlevel% neq 0 (
    echo Error in training pipeline.
    pause
    exit /b 1
)

echo.
echo Step 3: Setting up React frontend...
cd ..\frontend

echo Installing Node.js dependencies...
npm install
if %errorlevel% neq 0 (
    echo Error installing Node.js dependencies. Please ensure Node.js is installed.
    pause
    exit /b 1
)

echo.
echo ===============================================
echo Setup Complete!
echo ===============================================
echo.
echo To start the application:
echo.
echo 1. Start the backend (in backend directory):
echo    conda activate clinical-copilot
echo    python main.py
echo.
echo 2. Start the frontend (in frontend directory):
echo    npm start
echo.
echo The application will be available at:
echo - Frontend: http://localhost:3000
echo - Backend API: http://localhost:8000
echo - API Documentation: http://localhost:8000/docs
echo.
echo Don't forget to add your GEMINI_API_KEY to backend\.env for AI suggestions!
echo.
pause
