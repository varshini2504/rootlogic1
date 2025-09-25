import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import joblib

# Create sample data
np.random.seed(42)
n_samples = 1000

# Generate features
N = np.random.normal(100, 50, n_samples)  # Nitrogen content
P = np.random.normal(50, 25, n_samples)   # Phosphorus content
K = np.random.normal(75, 25, n_samples)   # Potassium content
temperature = np.random.normal(25, 5, n_samples)
humidity = np.random.normal(70, 10, n_samples)
ph = np.random.normal(6.5, 1, n_samples)
rainfall = np.random.normal(1000, 200, n_samples)

# Create target variable (simplified for example)
crops = ['rice', 'wheat', 'corn', 'cotton', 'sugarcane']
y = np.random.choice(crops, n_samples)

# Create feature matrix
X = np.column_stack([N, P, K, temperature, humidity, ph, rainfall])

# Split the data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale the features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Create and train the model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train_scaled, y_train)

# Save the model and scaler
joblib.dump(model, 'crop_recommendation_model.pkl')
joblib.dump(scaler, 'scaler.pkl')

# Print accuracy score
print(f"Model accuracy: {model.score(X_test_scaled, y_test):.2f}")
