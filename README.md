# Diabetes Detection Model for React Integration

A complete machine learning solution for diabetes prediction that can be easily integrated into your React project.

## 📁 Project Structure

```
├── diabetes.csv                    # Original dataset
├── diabetes_model.py              # Main model class (reusable)
├── train_model.py                 # Script to train and save the model
├── app.py                         # Flask API for React integration
├── requirements.txt               # Python dependencies
├── diabetes_detection_model.ipynb  # Jupyter notebook for exploration
└── README.md                      # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Train the Model

```bash
python train_model.py
```

This will:
- Load and preprocess the `diabetes.csv` file
- Split data into training (80%) and testing (20%) sets
- Train a Random Forest classifier
- Save the model and scaler as `diabetes_model.joblib` and `diabetes_model_scaler.joblib`
- Display performance metrics

### 3. Start the Flask API Server

```bash
python app.py
```

The API will start on `http://localhost:5000`

## 🔌 API Endpoints

### 1. Health Check
```http
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "message": "Diabetes Detection API is running"
}
```

### 2. Single Prediction
```http
POST /api/predict
Content-Type: application/json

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
```

**Response:**
```json
{
  "success": true,
  "result": {
    "prediction": "No Diabetes",
    "prediction_code": 0,
    "confidence_no_diabetes": 0.78,
    "confidence_diabetes": 0.22
  },
  "input": { ... }
}
```

### 3. Batch Predictions
```http
POST /api/batch-predict
Content-Type: application/json

{
  "samples": [
    {
      "pregnancies": 2,
      "glucose": 120,
      "bloodPressure": 70,
      "skinThickness": 20,
      "insulin": 85,
      "bmi": 28.5,
      "diabetesPedigreeFunction": 0.5,
      "age": 35
    },
    {
      "pregnancies": 1,
      "glucose": 100,
      ...
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "total_samples": 2,
  "successful_predictions": 2,
  "failed_predictions": 0,
  "results": [ ... ],
  "errors": null
}
```

### 4. Model Information
```http
GET /api/model-info
```

**Response:**
```json
{
  "success": true,
  "features": [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    ...
  ],
  "feature_count": 8,
  "feature_importance": [
    {
      "Feature": "Glucose",
      "Importance": 0.25
    },
    ...
  ],
  "model_type": "Random Forest Classifier"
}
```

## 🧠 Using the Model in Python

```python
from diabetes_model import DiabetesDetectionModel
import pandas as pd

# Load the trained model
model = DiabetesDetectionModel('diabetes_model.joblib')

# Make a prediction
sample = pd.DataFrame({
    'Pregnancies': [2],
    'Glucose': [120],
    'BloodPressure': [70],
    'SkinThickness': [20],
    'Insulin': [85],
    'BMI': [28.5],
    'DiabetesPedigreeFunction': [0.5],
    'Age': [35]
})

prediction = model.predict(sample)
print(prediction)
# Output: {'prediction': 'No Diabetes', 'prediction_code': 0, 'confidence_no_diabetes': 0.78, 'confidence_diabetes': 0.22}
```

## ⚛️ React Integration

### Example: Calling the API from React

```javascript
// predictionService.js
const API_URL = 'http://localhost:5000/api';

export const makePrediction = async (patientData) => {
  try {
    const response = await fetch(`${API_URL}/predict`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        pregnancies: patientData.pregnancies,
        glucose: patientData.glucose,
        bloodPressure: patientData.bloodPressure,
        skinThickness: patientData.skinThickness,
        insulin: patientData.insulin,
        bmi: patientData.bmi,
        diabetesPedigreeFunction: patientData.diabetesPedigreeFunction,
        age: patientData.age,
      }),
    });

    if (!response.ok) {
      throw new Error('Prediction failed');
    }

    const data = await response.json();
    return data.result;
  } catch (error) {
    console.error('Error making prediction:', error);
    throw error;
  }
};

export const checkHealth = async () => {
  try {
    const response = await fetch(`${API_URL}/health`);
    return response.ok;
  } catch (error) {
    return false;
  }
};
```

### Example React Component

