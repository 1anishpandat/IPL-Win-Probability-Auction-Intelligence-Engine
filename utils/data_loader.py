"""
utils/data_loader.py
--------------------
Generates realistic synthetic IPL ball-by-ball and auction data.
Replace generate_*() with pd.read_csv() calls once you have real Kaggle datasets:
  - matches.csv         (Kaggle: IPL Complete Dataset 2008-2020)
  - deliveries.csv      (Kaggle: IPL Complete Dataset 2008-2020)
  - ipl_auction.csv     (Kaggle: IPL Player Auction Dataset)
"""

import pandas as pd
import numpy as np
import streamlit as st

TEAMS = [
    "Mumbai Indians", "Chennai Super Kings", "Royal Challengers Bangalore",
    "Kolkata Knight Riders", "Sunrisers Hyderabad", "Delhi Capitals",
    "Rajasthan Royals", "Punjab Kings", "Gujarat Titans", "Lucknow Super Giants"
]

VENUES = [
    "Wankhede Stadium", "M. A. Chidambaram Stadium", "Eden Gardens",
    "Rajiv Gandhi Intl. Stadium", "Arun Jaitley Stadium", "Sawai Mansingh Stadium",
    "PCA Stadium", "M. Chinnaswamy Stadium", "Narendra Modi Stadium"
]

BATSMEN = [
    "Virat Kohli", "Rohit Sharma", "MS Dhoni", "AB de Villiers", "David Warner",
    "Shikhar Dhawan", "Suresh Raina", "Gautam Gambhir", "KL Rahul", "Jos Buttler",
    "Hardik Pandya", "Ishan Kishan", "Ruturaj Gaikwad", "Faf du Plessis",
    "Shubman Gill", "Sanju Samson", "Rishabh Pant", "Devon Conway",
    "Andre Russell", "Kieron Pollard"
]

BOWLERS = [
    "Jasprit Bumrah", "Lasith Malinga", "Sunil Narine", "Harbhajan Singh",
    "Ravindra Jadeja", "Yuzvendra Chahal", "Imran Tahir", "Dwayne Bravo",
    "Rashid Khan", "Mohammed Shami", "Trent Boult", "Pat Cummins",
    "Bhuvneshwar Kumar", "Amit Mishra", "Kagiso Rabada"
]

@st.cache_data
def load_matches() -> pd.DataFrame:
    np.random.seed(42)
    n = 900  # ~15 seasons × 60 matches
    seasons = np.random.choice(range(2008, 2024), n)
    team1 = np.random.choice(TEAMS, n)
    team2 = np.array([np.random.choice([t for t in TEAMS if t != t1]) for t1 in team1])
    winner = np.where(np.random.rand(n) > 0.5, team1, team2)
    toss_winner = np.where(np.random.rand(n) > 0.5, team1, team2)
    toss_decision = np.random.choice(["bat", "field"], n)
    
    df = pd.DataFrame({
        "id": range(1, n + 1),
        "season": seasons,
        "date": pd.date_range("2008-04-01", periods=n, freq="3D"),
        "venue": np.random.choice(VENUES, n),
        "team1": team1,
        "team2": team2,
        "toss_winner": toss_winner,
        "toss_decision": toss_decision,
        "winner": winner,
        "win_by_runs": np.where(np.random.rand(n) > 0.5,
                                np.random.randint(1, 80, n), 0),
        "win_by_wickets": np.where(np.random.rand(n) <= 0.5,
                                   np.random.randint(1, 10, n), 0),
        "player_of_match": np.random.choice(BATSMEN + BOWLERS, n),
        "city": np.random.choice(["Mumbai", "Chennai", "Kolkata", "Hyderabad",
                                   "Delhi", "Jaipur", "Chandigarh", "Bangalore",
                                   "Ahmedabad"], n)
    })
    return df


@st.cache_data
def load_deliveries() -> pd.DataFrame:
    np.random.seed(7)
    rows = []
    match_ids = range(1, 901)
    
    for match_id in match_ids:
        for innings in [1, 2]:
            total_runs = 0
            wickets = 0
            over = 0
            ball_in_over = 0
            
            for delivery in range(np.random.randint(100, 130)):
                over = delivery // 6
                ball_in_over = (delivery % 6) + 1
                if over >= 20:
                    break
                
                is_wide = np.random.rand() < 0.04
                is_noball = np.random.rand() < 0.02
                batsman_runs = int(np.random.choice([0, 0, 0, 1, 1, 2, 4, 6],
                                                     p=[0.35, 0.25, 0.12, 0.12, 0.05, 0.03, 0.05, 0.03]))
                extra_runs = 1 if (is_wide or is_noball) else 0
                total_ball_runs = batsman_runs + extra_runs
                is_wicket = (not is_wide) and (np.random.rand() < 0.05) and (wickets < 10)
                
                total_runs += total_ball_runs
                if is_wicket:
                    wickets += 1
                
                rows.append({
                    "match_id": match_id,
                    "inning": innings,
                    "over": over,
                    "ball": ball_in_over,
                    "batting_team": np.random.choice(TEAMS),
                    "bowling_team": np.random.choice(TEAMS),
                    "batsman": np.random.choice(BATSMEN),
                    "non_striker": np.random.choice(BATSMEN),
                    "bowler": np.random.choice(BOWLERS),
                    "is_super_over": 0,
                    "wide_runs": 1 if is_wide else 0,
                    "bye_runs": 0,
                    "legbye_runs": 0,
                    "noball_runs": 1 if is_noball else 0,
                    "penalty_runs": 0,
                    "batsman_runs": batsman_runs,
                    "extra_runs": extra_runs,
                    "total_runs": total_ball_runs,
                    "player_dismissed": np.random.choice(BATSMEN) if is_wicket else None,
                    "dismissal_kind": np.random.choice(
                        ["caught", "bowled", "lbw", "run out", "stumped"]
                    ) if is_wicket else None,
                    "is_wicket": int(is_wicket),
                    "cumulative_runs": total_runs,
                    "cumulative_wickets": wickets,
                })
    
    return pd.DataFrame(rows)


