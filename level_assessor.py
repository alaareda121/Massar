"""
level_assessor.py - Loads trained XGBoost model, assesses progress per phase.
Provides per-session scoring, trend tracking, and smart recommendations.
"""

import joblib
import os
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")


LABEL_NAMES = {0: "struggling", 1: "on_track", 2: "excelling"}


class LevelAssessor:
    """
    Loads the saved XGBoost model (level_assessor.pkl) and uses it to:
    - Predict student level after each phase (struggling / on_track / excelling)
    - Track per-session performance history
    - Generate actionable recommendations
    """

    def __init__(self, model_dir="models"):
        self.model_dir     = model_dir
        self.model         = None
        self.scaler        = None
        self.features      = None
        self.phase_history = {}   # {phase_id: [{"code_score":…,"quiz_score":…,…}]}
        self._load_model()

    # ── Model Loading ────────────────────────────────────────────────────────

    def _load_model(self) -> bool:
        model_path    = os.path.join(self.model_dir, "level_assessor.pkl")
        scaler_path   = os.path.join(self.model_dir, "level_scaler.pkl")
        features_path = os.path.join(self.model_dir, "level_features.pkl")

        if not (os.path.exists(model_path) and os.path.exists(scaler_path)):
            print("⚠️  Level Assessor: model files not found. Run train_level_assessor.py first.")
            return False

        try:
            self.model    = joblib.load(model_path)
            self.scaler   = joblib.load(scaler_path)
            self.features = joblib.load(features_path)
            print("✅ Level Assessor model loaded successfully")
            return True
        except Exception as e:
            print(f"❌ Error loading Level Assessor: {e}")
            return False

    def is_model_available(self) -> bool:
        return self.model is not None

    # ── Core Assessment ──────────────────────────────────────────────────────

    def assess_phase(self, user_data: dict, phase_id: int, phase_skill: str) -> dict:
        """
        Full phase assessment.
        user_data must include at minimum:
          code_quality_score, quiz_score, num_of_prev_attempts, phase_number
        Returns assessment dict with prediction, confidence, label, recommendations, trend.
        """
        code_score  = float(user_data.get("code_quality_score", 0))
        quiz_score  = float(user_data.get("quiz_score", 0))
        attempts    = int(user_data.get("num_of_prev_attempts", 0))

        # Store history
        if phase_id not in self.phase_history:
            self.phase_history[phase_id] = []
        self.phase_history[phase_id].append({
            "code_score": code_score,
            "quiz_score": quiz_score,
            "attempts":   attempts,
            "timestamp":  pd.Timestamp.now(),
        })

        trend = self._calculate_trend(phase_id)

        result = {
            "phase_id":       phase_id,
            "phase_skill":    phase_skill,
            "code_score":     code_score,
            "quiz_score":     quiz_score,
            "attempts":       attempts,
            "trend":          trend,
            "prediction":     1,        # default on_track
            "level_label":    "on_track",
            "confidence":     0.0,
            "probabilities":  {"struggling": 0.0, "on_track": 1.0, "excelling": 0.0},
            "recommendations": [],
            "model_used":     False,
        }

        if self.model is not None and self.scaler is not None:
            try:
                features_dict = self._prepare_features(user_data)
                df = pd.DataFrame([features_dict])
                for f in self.features:
                    if f not in df.columns:
                        df[f] = 0
                df = df[self.features]

                scaled      = self.scaler.transform(df)
                prediction  = int(self.model.predict(scaled)[0])
                proba       = self.model.predict_proba(scaled)[0]
                confidence  = float(max(proba))

                result.update({
                    "prediction":    prediction,
                    "level_label":   LABEL_NAMES[prediction],
                    "confidence":    confidence,
                    "probabilities": {
                        "struggling": float(proba[0]),
                        "on_track":   float(proba[1]),
                        "excelling":  float(proba[2]),
                    },
                    "model_used": True,
                })
            except Exception as e:
                print(f"Prediction error: {e}")

        result["recommendations"] = self._generate_recommendations(
            result["prediction"], code_score, quiz_score, attempts, phase_skill, trend
        )
        return result

    # ── Recommendations ──────────────────────────────────────────────────────

    def _generate_recommendations(self, prediction, code_score, quiz_score, attempts, skill, trend):
        recs = []

        if prediction == 2:  # excelling
            recs.append(f"🎉 Excellent work on **{skill}**! You've mastered this phase.")
            recs.append("💡 Challenge yourself with advanced exercises or open-source contributions.")
            if trend == "improving":
                recs.append("📈 Your scores are consistently improving — keep the momentum!")

        elif prediction == 1:  # on_track
            recs.append(f"✅ Good progress on **{skill}**. Keep it up!")
            if code_score < 70:
                recs.append("🔧 Improve code quality: add comments, break into smaller functions, handle edge cases.")
            if quiz_score < 70:
                recs.append("📚 Quiz score needs work. Re-read the core concepts and try explaining them in your own words.")
            if trend == "declining":
                recs.append("⚠️ Your last attempt scored lower. Take a break and review before continuing.")

        else:  # struggling
            recs.append(f"🔴 Having difficulty with **{skill}** — this is completely normal!")
            if quiz_score < 50:
                recs.append("📖 Start by rewatching the tutorial video, focusing on the examples.")
            if code_score < 50:
                if attempts == 1:
                    recs.append("🛠️ Break the problem into smaller steps. Test each step separately.")
                elif attempts == 2:
                    recs.append("🔄 Try a completely different approach or look at similar examples on GitHub.")
                else:
                    recs.append("👥 Consider asking for help on StackOverflow or Discord communities.")
            recs.append(f"💪 Focus on just one concept at a time for **{skill}**.")

        # Trend insight
        if trend == "improving" and prediction != 2:
            recs.append("📈 You're showing improvement across attempts — keep practicing!")

        return recs

    # ── Utilities ────────────────────────────────────────────────────────────

    def _calculate_trend(self, phase_id: int) -> str:
        history = self.phase_history.get(phase_id, [])
        if len(history) < 2:
            return "stable"
        scores = [h["code_score"] for h in history[-3:]]
        if scores[-1] > scores[0] + 5:
            return "improving"
        if scores[-1] < scores[0] - 5:
            return "declining"
        return "stable"

    def get_progress_summary(self) -> dict:
        """Returns score history suitable for a dashboard line chart."""
        score_history = []
        for phase_id, attempts in self.phase_history.items():
            if attempts:
                last = attempts[-1]
                score_history.append({
                    "phase":      phase_id,
                    "code_score": last.get("code_score", 0),
                    "quiz_score": last.get("quiz_score", 0),
                })
        return {
            "phases_tracked": len(self.phase_history),
            "score_history":  score_history,
        }

    def _prepare_features(self, user_data: dict) -> dict:
        return {
            "quiz_score":          user_data.get("quiz_score", 70),
            "quiz_score_std":      user_data.get("quiz_score_std", 8),
            "quiz_range":          user_data.get("quiz_range", 20),
            "score_trend":         user_data.get("score_trend", 2),
            "active_days":         user_data.get("active_days", 30),
            "weekly_logins":       user_data.get("weekly_logins", 3),
            "total_clicks":        user_data.get("total_clicks", 500),
            "avg_clicks_per_day":  user_data.get("avg_clicks_per_day", 15),
            "has_activity":        user_data.get("has_activity", 1),
            "days_taken":          user_data.get("days_taken", 40),
            "time_ratio":          user_data.get("time_ratio", 0.3),
            "on_time":             user_data.get("on_time", 1),
            "engagement_score":    user_data.get("engagement_score", 50),
            "activity_x_score":    user_data.get("activity_x_score", 60),
            "assessments_count":   user_data.get("assessments_count", 5),
            "on_time_high_score":  user_data.get("on_time_high_score", 0),
            "code_quality_score":  user_data.get("code_quality_score", 65),
            "studied_credits":     user_data.get("studied_credits", 60),
            "num_of_prev_attempts":user_data.get("num_of_prev_attempts", 0),
            "phase_number":        user_data.get("phase_number", 1),
            "age_encoded":         user_data.get("age_encoded", 0),
            "education_encoded":   user_data.get("education_encoded", 2),
            "gender_encoded":      user_data.get("gender_encoded", 1),
            "disability_encoded":  user_data.get("disability_encoded", 0),
        }