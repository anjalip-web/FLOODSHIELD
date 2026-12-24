import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# 1. Load dataset
data_path = os.path.join('data', 'kottayam_flood_data.csv')
df = pd.read_csv(data_path)

# 2. Select input features and target label
features = ['rainfall_mm', 'elevation_m', 'slope_deg', 'river_distance_m']
X = df[features]
y = df['risk_level']

# 3. Split into training (80%) and testing (20%) sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 4. Initialize and train the Random Forest model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 5. Evaluate on the test set
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"Model Accuracy: {accuracy * 100:.2f}%\n")
print("Classification Report:")
print(classification_report(y_test, y_pred))
print("Confusion Matrix (rows=actual, cols=predicted):")
print(pd.DataFrame(
    confusion_matrix(y_test, y_pred, labels=model.classes_),
    index=[f"Actual {c}" for c in model.classes_],
    columns=[f"Pred {c}" for c in model.classes_],
))

# 6. Save the trained model using joblib
os.makedirs('models', exist_ok=True)
model_path = os.path.join('models', 'flood_risk_model.joblib')
joblib.dump(model, model_path)
print(f"\nSaved trained model to {model_path}")