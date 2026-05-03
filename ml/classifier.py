import os
import pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from ml.feature_extractor import FeatureExtractor

class MLClassifier:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.extractor = FeatureExtractor()
        
    def train(self, dataset_dir: str):
        """
        Trains the Random Forest classifier on the dataset.
        """
        print("Extracting features and building dataset...")
        df = self.extractor.build_dataset(dataset_dir)
        
        if df.empty:
            print("Dataset is empty. Add more pairs to tests directory.")
            return
            
        X = df[['ast_sim', 'cfg_sim', 'winnow_sim']]
        y = df['is_plagiarized']
        
        # Split but since dataset is tiny (10 rows), we just do a small split
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        print("Training Random Forest...")
        self.model.fit(X_train, y_train)
        
        preds = self.model.predict(X_test)
        acc = accuracy_score(y_test, preds)
        print(f"Accuracy on test set: {acc:.2f}")
        
        # Save model
        with open("ml/rf_model.pkl", "wb") as f:
            pickle.dump(self.model, f)
        print("Model saved to ml/rf_model.pkl")
        
    def predict(self, code1: str, code2: str) -> float:
        """
        Predicts the probability of plagiarism between two code snippets.
        """
        features = self.extractor.extract_features(code1, code2)
        if not features:
            return 0.0
            
        df = pd.DataFrame([features])
        X = df[['ast_sim', 'cfg_sim', 'winnow_sim']]
        
        # We need the model loaded
        if not hasattr(self.model, "classes_"):
            if os.path.exists("ml/rf_model.pkl"):
                with open("ml/rf_model.pkl", "rb") as f:
                    self.model = pickle.load(f)
            else:
                print("Model not trained.")
                return 0.0
                
        # Returns probability of class 1 (plagiarized)
        prob = self.model.predict_proba(X)[0][1]
        return prob

if __name__ == "__main__":
    clf = MLClassifier()
    clf.train("tests")
