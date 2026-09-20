"""
train_level_assessor.py - Train XGBoost model with SMOTE balancing
"""

import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from imblearn.over_sampling import SMOTE
import joblib
import os

# ============================================
# CONFIGURATION
# ============================================
DATA_PATH = r"C:\Users\hp\OneDrive\Desktop\python\.vscode\new\final_dataset.csv"
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

# ============================================
# LOAD DATA
# ============================================
print("Loading dataset...")
df = pd.read_csv(DATA_PATH)
print(f"Loaded {len(df)} rows, {len(df.columns)} columns")

# ============================================
# FEATURES
# ============================================
FEATURES = [
    "quiz_score", "quiz_score_std", "quiz_range", "score_trend",
    "active_days", "weekly_logins", "total_clicks", "avg_clicks_per_day",
    "has_activity", "days_taken", "time_ratio", "on_time",
    "engagement_score", "activity_x_score", "assessments_count",
    "on_time_high_score", "code_quality_score", "studied_credits",
    "num_of_prev_attempts", "phase_number", "age_encoded",
    "education_encoded", "gender_encoded", "disability_encoded"
]

available_features = [f for f in FEATURES if f in df.columns]
print(f"Using {len(available_features)} features: {available_features}")

# ============================================
# CREATE LABELS
# ============================================
if "label" not in df.columns:
    print("Creating labels from final_result and quiz_score...")
    def make_label(row):
        result = row.get("final_result", "")
        score = row.get("quiz_score", 0)
        if result == "Distinction" or (result == "Pass" and score >= 75):
            return 2  # excelling
        elif result in ["Fail", "Withdrawn"] or score < 50:
            return 0  # struggling
        else:
            return 1  # on_track
    df["label"] = df.apply(make_label, axis=1)

X = df[available_features]
y = df["label"]

print("\nOriginal class distribution:")
print(y.value_counts().sort_index())

# ============================================
# APPLY SMOTE TO BALANCE CLASSES
# ============================================
print("\nApplying SMOTE to balance classes...")

# الحل: نزود العينات لـ أعلى عدد موجود
# أكبر class عنده 10831 (class 1)
# هنزود الكل لنفس الرقم

target_count = 10831  # نفس عدد class 1

smote = SMOTE(sampling_strategy={0: target_count, 1: target_count, 2: target_count}, random_state=42)
X_resampled, y_resampled = smote.fit_resample(X, y)

print("\nAfter SMOTE class distribution:")
print(pd.Series(y_resampled).value_counts().sort_index())

# ============================================
# TRAIN/TEST SPLIT
# ============================================
X_train, X_test, y_train, y_test = train_test_split(
    X_resampled, y_resampled, test_size=0.2, stratify=y_resampled, random_state=42
)

# ============================================
# SCALE FEATURES
# ============================================
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ============================================
# TRAIN XGBOOST
# ============================================
print("\nTraining XGBoost model...")

model = XGBClassifier(
    n_estimators=400,
    max_depth=5,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="multi:softprob",
    num_class=3,
    random_state=42,
    eval_metric="mlogloss"
)

model.fit(X_train_scaled, y_train)

# ============================================
# EVALUATE
# ============================================
y_pred = model.predict(X_test_scaled)
accuracy = accuracy_score(y_test, y_pred)
print(f"\n✅ Model Accuracy: {accuracy*100:.2f}%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=["struggling", "on_track", "excelling"]))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# ============================================
# SAVE MODEL
# ============================================
joblib.dump(model, os.path.join(MODEL_DIR, "level_assessor.pkl"))
joblib.dump(scaler, os.path.join(MODEL_DIR, "level_scaler.pkl"))
joblib.dump(available_features, os.path.join(MODEL_DIR, "level_features.pkl"))

print(f"\n✅ Model saved to {MODEL_DIR}/")
print("   - level_assessor.pkl")
print("   - level_scaler.pkl")
print("   - level_features.pkl")

# ============================================
# FEATURE IMPORTANCE
# ============================================
importance = pd.DataFrame({
    "feature": available_features,
    "importance": model.feature_importances_
}).sort_values("importance", ascending=False)

print("\n📊 Feature Importance (Top 10):")
for _, row in importance.head(10).iterrows():
    print(f"   {row['feature']:<25}: {row['importance']:.4f}")