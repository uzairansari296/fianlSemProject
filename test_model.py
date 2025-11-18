"""
Test script to verify the diabetes detection model is working correctly.
Run this after training to test predictions locally.
"""

import os
import sys
import pandas as pd
from diabetes_model import DiabetesDetectionModel


def test_model():
    """Test the trained model with sample data."""
    
    print("=" * 70)
    print("DIABETES DETECTION MODEL - TEST SCRIPT")
    print("=" * 70)
    
    # Check if model file exists
    model_path = 'diabetes_model.joblib'
    if not os.path.exists(model_path):
        print(f"\n❌ ERROR: Model file not found at '{model_path}'")
        print("Please run: python train_model.py")
        return False
    
    try:
        # Load the model
        print("\n[1/3] Loading trained model...")
        model = DiabetesDetectionModel(model_path)
        print("    ✓ Model loaded successfully!")
        
        # Test 1: Single prediction
        print("\n[2/3] Testing single prediction...")
        test_sample = pd.DataFrame({
            'Pregnancies': [2],
            'Glucose': [120],
            'BloodPressure': [70],
            'SkinThickness': [20],
            'Insulin': [85],
            'BMI': [28.5],
            'DiabetesPedigreeFunction': [0.5],
            'Age': [35]
        })
        
        prediction = model.predict(test_sample)
        print(f"    ✓ Prediction: {prediction['prediction']}")
        print(f"    ✓ Confidence (No Diabetes): {prediction['confidence_no_diabetes']:.4f}")
        print(f"    ✓ Confidence (Diabetes): {prediction['confidence_diabetes']:.4f}")
        
        # Test 2: Multiple predictions
        print("\n[3/3] Testing batch predictions...")
        batch_samples = pd.DataFrame({
            'Pregnancies': [2, 1, 5],
            'Glucose': [120, 100, 150],
            'BloodPressure': [70, 65, 80],
            'SkinThickness': [20, 15, 25],
            'Insulin': [85, 60, 100],
            'BMI': [28.5, 26.0, 32.0],
            'DiabetesPedigreeFunction': [0.5, 0.3, 0.8],
            'Age': [35, 28, 45]
        })
        
        predictions = model.predict(batch_samples)
        print(f"    ✓ Made {len(predictions)} predictions")
        for i, pred in enumerate(predictions):
            print(f"      Sample {i+1}: {pred['prediction']} (Confidence: {pred['confidence_diabetes']:.2%})")
        
        # Test 3: Feature importance
        print("\n[4/4] Getting feature importance...")
        importance = model.get_feature_importance()
        print("    ✓ Top 3 important features:")
        for idx, row in importance.head(3).iterrows():
            print(f"      {row['Feature']}: {row['Importance']:.4f}")
        
        print("\n" + "=" * 70)
        print("✓ ALL TESTS PASSED!")
        print("=" * 70)
        print("\nModel is ready for use! 🎉")
        print("\nNext steps:")
        print("1. Start the API server: python app.py")
        print("2. Call endpoints from your React app")
        print("\n" + "=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_model()
    sys.exit(0 if success else 1)
