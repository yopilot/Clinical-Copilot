"""
Complete Training Pipeline for Clinical Co-Pilot
Runs the full pipeline: data generation -> model training -> explainability setup
"""

import subprocess
import sys
import os

def run_script(script_name, description):
    """
    Run a Python script and handle errors.
    
    Args:
        script_name (str): Name of the script to run
        description (str): Description of what the script does
    """
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Script: {script_name}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=True, text=True, check=True)
        print(result.stdout)
        if result.stderr:
            print("Warnings/Errors:")
            print(result.stderr)
        print(f"✓ {description} completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error running {script_name}:")
        print(e.stdout)
        print(e.stderr)
        return False
    except FileNotFoundError:
        print(f"✗ Script {script_name} not found!")
        return False

def main():
    """
    Run the complete training pipeline.
    """
    print("Clinical Co-Pilot Training Pipeline")
    print("This will generate data, train the model, and set up explainability.")
    print("\nMake sure you have installed all requirements:")
    print("pip install -r requirements.txt")
    
    response = input("\nContinue with training pipeline? (y/n): ")
    if response.lower() != 'y':
        print("Training pipeline cancelled.")
        return
    
    # Step 1: Generate synthetic data
    success1 = run_script("simulate_data.py", "Data Generation")
    if not success1:
        print("Failed to generate data. Stopping pipeline.")
        return
    
    # Step 2: Train the TFT model
    success2 = run_script("model_training.py", "Model Training")
    if not success2:
        print("Failed to train model. Stopping pipeline.")
        return
    
    # Step 3: Create patient archetypes
    success3 = run_script("explainability.py", "Explainability Setup")
    if not success3:
        print("Failed to set up explainability. Stopping pipeline.")
        return
    
    print(f"\n{'='*60}")
    print("🎉 TRAINING PIPELINE COMPLETED SUCCESSFULLY! 🎉")
    print(f"{'='*60}")
    print("\nNext steps:")
    print("1. Set up your environment variables:")
    print("   - Copy .env.example to .env")
    print("   - Add your GEMINI_API_KEY to .env")
    print("2. Start the API server:")
    print("   python main.py")
    print("3. Set up and start the frontend (see frontend/README.md)")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
