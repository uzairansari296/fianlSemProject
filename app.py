"""
Flask API for Diabetes Detection Model
This API provides endpoints for making predictions using the trained diabetes model.
Perfect for integrating with your React project.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os
from diabetes_model import DiabetesDetectionModel

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize the model globally
model = None
MODEL_PATH = 'diabetes_model.joblib'


def load_model():
    """Load the trained model on startup."""
    global model
    if os.path.exists(MODEL_PATH):
        model = DiabetesDetectionModel(MODEL_PATH)
        print(f"✓ Model loaded from {MODEL_PATH}")
    else:
        print(f"⚠ Model file not found at {MODEL_PATH}")
        print("  Please run train_model.py first to generate the model.")
        model = None


@app.before_request
def before_request():
    """Ensure model is loaded before handling requests."""
    if model is None:
        load_model()


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'message': 'Diabetes Detection API is running'
    }), 200


@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Make predictions for diabetes detection.
    
    Expected JSON format:
    {
        "pregnancies": 2,
        "glucose": 120,
        "bloodPressure": 70,
        "skinThickness": 20,
        "insulin": 85,
        "bmi": 28.5,
        "diabetesPedigreeFunction": 0.5,
        "age": 35
    }
    """
    try:
        if model is None:
            return jsonify({
                'error': 'Model not loaded',
                'message': 'Please train the model first using train_model.py'
            }), 503
        
        # Get JSON data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'Invalid request',
                'message': 'No JSON data provided'
            }), 400
        
        # Validate required fields
        required_fields = [
            'pregnancies', 'glucose', 'bloodPressure', 'skinThickness',
            'insulin', 'bmi', 'diabetesPedigreeFunction', 'age'
        ]
        
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': 'Missing fields',
                'missing_fields': missing_fields,
                'required_fields': required_fields
            }), 400
        
        # Convert input to DataFrame with correct column names
        input_df = pd.DataFrame({
            'Pregnancies': [float(data['pregnancies'])],
            'Glucose': [float(data['glucose'])],
            'BloodPressure': [float(data['bloodPressure'])],
            'SkinThickness': [float(data['skinThickness'])],
            'Insulin': [float(data['insulin'])],
            'BMI': [float(data['bmi'])],
            'DiabetesPedigreeFunction': [float(data['diabetesPedigreeFunction'])],
            'Age': [float(data['age'])]
        })
        
        # Make prediction
        prediction = model.predict(input_df)
        
        return jsonify({
            'success': True,
            'result': prediction,
            'input': data
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': 'Value error',
            'message': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'error': 'Prediction error',
            'message': str(e)
        }), 500


@app.route('/api/batch-predict', methods=['POST'])
def batch_predict():
    """
    Make predictions for multiple samples at once.
    
    Expected JSON format:
    {
        "samples": [
            {
                "pregnancies": 2,
                "glucose": 120,
                ...
            },
            {
                "pregnancies": 1,
                "glucose": 100,
                ...
            }
        ]
    }
    """
    try:
        if model is None:
            return jsonify({
                'error': 'Model not loaded',
                'message': 'Please train the model first using train_model.py'
            }), 503
        
        data = request.get_json()
        
        if not data or 'samples' not in data:
            return jsonify({
                'error': 'Invalid request',
                'message': 'Expected JSON with "samples" key'
            }), 400
        
        samples = data['samples']
        
        if not isinstance(samples, list):
            return jsonify({
                'error': 'Invalid request',
                'message': '"samples" must be a list'
            }), 400
        
        if len(samples) == 0:
            return jsonify({
                'error': 'Invalid request',
                'message': 'samples list is empty'
            }), 400
        
        # Process all samples
        results = []
        errors = []
        
        for idx, sample in enumerate(samples):
            try:
                required_fields = [
                    'pregnancies', 'glucose', 'bloodPressure', 'skinThickness',
                    'insulin', 'bmi', 'diabetesPedigreeFunction', 'age'
                ]
                
                missing_fields = [field for field in required_fields if field not in sample]
                if missing_fields:
                    errors.append({
                        'sample_index': idx,
                        'error': 'Missing fields',
                        'missing_fields': missing_fields
                    })
                    continue
                
                input_df = pd.DataFrame({
                    'Pregnancies': [float(sample['pregnancies'])],
                    'Glucose': [float(sample['glucose'])],
                    'BloodPressure': [float(sample['bloodPressure'])],
                    'SkinThickness': [float(sample['skinThickness'])],
                    'Insulin': [float(sample['insulin'])],
                    'BMI': [float(sample['bmi'])],
                    'DiabetesPedigreeFunction': [float(sample['diabetesPedigreeFunction'])],
                    'Age': [float(sample['age'])]
                })
                
                prediction = model.predict(input_df)
                results.append({
                    'sample_index': idx,
                    'prediction': prediction,
                    'input': sample
                })
                
            except Exception as e:
                errors.append({
                    'sample_index': idx,
                    'error': str(e)
                })
        
        return jsonify({
            'success': len(errors) == 0,
            'total_samples': len(samples),
            'successful_predictions': len(results),
            'failed_predictions': len(errors),
            'results': results,
            'errors': errors if errors else None
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Batch prediction error',
            'message': str(e)
        }), 500


@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get information about the model."""
    if model is None:
        return jsonify({
            'error': 'Model not loaded'
        }), 503
    
    try:
        feature_importance = model.get_feature_importance()
        
        return jsonify({
            'success': True,
            'features': model.feature_names,
            'feature_count': len(model.feature_names),
            'feature_importance': feature_importance.to_dict('records'),
            'model_type': 'Random Forest Classifier'
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Error getting model info',
            'message': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Not found',
        'message': 'The requested endpoint does not exist',
        'available_endpoints': [
            '/api/health',
            '/api/predict',
            '/api/batch-predict',
            '/api/model-info'
        ]
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors."""
    return jsonify({
        'error': 'Method not allowed',
        'message': 'This method is not allowed for this endpoint'
    }), 405


# ============================================================================
# STARTUP
# ============================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("DIABETES DETECTION API - Flask Server")
    print("=" * 60)
    print("\nLoading model...")
    load_model()
    
    if model is None:
        print("\n⚠ WARNING: Model not loaded!")
        print("Please run: python train_model.py")
        print("Then restart this server.\n")
    
    print("\nStarting Flask server...")
    print("API running on http://localhost:5000")
    print("\nAvailable endpoints:")
    print("  GET  /api/health           - Health check")
    print("  POST /api/predict          - Single prediction")
    print("  POST /api/batch-predict    - Multiple predictions")
    print("  GET  /api/model-info       - Model information")
    print("\n" + "=" * 60 + "\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')
