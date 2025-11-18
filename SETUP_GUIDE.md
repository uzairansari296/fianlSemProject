# QUICK SETUP GUIDE - Diabetes Detection Model

## 📋 Prerequisites
- Python 3.8+
- pip (Python package manager)
- Node.js & npm (for your React project)

## 🚀 Setup Steps (5 minutes)

### Step 1: Install Python Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Train the Model
```powershell
python train_model.py
```

Expected output:
```
============================================================
DIABETES DETECTION MODEL - TRAINING SCRIPT
============================================================

[1/5] Loading and preprocessing data...
    ✓ Data loaded: 768 samples, 8 features

[2/5] Preparing training and test sets...
    ✓ Training set: 614 samples
    ✓ Test set: 154 samples

[3/5] Training Random Forest model...
    ✓ Model trained successfully!

[4/5] Evaluating model performance...
    ✓ Accuracy:  0.7727
    ✓ Precision: 0.6800
    ✓ Recall:    0.5510
    ✓ F1-Score:  0.6089

[5/5] Saving model and scaler...
    ✓ Model saved to 'diabetes_model.joblib'
    ✓ Scaler saved to 'diabetes_model_scaler.joblib'
```

### Step 3: Start the API Server
```powershell
python app.py
```

Expected output:
```
============================================================
DIABETES DETECTION API - Flask Server
============================================================

Loading model...
✓ Model loaded from diabetes_model.joblib

Starting Flask server...
API running on http://localhost:5000
```

### Step 4: Test the API (Optional)
Open a new PowerShell terminal:

```powershell
# Test health endpoint
curl -X GET http://localhost:5000/api/health

# Test prediction
$body = @{
    pregnancies = 2
    glucose = 120
    bloodPressure = 70
    skinThickness = 20
    insulin = 85
    bmi = 28.5
    diabetesPedigreeFunction = 0.5
    age = 35
} | ConvertTo-Json

curl -X POST http://localhost:5000/api/predict `
  -Headers @{"Content-Type" = "application/json"} `
  -Body $body
```

### Step 5: Integrate with React Project

In your React project, install axios (if not already installed):
```bash
npm install axios
```

Create a service file `src/services/diabetesAPI.js`:

```javascript
import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

const diabetesAPI = axios.create({
  baseURL: API_BASE_URL,
});

export const checkHealth = () => diabetesAPI.get('/health');

export const makePrediction = (patientData) =>
  diabetesAPI.post('/predict', {
    pregnancies: patientData.pregnancies,
    glucose: patientData.glucose,
    bloodPressure: patientData.bloodPressure,
    skinThickness: patientData.skinThickness,
    insulin: patientData.insulin,
    bmi: patientData.bmi,
    diabetesPedigreeFunction: patientData.diabetesPedigreeFunction,
    age: patientData.age,
  });

export const batchPredict = (samples) =>
  diabetesAPI.post('/batch-predict', { samples });

export const getModelInfo = () => diabetesAPI.get('/model-info');

export default diabetesAPI;
```

Use it in your React components:

```javascript
import { makePrediction } from './services/diabetesAPI';

function DiabetesForm() {
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (formData) => {
    setLoading(true);
    try {
      const response = await makePrediction(formData);
      setPrediction(response.data.result);
    } catch (error) {
      console.error('Prediction failed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    // Your form JSX here
  );
}
```

## ✅ Verification Checklist

- [ ] Python 3.8+ installed (`python --version`)
- [ ] All dependencies installed (`pip list | grep -E "flask|pandas|scikit"`)
- [ ] Model training completed (check for `diabetes_model.joblib`)
- [ ] API server running on port 5000
- [ ] React app can call `http://localhost:5000/api/health`
- [ ] Getting predictions from React app

## 🛑 Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'flask'` | Run `pip install -r requirements.txt` |
| `FileNotFoundError: diabetes_model.joblib` | Run `python train_model.py` first |
| `ConnectionRefused` from React | Make sure Flask server is running |
| `CORS error` | Flask already has CORS enabled, check API URL |
| `Port 5000 already in use` | Change port in `app.py` (line: `app.run(port=5000)`) |

## 📚 File Structure

```
Uzair/
├── diabetes.csv                      ← Your dataset
├── diabetes_model.py                 ← Model class (import & use)
├── train_model.py                    ← Train script (run once)
├── app.py                            ← Flask API (run to start server)
├── requirements.txt                  ← Python dependencies
├── diabetes_model.joblib             ← Saved model (generated after train)
├── diabetes_model_scaler.joblib      ← Saved scaler (generated after train)
├── diabetes_detection_model.ipynb    ← Analysis notebook
├── README.md                         ← Full documentation
└── SETUP_GUIDE.md                    ← This file
```

## 🎯 Next Steps

1. ✅ Complete the setup steps above
2. ✅ Integrate API calls in your React project
3. ✅ Test with sample data
4. ✅ Deploy to production (see Production Deployment below)

## 🚀 Production Deployment

### Deploying Flask API
- Use `gunicorn` instead of Flask development server
- Set `debug=False` in `app.py`
- Use environment variables for configuration

### Deploying React App
- Build: `npm run build`
- Deploy to Vercel, Netlify, or your hosting provider
- Update API URL to production endpoint

## 📞 Support

- Check the full README.md for detailed API documentation
- Review diabetes_model.py for advanced usage
- Check the Jupyter notebook for model analysis

---

**Happy coding! 🚀**