@st.cache_data
def load_auction() -> pd.DataFrame:
    np.random.seed(21)
    players = []
    for i in range(200):
        player = np.random.choice(BATSMEN + BOWLERS)
        role = np.random.choice(["Batsman", "Bowler", "All-Rounder", "Wicket-Keeper"],
                                 p=[0.4, 0.35, 0.15, 0.1])
        base_price = np.random.choice([20, 50, 75, 100, 150, 200])  # lakhs
        sold_price = base_price * np.random.uniform(1.0, 12.0)
        
        # Performance metrics
        matches = np.random.randint(20, 150)
        if role in ["Batsman", "Wicket-Keeper"]:
            runs = np.random.randint(200, 5000)
            strike_rate = np.random.uniform(110, 200)
            avg = runs / max(matches * 0.8, 1)
            wickets = np.random.randint(0, 10)
            economy = None
        elif role == "Bowler":
            runs = np.random.randint(0, 500)
            strike_rate = np.random.uniform(80, 140)
            avg = runs / max(matches * 0.2, 1)
            wickets = np.random.randint(15, 150)
            economy = np.random.uniform(6.0, 10.5)
        else:  # All-Rounder
            runs = np.random.randint(300, 2500)
            strike_rate = np.random.uniform(120, 185)
            avg = runs / max(matches * 0.6, 1)
            wickets = np.random.randint(20, 100)
            economy = np.random.uniform(7.0, 9.5)
        
        # Composite performance score (0-100)
        bat_score = min(100, (strike_rate / 200) * 50 + min(runs / 3000, 1) * 50)
        bowl_score = (100 - min(economy or 10, 10) * 8) if economy else 30
        perf_score = bat_score * 0.6 + bowl_score * 0.4 if role == "All-Rounder" else \
                     bat_score if role in ["Batsman", "Wicket-Keeper"] else bowl_score
        
        # Fair value estimate (crore)
        fair_value = (perf_score / 100) * np.random.uniform(8, 18)
        sold_crore = sold_price / 100
        
        players.append({
            "player": player + f" #{i}",
            "base_name": player,
            "role": role,
            "season": np.random.randint(2015, 2025),
            "team": np.random.choice(TEAMS),
            "base_price_lakh": base_price,
            "sold_price_crore": round(sold_crore, 2),
            "fair_value_crore": round(fair_value, 2),
            "value_ratio": round(sold_crore / max(fair_value, 0.1), 2),
            "matches": matches,
            "runs": runs,
            "strike_rate": round(strike_rate, 1),
            "batting_avg": round(avg, 1),
            "wickets": wickets,
            "economy_rate": round(economy, 2) if economy else None,
            "performance_score": round(perf_score, 1),
            "nationality": np.random.choice(
                ["Indian", "Australian", "West Indian", "South African",
                 "English", "Sri Lankan", "New Zealand"],
                p=[0.55, 0.1, 0.1, 0.08, 0.07, 0.05, 0.05]
            )
        })
    
    return pd.DataFrame(players)


@st.cache_data
def get_player_stats() -> pd.DataFrame:
    """Aggregate player batting & bowling stats from deliveries."""
    deliveries = load_deliveries()
    
    batting = deliveries.groupby("batsman").agg(
        innings=("match_id", "nunique"),
        runs=("batsman_runs", "sum"),
        balls_faced=("batsman_runs", "count"),
        fours=("batsman_runs", lambda x: (x == 4).sum()),
        sixes=("batsman_runs", lambda x: (x == 6).sum()),
    ).reset_index()
    batting["strike_rate"] = (batting["runs"] / batting["balls_faced"] * 100).round(1)
    batting["avg"] = (batting["runs"] / batting["innings"]).round(1)
    
    bowling = deliveries[deliveries["wide_runs"] == 0].groupby("bowler").agg(
        overs_bowled=("over", "nunique"),
        runs_given=("total_runs", "sum"),
        wickets_taken=("is_wicket", "sum"),
        balls_bowled=("ball", "count"),
    ).reset_index()
    bowling["economy"] = (bowling["runs_given"] / (bowling["balls_bowled"] / 6)).round(2)
    bowling["bowling_avg"] = (bowling["runs_given"] / bowling["wickets_taken"].replace(0, np.nan)).round(1)
    
    return batting, bowling
