import joblib
from sklearn.datasets import make_classification
from sklearn.ensemble import HistGradientBoostingClassifier

X, y = make_classification(
    n_samples=2000,
    n_features=6,
    n_informative=4,
    random_state=42,
)
model = HistGradientBoostingClassifier(max_depth=4, max_iter=50, random_state=42)
model.fit(X, y)
joblib.dump(model, "model.joblib")
print("Model trained and saved to model.joblib")
