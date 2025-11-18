"""
Script to train and save the diabetes detection model.
Run this once to generate the saved model files for use in production.
"""

from diabetes_model import DiabetesDetectionModel
import os


def train_and_save_model():
    """Train the model and save it along with the scaler."""
    
    print("=" * 60)
    print("DIABETES DETECTION MODEL - TRAINING SCRIPT")
    print("=" * 60)
    
    # Check if diabetes.csv exists
    if not os.path.exists('diabetes.csv'):
        print("ERROR: diabetes.csv not found in current directory!")
        return False
    
    try:
        # Initialize model
        model = DiabetesDetectionModel()
        
        # Step 1: Load data
        print("\n[1/5] Loading and preprocessing data...")
        X, y = model.load_data('diabetes.csv')
        print(f"    ✓ Data loaded: {X.shape[0]} samples, {X.shape[1]} features")
        
        # Step 2: Prepare data
        print("\n[2/5] Preparing training and test sets...")
        X_train, X_test, y_train, y_test = model.prepare_data(X, y)
        print(f"    ✓ Training set: {X_train.shape[0]} samples")
        print(f"    ✓ Test set: {X_test.shape[0]} samples")
        
        # Step 3: Train model
        print("\n[3/5] Training Random Forest model...")
        model.train(X_train, y_train)
        print("    ✓ Model trained successfully!")
        
        # Step 4: Evaluate model
        print("\n[4/5] Evaluating model performance...")
        metrics = model.evaluate(X_test, y_test)
        print(f"    ✓ Accuracy:  {metrics['accuracy']:.4f}")
        print(f"    ✓ Precision: {metrics['precision']:.4f}")
        print(f"    ✓ Recall:    {metrics['recall']:.4f}")
        print(f"    ✓ F1-Score:  {metrics['f1_score']:.4f}")
        print(f"    ✓ Confusion Matrix: {metrics['confusion_matrix']}")
        
        # Step 5: Save model
        print("\n[5/5] Saving model and scaler...")
        model.save_model('diabetes_model.joblib')
        print("    ✓ Model saved to 'diabetes_model.joblib'")
        print("    ✓ Scaler saved to 'diabetes_model_scaler.joblib'")
        
        print("\n" + "=" * 60)
        print("✓ MODEL TRAINING COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("\nYou can now use the model for predictions by:")
        print("  1. Loading it directly in Python:")
        print("     model = DiabetesDetectionModel('diabetes_model.joblib')")
        print("  2. Using the Flask/FastAPI server for web integration")
        print("\n" + "=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return False


if __name__ == "__main__":
    success = train_and_save_model()
    exit(0 if success else 1)
