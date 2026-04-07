"""
models/win_probability.py
--------------------------
Logistic Regression model for IPL in-match win probability.
Features engineered from ball-by-ball state at each over.

To train on real data:
  from models.win_probability import WinProbabilityModel
  model = WinProbabilityModel()
  model.train(deliveries_df, matches_df)
  prob = model.predict(target, current_score, wickets, overs_done)
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import streamlit as st


class WinProbabilityModel:
    def __init__(self):
        self.model = LogisticRegression(max_iter=1000, C=1.0, solver="lbfgs")
        self.scaler = StandardScaler()
        self.is_trained = False
        self.accuracy = None

    def _build_features(self, target, current_score, wickets, overs_done, 
                         run_rate_first_inn=None):
        """
        Feature vector for 2nd innings win probability:
          - runs_required
          - balls_remaining
          - wickets_in_hand
          - required_run_rate
          - current_run_rate
          - rrr_vs_crr (pressure index)
          - wickets_fallen_ratio
          - over_phase (powerplay / middle / death)
          - proportion_target_achieved
        """
        balls_remaining = max(1, (20 - overs_done) * 6)
        runs_required = max(0, target - current_score)
        rrr = (runs_required / balls_remaining) * 6
        crr = (current_score / max(overs_done * 6, 1)) * 6 if overs_done > 0 else 0
        rrr_vs_crr = rrr - crr
        wickets_in_hand = 10 - wickets
        
        phase = 0 if overs_done <= 6 else (1 if overs_done <= 15 else 2)
        prop_achieved = current_score / max(target, 1)
        
        return np.array([[
            runs_required,
            balls_remaining,
            wickets_in_hand,
            rrr,
            crr,
            rrr_vs_crr,
            wickets / 10,
            phase,
            prop_achieved
        ]])

    def _generate_training_data(self, n_games=5000):
        """Simulate match states for training when real data isn't available."""
        np.random.seed(42)
        X, y = [], []
        
        for _ in range(n_games):
            target = np.random.randint(120, 225)
            first_inn_rr = target / 20
            
            # Simulate over-by-over 2nd innings
            score = 0
            wickets = 0
            
            for over in range(20):
                if wickets >= 10:
                    break
                
                # Determine if batting team is "winning" at this point
                # Simplified: if on track to chase or ahead, label = 1
                balls_done = over * 6
                balls_left = (20 - over) * 6
                runs_needed = target - score
                
                if balls_left == 0:
                    won = 1 if score >= target else 0
                else:
                    # Logistic-style ground truth
                    rrr = (runs_needed / balls_left) * 6
                    crr = (score / max(balls_done, 1)) * 6
                    pressure = rrr - crr
                    wickets_factor = (10 - wickets) / 10
                    log_odds = -0.8 * pressure + 1.2 * wickets_factor - 0.05 * over
                    prob_win = 1 / (1 + np.exp(-log_odds))
                    won = int(np.random.rand() < prob_win)
                
                feats = self._build_features(target, score, wickets, over, first_inn_rr)
                X.append(feats[0])
                y.append(won)
                
                # Advance the over
                over_runs = np.random.randint(4, 16) if wickets < 8 else np.random.randint(2, 10)
                over_wkts = np.random.choice([0, 0, 0, 1, 2], p=[0.65, 0.15, 0.1, 0.07, 0.03])
                score += over_runs
                wickets = min(10, wickets + over_wkts)
        
        return np.array(X), np.array(y)

    @st.cache_resource
    def train(_self):
        X, y = _self._generate_training_data(n_games=8000)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        X_train_s = _self.scaler.fit_transform(X_train)
        X_test_s = _self.scaler.transform(X_test)
        
        _self.model.fit(X_train_s, y_train)
        preds = _self.model.predict(X_test_s)
        _self.accuracy = accuracy_score(y_test, preds)
        _self.is_trained = True
        return _self

    def predict_proba(self, target, current_score, wickets, overs_done):
        """Returns (batting_team_win_prob, bowling_team_win_prob) as percentages."""
        if not self.is_trained:
            self.train()
        
        feats = self._build_features(target, current_score, wickets, overs_done)
        feats_s = self.scaler.transform(feats)
        proba = self.model.predict_proba(feats_s)[0]
        
        # Class 1 = batting team wins
        win_prob = proba[1] * 100
        return round(win_prob, 1), round(100 - win_prob, 1)

    def simulate_chase(self, target, run_rate_profile="average"):
        """
        Simulate a full innings over-by-over and return probability timeline.
        run_rate_profile: 'aggressive', 'average', 'defensive'
        """
        if not self.is_trained:
            self.train()
        
        profiles = {
            "aggressive":  {"run_per_over": 9.5, "wkt_per_over": 0.35},
            "average":     {"run_per_over": 8.0, "wkt_per_over": 0.30},
            "defensive":   {"run_per_over": 7.0, "wkt_per_over": 0.20},
        }
        p = profiles[run_rate_profile]
        
        timeline = []
        score = 0
        wickets = 0
        
        for over in range(21):
            wp_bat, wp_bowl = self.predict_proba(target, score, wickets, over)
            timeline.append({
                "over": over,
                "score": score,
                "wickets": wickets,
                "batting_win_prob": wp_bat,
                "bowling_win_prob": wp_bowl,
                "runs_required": max(0, target - score),
            })
            
            if over < 20:
                score += int(np.random.normal(p["run_per_over"], 2))
                score = max(0, score)
                wkt = 1 if np.random.rand() < p["wkt_per_over"] else 0
                wickets = min(10, wickets + wkt)
                if wickets >= 10 or score >= target:
                    break
        
        return pd.DataFrame(timeline)


@st.cache_resource
def get_trained_model():
    m = WinProbabilityModel()
    m.train()
    return m
