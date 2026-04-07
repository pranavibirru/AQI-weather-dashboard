import numpy as np
from sklearn.linear_model import LinearRegression
import joblib

np.random.seed(42)
aod = np.random.uniform(0.1, 1.0, 200)
humidity = np.random.uniform(30, 95, 200)
wind = np.random.uniform(1, 25, 200)

aqi = 20 + (aod * 200)
aqi += np.where(wind < 5, 30, 0)
aqi += np.where(humidity > 80, 20, 0)

X = np.column_stack((aod, humidity, wind))
y = aqi

model = LinearRegression()
model.fit(X, y)

joblib.dump(model, "aqi_model.pkl")

print("Model trained and saved as aqi_model.pkl")