```javascript
// DiabetesPredictor.jsx
import React, { useState } from 'react';
import { makePrediction } from './predictionService';

export const DiabetesPredictor = () => {
  const [formData, setFormData] = useState({
    pregnancies: '',
    glucose: '',
    bloodPressure: '',
    skinThickness: '',
    insulin: '',
    bmi: '',
    diabetesPedigreeFunction: '',
    age: '',
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: parseFloat(value) || '',
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const prediction = await makePrediction(formData);
      setResult(prediction);
    } catch (err) {
      setError('Failed to make prediction. Make sure the API server is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="predictor-container">
      <h2>Diabetes Detection</h2>
      
      <form onSubmit={handleSubmit}>
        <input
          type="number"
          name="pregnancies"
          placeholder="Pregnancies"
          value={formData.pregnancies}
          onChange={handleChange}
          required
        />
        <input
          type="number"
          name="glucose"
          placeholder="Glucose"
          value={formData.glucose}
          onChange={handleChange}
          required
        />
        <input
          type="number"
          name="bloodPressure"
          placeholder="Blood Pressure"
          value={formData.bloodPressure}
          onChange={handleChange}
          required
        />
        <input
          type="number"
          name="skinThickness"
          placeholder="Skin Thickness"
          value={formData.skinThickness}
          onChange={handleChange}
          required
        />
        <input
          type="number"
          name="insulin"
          placeholder="Insulin"
          value={formData.insulin}
          onChange={handleChange}
          required
        />
        <input
          type="number"
          name="bmi"
          placeholder="BMI"
          value={formData.bmi}
          onChange={handleChange}
          required
        />
        <input
          type="number"
          name="diabetesPedigreeFunction"
          placeholder="Diabetes Pedigree Function"
          value={formData.diabetesPedigreeFunction}
          onChange={handleChange}
          required
        />
        <input
          type="number"
          name="age"
          placeholder="Age"
          value={formData.age}
          onChange={handleChange}
          required
        />
        
        <button type="submit" disabled={loading}>
          {loading ? 'Loading...' : 'Predict'}
        </button>
      </form>

      {error && <div className="error">{error}</div>}

      {result && (
        <div className="result">
          <h3>Prediction Result</h3>
          <p>Diagnosis: <strong>{result.prediction}</strong></p>
          <p>Confidence (No Diabetes): {(result.confidence_no_diabetes * 100).toFixed(2)}%</p>
          <p>Confidence (Diabetes): {(result.confidence_diabetes * 100).toFixed(2)}%</p>
        </div>
      )}
    </div>
  );
};
```

## 📊 Model Specifications

- **Algorithm**: Random Forest Classifier
- **Training Samples**: 614 (80% of dataset)
- **Test Samples**: 154 (20% of dataset)
- **Features**: 8 medical parameters
- **Output**: Binary classification (Diabetes / No Diabetes)

### Features Used:
1. **Pregnancies** - Number of times pregnant
2. **Glucose** - Plasma glucose concentration (2 hours in an oral glucose tolerance test)
3. **BloodPressure** - Diastolic blood pressure (mm Hg)
4. **SkinThickness** - Triceps skin fold thickness (mm)
5. **Insulin** - 2-Hour serum insulin (mu U/ml)
6. **BMI** - Body mass index (weight in kg/(height in m)²)
7. **DiabetesPedigreeFunction** - Diabetes pedigree function
8. **Age** - Age (years)

## 🔧 Troubleshooting

### Model not found error
```
Error: Model file not found at diabetes_model.joblib
```
**Solution**: Run `python train_model.py` to train and save the model first.

### CORS errors in React
If you get CORS errors, the Flask app already has CORS enabled. Make sure you're:
- Calling the correct API URL: `http://localhost:5000`
- Using the correct HTTP methods (GET/POST)

### Connection refused
```
ConnectionRefused: [Errno 10061]
```
**Solution**: Make sure the Flask API server is running with `python app.py`

## 📚 Additional Resources

- **Pima Indians Diabetes Dataset**: https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database
- **scikit-learn Documentation**: https://scikit-learn.org/
- **Flask Documentation**: https://flask.palletsprojects.com/

## 📝 License

This project uses the Pima Indians Diabetes Dataset from UCI ML Repository.

## 🤝 Support

For issues or questions about the model, refer to the inline code documentation or create an issue.
