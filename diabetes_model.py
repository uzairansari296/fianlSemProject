"""
Diabetes Detection Model Module
This module provides functions to train, save, and use a diabetes detection model.
Can be easily integrated into web applications and APIs.
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from typing import Tuple, Dict, Any


class DiabetesDetectionModel:
    """
    A class to handle diabetes detection model training, evaluation, and prediction.
    """
    
    def __init__(self, model_path: str = None):
        """
        Initialize the model.
        
        Args:
            model_path (str): Path to a saved model. If provided, loads the model.
        """
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.model_path = model_path
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
    
    def load_data(self, data_path: str) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Load and preprocess the diabetes dataset.
        
        Args:
            data_path (str): Path to the diabetes.csv file.
            
        Returns:
            Tuple[pd.DataFrame, pd.Series]: Features and target variable.
        """
        df = pd.read_csv(data_path)
        
        # Separate features and target
        X = df.drop('Outcome', axis=1)
        y = df['Outcome']
        
        # Store feature names
        self.feature_names = X.columns.tolist()
        
        # Handle zero values that represent missing data
        zero_columns = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']
        for col in zero_columns:
            if col in X.columns:
                X[col] = X[col].replace(0, np.nan)
        
        # Fill missing values with median
        X = X.fillna(X.median())
        
        return X, y
    
    def prepare_data(self, X: pd.DataFrame, y: pd.Series = None, test_size: float = 0.2, random_state: int = 42) -> Tuple:
        """
        Prepare data for training or prediction.
        
        Args:
            X (pd.DataFrame): Feature data.
            y (pd.Series): Target variable (optional, for training).
            test_size (float): Test set size ratio.
            random_state (int): Random state for reproducibility.
            
        Returns:
            Tuple: Depending on whether y is provided, returns either:
                   - (X_train_scaled, X_test_scaled, y_train, y_test) if y is provided
                   - X_scaled if y is not provided
        """
        # Initialize or use existing scaler
        if self.scaler is None:
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)
        
        if y is not None:
            # Split data for training
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=test_size, random_state=random_state, stratify=y
            )
            return X_train, X_test, y_train, y_test
        else:
            # Return scaled data for prediction
            return X_scaled
    
    def train(self, X_train: np.ndarray, y_train: pd.Series, **kwargs) -> None:
        """
        Train the Random Forest model.
        
        Args:
            X_train (np.ndarray): Training features.
            y_train (pd.Series): Training target.
            **kwargs: Additional parameters for RandomForestClassifier.
        """
        default_params = {
            'n_estimators': 100,
            'random_state': 42,
            'n_jobs': -1
        }
        default_params.update(kwargs)
        
        self.model = RandomForestClassifier(**default_params)
        self.model.fit(X_train, y_train)
        print("Model trained successfully!")
    
    def evaluate(self, X_test: np.ndarray, y_test: pd.Series) -> Dict[str, Any]:
        """
        Evaluate the model on test data.
        
        Args:
            X_test (np.ndarray): Test features.
            y_test (pd.Series): Test target.
            
        Returns:
            Dict: Evaluation metrics.
        """
        if self.model is None:
            raise ValueError("Model not trained. Please train the model first.")
        
        y_pred = self.model.predict(X_test)
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred),
            'recall': recall_score(y_test, y_pred),
            'f1_score': f1_score(y_test, y_pred),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
            'classification_report': classification_report(y_test, y_pred, output_dict=True)
        }
        
        return metrics
    
    def predict(self, X: pd.DataFrame) -> Dict[str, Any]:
        """
        Make predictions on new data.
        
        Args:
            X (pd.DataFrame): Input features.
            
        Returns:
            Dict: Predictions and probabilities.
        """
        if self.model is None:
            raise ValueError("Model not loaded. Please train or load a model first.")
        
        # Validate feature names
        if list(X.columns) != self.feature_names:
            raise ValueError(f"Feature mismatch. Expected: {self.feature_names}, Got: {list(X.columns)}")
        
        # Prepare data
        X_scaled = self.prepare_data(X)
        
        # Make predictions
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)
        
        results = []
        for i in range(len(predictions)):
            results.append({
                'prediction': 'Diabetes' if predictions[i] == 1 else 'No Diabetes',
                'prediction_code': int(predictions[i]),
                'confidence_no_diabetes': float(probabilities[i][0]),
                'confidence_diabetes': float(probabilities[i][1])
            })
        
        return results if len(results) > 1 else results[0]
    
    def save_model(self, model_path: str, scaler_path: str = None) -> None:
        """
        Save the trained model and scaler to disk.
        
        Args:
            model_path (str): Path to save the model.
            scaler_path (str): Path to save the scaler (optional).
        """
        if self.model is None:
            raise ValueError("No model to save. Please train the model first.")
        
        joblib.dump(self.model, model_path)
        print(f"Model saved to {model_path}")
        
        if scaler_path is None:
            scaler_path = model_path.replace('.joblib', '_scaler.joblib')
        
        joblib.dump(self.scaler, scaler_path)
        print(f"Scaler saved to {scaler_path}")
        
        self.model_path = model_path
    
    def load_model(self, model_path: str, scaler_path: str = None) -> None:
        """
        Load a trained model and scaler from disk.
        
        Args:
            model_path (str): Path to the saved model.
            scaler_path (str): Path to the saved scaler (optional).
        """
        self.model = joblib.load(model_path)
        print(f"Model loaded from {model_path}")
        
        if scaler_path is None:
            scaler_path = model_path.replace('.joblib', '_scaler.joblib')
        
        if os.path.exists(scaler_path):
            self.scaler = joblib.load(scaler_path)
            print(f"Scaler loaded from {scaler_path}")
        
        self.model_path = model_path
    
    def get_feature_importance(self) -> pd.DataFrame:
        """
        Get feature importance from the Random Forest model.
        
        Returns:
            pd.DataFrame: Feature importance scores.
        """
        if self.model is None:
            raise ValueError("Model not trained. Please train the model first.")
        
        importance_df = pd.DataFrame({
            'Feature': self.feature_names,
            'Importance': self.model.feature_importances_
        }).sort_values('Importance', ascending=False)
        
        return importance_df


# Example usage function
def main():
    """Example usage of the DiabetesDetectionModel class."""
    
    # Initialize model
    model = DiabetesDetectionModel()
    
    # Load and preprocess data
    print("Loading data...")
    X, y = model.load_data('diabetes.csv')
    
    # Prepare data for training
    print("Preparing data...")
    X_train, X_test, y_train, y_test = model.prepare_data(X, y)
    
    # Train model
    print("Training model...")
    model.train(X_train, y_train)
    
    # Evaluate model
    print("Evaluating model...")
    metrics = model.evaluate(X_test, y_test)
    print("\nModel Metrics:")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall: {metrics['recall']:.4f}")
    print(f"F1-Score: {metrics['f1_score']:.4f}")
    
    # Save model
    print("\nSaving model...")
    model.save_model('diabetes_model.joblib')
    
    # Make predictions on new data
    print("\nMaking predictions...")
    sample_data = pd.DataFrame({
        'Pregnancies': [2],
        'Glucose': [120],
        'BloodPressure': [70],
        'SkinThickness': [20],
        'Insulin': [85],
        'BMI': [28.5],
        'DiabetesPedigreeFunction': [0.5],
        'Age': [35]
    })
    
    prediction = model.predict(sample_data)
    print(f"Prediction: {prediction}")


if __name__ == "__main__":
    main()
