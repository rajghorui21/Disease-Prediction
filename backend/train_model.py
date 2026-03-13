import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
import pickle
import os

def create_mock_data(n_samples=5000):
    np.random.seed(42)
    
    # Generate realistic features based on known epidemiological factors
    age = np.random.normal(loc=55, scale=15, size=n_samples)
    age = np.clip(age, 18, 90) # Keep within realistic bounds
    
    bmi = np.random.normal(loc=26, scale=5, size=n_samples)
    bmi = np.clip(bmi, 15, 60)
    
    # Menopause largely depends on age (usually around 50+)
    menopause = np.where(age > 50, 1, 0)
    # Add some early menopause or late pre-menopause noise
    noise_idx = np.random.choice(n_samples, size=int(n_samples*0.1), replace=False)
    menopause[noise_idx] = 1 - menopause[noise_idx]
    
    # Family history / Genetic mutations (BRCA1/2) - Rare but significant
    family_history = np.random.choice([0, 1], p=[0.85, 0.15], size=n_samples)
    
    # Endometriosis history - Risk factor
    endometriosis = np.random.choice([0, 1], p=[0.9, 0.1], size=n_samples)
    
    # Protective Factors
    # Oral contraceptive use (years) - Protective factor
    oc_years = np.random.exponential(scale=3, size=n_samples)
    oc_years = np.clip(np.round(oc_years), 0, 15)
    
    # NEW CLINICAL FEATURES
    # Age of Menarche - Early menarche (<12) increases risk due to more ovulations
    age_menarche = np.random.normal(loc=12.5, scale=1.5, size=n_samples)
    age_menarche = np.clip(np.round(age_menarche), 8, 18)
    
    # Parity (Number of pregnancies/births) - Protective factor
    pregnancies = np.random.poisson(lam=1.5, size=n_samples)
    pregnancies = np.clip(pregnancies, 0, 10)
    
    # Occupational / Endocrine Disruptor Exposure (e.g. Asbestos, Talc, Pesticides) - Risk factor
    t_exposure = np.random.choice([0, 1], p=[0.8, 0.2], size=n_samples) # 20% exposed
    
    # Base risk score calculation (hidden continuous variable)
    base_risk = (
        ((age - 18) / 72) * 2.0 +             # Age is a major risk factor
        (family_history * 3.5) +              # Genetics is huge
        (endometriosis * 1.5) +               # Endometriosis increases risk
        (menopause * 0.8) +                   # Post-menopausal
        ((bmi - 25) / 35) * 0.5 +             # Higher BMI slight increase
        (t_exposure * 1.2) -                  # Exposure increases risk
        (oc_years * 0.2) -                    # OC use decreases risk
        (pregnancies * 0.4) -                 # Parity decreases risk
        ((age_menarche - 12) * -0.3)          # Early menarche increases risk
    )
    
    # Add random biological variation
    base_risk += np.random.normal(0, 1.0, size=n_samples)
    
    # Determine actual disease state based on risk threshold
    # Making the dataset imbalanced as ovarian cancer is relatively rare in general population
    # Top 10% risk get the disease here to ensure we have enough positive samples to train on
    disease_status = (base_risk > np.percentile(base_risk, 90)).astype(int)
    
    # Biomarkers (CA-125 and HE4) are heavily influenced by actual disease state
    # But they can be false positive (high in healthy) or false negative (low in sick)
    
    ca125_healthy = np.random.lognormal(mean=2.5, sigma=0.5, size=n_samples) # Normal mostly < 35
    ca125_cancer = np.random.lognormal(mean=4.5, sigma=1.0, size=n_samples)  # Elevated
    ca125 = np.where(disease_status == 1, ca125_cancer, ca125_healthy)
    ca125 += endometriosis * np.random.normal(15, 5, size=n_samples) # Endometriosis raises CA125 falsely
    ca125 += (age > 50) * np.random.normal(5, 2, size=n_samples) # Age slightly raises baseline
    ca125 = np.clip(ca125, 1.0, 5000.0)
    
    he4_healthy = np.random.lognormal(mean=3.5, sigma=0.3, size=n_samples) # Normal < 140 mostly
    he4_cancer = np.random.lognormal(mean=5.5, sigma=0.8, size=n_samples)  # Elevated
    he4 = np.where(disease_status == 1, he4_cancer, he4_healthy)
    he4 += (age > 50) * np.random.normal(10, 5, size=n_samples) # HE4 is more sensitive to age
    he4 = np.clip(he4, 10.0, 2000.0)
    
    df = pd.DataFrame({
        'Age': age.round(),
        'BMI': bmi.round(1),
        'Age_of_Menarche': age_menarche,
        'Pregnancies': pregnancies,
        'Menopause': menopause,
        'Family_History': family_history,
        'Endometriosis': endometriosis,
        'OC_Years': oc_years,
        'Toxic_Exposure': t_exposure,
        'CA125_Level': ca125.round(1),
        'HE4_Level': he4.round(1),
        'Diagnosis': disease_status
    })
    
    return df

def train_and_save_model():
    print("Generating comprehensive realistic clinical synthetic data...")
    df = create_mock_data(n_samples=10000)
    
    # Save the synthetic dataset for review
    dataset_path = os.path.join(os.path.dirname(__file__), 'ovarian_cancer_dataset_synthetic.csv')
    df.to_csv(dataset_path, index=False)
    print(f"Saved generated dataset to {dataset_path}")
    
    X = df.drop('Diagnosis', axis=1)
    y = df['Diagnosis']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Scale continuous features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    print("Training improved Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=200, 
        max_depth=10,
        random_state=42, 
        class_weight='balanced'
    )
    model.fit(X_train_scaled, y_train)
    
    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1]
    
    print(f"Model Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print(f"ROC AUC Score: {roc_auc_score(y_test, y_prob):.4f}")
    print("\nClassification Report:\n", classification_report(y_test, y_pred))
    
    # Save the model and scaler together
    model_data = {
        'model': model,
        'scaler': scaler,
        'features': X.columns.tolist()
    }
    
    model_path = os.path.join(os.path.dirname(__file__), 'model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model_data, f)
    
    print(f"Model and Scaler saved to {model_path}")

if __name__ == "__main__":
    train_and_save_model()
