
import os
import pickle
import numpy as np
from typing import List, Tuple, Optional
import joblib

from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, f1_score

class TransactionClassifier:
    
    def __init__(self, 
                 embedding_model_name: str = 'sentence-transformers/all-MiniLM-L6-v2',
                 model_dir: str = './models',
                 classifier_type: str = 'logistic_regression'):
        self.embedding_model_name = embedding_model_name
        self.model_dir = model_dir
        self.classifier_type = classifier_type
        
        self.embedding_model = None
        self.classifier = None
        self.label_encoder = None
        self.embeddings_cache = {}
        
        os.makedirs(self.model_dir, exist_ok=True)
    
    def _create_classifier(self, classifier_type: str = 'logistic_regression', random_state: int = 42):
        print(f"\n🤖 Training {classifier_type} classifier...")
        
        if classifier_type == 'logistic_regression':
            from sklearn.linear_model import LogisticRegression
            return LogisticRegression(
                max_iter=1000,
                multi_class='multinomial',
                solver='lbfgs',
                class_weight='balanced',
                random_state=random_state,
                verbose=0
            )
        
        elif classifier_type == 'xgboost':
            try:
                from xgboost import XGBClassifier
                return XGBClassifier(
                    n_estimators=200,
                    max_depth=6,
                    learning_rate=0.1,
                    objective='multi:softprob',
                    random_state=random_state,
                    n_jobs=-1,
                    eval_metric='mlogloss'
                )
            except ImportError:
                print("⚠️  XGBoost not installed. Install with: pip install xgboost")
                print("   Falling back to Logistic Regression...")
                from sklearn.linear_model import LogisticRegression
                return LogisticRegression(
                    max_iter=1000,
                    multi_class='multinomial',
                    solver='lbfgs',
                    class_weight='balanced',
                    random_state=random_state,
                    verbose=0
                )
        
        elif classifier_type == 'neural_network':
            from sklearn.neural_network import MLPClassifier
            return MLPClassifier(
                hidden_layer_sizes=(256, 128),
                activation='relu',
                solver='adam',
                max_iter=500,
                random_state=random_state,
                early_stopping=True,
                validation_fraction=0.1,
                verbose=False
            )
        
        else:
            raise ValueError(f"Unknown classifier type: {classifier_type}. "
                           f"Choose from: logistic_regression, xgboost, neural_network")
    
    def load_embedding_model(self):
        if self.embedding_model is None:
            print(f"Loading embedding model: {self.embedding_model_name}")
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
            print("✅ Embedding model loaded successfully")
    
    def generate_embeddings(self, texts: List[str], 
                          use_cache: bool = True,
                          show_progress: bool = True) -> np.ndarray:
        if self.embedding_model is None:
            self.load_embedding_model()
        
        embeddings_dict = {}
        texts_to_encode = []
        text_indices = []
        
        for idx, text in enumerate(texts):
            if use_cache and text in self.embeddings_cache:
                embeddings_dict[idx] = self.embeddings_cache[text]
            else:
                texts_to_encode.append(text)
                text_indices.append(idx)
        
        if texts_to_encode:
            print(f"  Encoding {len(texts_to_encode)} new texts (batch processing)...")
            new_embeddings = self.embedding_model.encode(
                texts_to_encode,
                show_progress_bar=show_progress,
                batch_size=32
            )
            
            for idx, text_idx in enumerate(text_indices):
                embedding = new_embeddings[idx]
                embeddings_dict[text_idx] = embedding
                
                if use_cache:
                    self.embeddings_cache[texts[text_idx]] = embedding
        
        embeddings = [embeddings_dict[i] for i in range(len(texts))]
        
        return np.array(embeddings)
    
    def train(self, 
              texts: List[str], 
              labels: List[str],
              test_size: float = 0.2,
              random_state: int = 42) -> dict:
        from sklearn.model_selection import train_test_split
        
        print("\n🚀 Starting model training...")
        
        print("\n📊 Generating embeddings...")
        X = self.generate_embeddings(texts, use_cache=True, show_progress=True)
        print(f"✅ Generated embeddings: {X.shape}")
        
        print("\n🏷️  Encoding labels...")
        self.label_encoder = LabelEncoder()
        y = self.label_encoder.fit_transform(labels)
        print(f"✅ Encoded {len(self.label_encoder.classes_)} unique categories")
        print(f"Categories: {', '.join(self.label_encoder.classes_)}")
        
        print(f"\n✂️  Splitting data (test_size={test_size})...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        print(f"Train set: {X_train.shape[0]} samples")
        print(f"Test set:  {X_test.shape[0]} samples")
        
        print("\n⚖️  Balancing classes with SMOTE...")
        try:
            from imblearn.over_sampling import SMOTE
            smote = SMOTE(random_state=random_state, k_neighbors=3)
            X_train, y_train = smote.fit_resample(X_train, y_train)
            print(f"✅ Balanced training set: {X_train.shape[0]} samples")
        except ImportError:
            print("⚠️  SMOTE not available (install imbalanced-learn), continuing without oversampling")
        except ValueError as e:
            print(f"⚠️  SMOTE failed ({e}), continuing without oversampling")
        
        self.classifier = self._create_classifier(classifier_type='logistic_regression', 
                                                  random_state=random_state)
        self.classifier.fit(X_train, y_train)
        print("✅ Classifier trained successfully")
        
        print("\n📈 Evaluating model...")
        y_pred = self.classifier.predict(X_test)
        
        train_score = self.classifier.score(X_train, y_train)
        test_score = self.classifier.score(X_test, y_test)
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        print(f"\n✅ Training Accuracy:   {train_score:.4f}")
        print(f"✅ Test Accuracy:       {test_score:.4f}")
        print(f"✅ Weighted F1 Score:   {f1:.4f}")
        
        print("\n📊 Classification Report:")
        print(classification_report(
            y_test, y_pred, 
            target_names=self.label_encoder.classes_,
            zero_division=0
        ))
        
        cm = confusion_matrix(y_test, y_pred)
        
        return {
            'train_accuracy': train_score,
            'test_accuracy': test_score,
            'f1_score': f1,
            'confusion_matrix': cm,
            'classification_report': classification_report(
                y_test, y_pred, 
                target_names=self.label_encoder.classes_,
                output_dict=True,
                zero_division=0
            ),
            'X_test': X_test,
            'y_test': y_test,
            'y_pred': y_pred,
        }
    
    def predict(self, texts: List[str]) -> Tuple[np.ndarray, np.ndarray]:
        if self.classifier is None or self.label_encoder is None:
            raise ValueError("Model not trained. Call train() first or load() a trained model.")
        
        X = self.generate_embeddings(texts, use_cache=True, show_progress=False)
        
        y_pred = self.classifier.predict(X)
        y_proba = self.classifier.predict_proba(X)
        
        predicted_labels = self.label_encoder.inverse_transform(y_pred)
        
        confidence_scores = np.max(y_proba, axis=1)
        
        return predicted_labels, confidence_scores
    
    def predict_single(self, text: str) -> Tuple[str, float, dict]:
        predicted_labels, confidence_scores = self.predict([text])
        
        X = self.generate_embeddings([text], use_cache=True, show_progress=False)
        y_proba = self.classifier.predict_proba(X)[0]
        
        all_probs = {
            label: float(prob) 
            for label, prob in zip(self.label_encoder.classes_, y_proba)
        }
        
        return predicted_labels[0], float(confidence_scores[0]), all_probs
    
    def save(self, classifier_path: Optional[str] = None,
             label_encoder_path: Optional[str] = None,
             embeddings_cache_path: Optional[str] = None):
        if classifier_path is None:
            classifier_path = os.path.join(self.model_dir, 'classifier.pkl')
        
        if label_encoder_path is None:
            label_encoder_path = os.path.join(self.model_dir, 'label_encoder.pkl')
        
        if embeddings_cache_path is None:
            embeddings_cache_path = os.path.join(self.model_dir, 'embeddings_cache.pkl')
        
        joblib.dump(self.classifier, classifier_path)
        print(f"✅ Saved classifier to: {classifier_path}")
        
        joblib.dump(self.label_encoder, label_encoder_path)
        print(f"✅ Saved label encoder to: {label_encoder_path}")
        
        with open(embeddings_cache_path, 'wb') as f:
            pickle.dump(self.embeddings_cache, f)
        print(f"✅ Saved embeddings cache to: {embeddings_cache_path}")
    
    def load(self, classifier_path: Optional[str] = None,
             label_encoder_path: Optional[str] = None,
             embeddings_cache_path: Optional[str] = None):
        if classifier_path is None:
            classifier_path = os.path.join(self.model_dir, 'classifier.pkl')
        
        if label_encoder_path is None:
            label_encoder_path = os.path.join(self.model_dir, 'label_encoder.pkl')
        
        if embeddings_cache_path is None:
            embeddings_cache_path = os.path.join(self.model_dir, 'embeddings_cache.pkl')
        
        self.load_embedding_model()
        
        self.classifier = joblib.load(classifier_path)
        print(f"✅ Loaded classifier from: {classifier_path}")
        
        self.label_encoder = joblib.load(label_encoder_path)
        print(f"✅ Loaded label encoder from: {label_encoder_path}")
        
        if os.path.exists(embeddings_cache_path):
            with open(embeddings_cache_path, 'rb') as f:
                self.embeddings_cache = pickle.load(f)
            print(f"✅ Loaded embeddings cache from: {embeddings_cache_path}")
        else:
            print("⚠️  Embeddings cache not found. Starting with empty cache.")
            self.embeddings_cache = {}

if __name__ == "__main__":
    print("Testing Transaction Classifier:\n")
    
    texts = [
        "starbucks coffee shop",
        "amazon online shopping",
        "uber ride",
        "zomato food delivery",
        "dmrt groceries",
    ]
    
    labels = [
        "Dining",
        "Shopping",
        "Travel",
        "Dining",
        "Groceries",
    ]
    
    classifier = TransactionClassifier()
    metrics = classifier.train(texts, labels, test_size=0.2)
    
    test_text = "cafe coffee day purchase"
    pred_label, confidence, all_probs = classifier.predict_single(test_text)
    
    print(f"\n\nTest Prediction:")
    print(f"Text: {test_text}")
    print(f"Predicted: {pred_label}")
    print(f"Confidence: {confidence:.4f}")
    print(f"All probabilities: {all_probs}")
