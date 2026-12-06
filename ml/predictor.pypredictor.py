import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score, accuracy_score

# Namuna sifatida tarixiy transport ma'lumotlari
data = pd.DataFrame({
    "hour": [7, 8, 9, 12, 14, 17, 18, 19, 21, 22],
    "is_weekend": [0, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    "distance_km": [14.5, 14.5, 18.2, 14.5, 18.2, 14.5, 18.2, 14.5, 18.2, 14.5],
    "passenger_count": [45, 78, 82, 35, 30, 85, 90, 65, 25, 18],
    "congestion": ["normal", "congested", "congested", "free", "free", "congested", "congested", "normal", "free", "free"]
})

X = data[["hour", "is_weekend", "distance_km"]]

# 1. REGRESSIYA: Yo'lovchilar sonini bashorat qilish
y_reg = data["passenger_count"]
X_train, X_test, y_train, y_test = train_test_split(X, y_reg, test_size=0.2, random_state=42)

reg_model = LinearRegression()
reg_model.fit(X_train, y_train)
reg_preds = reg_model.predict(X_test)
print("Regressiya MAE:", round(mean_absolute_error(y_test, reg_preds), 2))

# 2. KLASSIFIKATSIYA: Tirbandlik darajasini aniqlash (free / normal / congested)
y_clf = data["congestion"]
X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(X, y_clf, test_size=0.2, random_state=42)

clf_model = RandomForestClassifier(n_estimators=50, random_state=42)
clf_model.fit(X_train_c, y_train_c)
clf_preds = clf_model.predict(X_test_c)
print("Klassifikatsiya Accuracy:", accuracy_score(y_test_c, clf_preds))

def predict_trip(hour: int, is_weekend: int, distance_km: float):
    sample = pd.DataFrame([[hour, is_weekend, distance_km]], columns=["hour", "is_weekend", "distance_km"])
    expected_passengers = int(reg_model.predict(sample)[0])
    congestion_status = clf_model.predict(sample)[0]
    return {
        "predicted_passengers": max(0, expected_passengers),
        "predicted_congestion": congestion_status
    }

if __name__ == "__main__":
    print("Test bashorat (soat 18:00, ish kuni):", predict_trip(18, 0, 14.5))
