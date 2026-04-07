# 🏏 IPL Win Probability & Auction Intelligence Engine

**Anish Pandat | Data Analyst Portfolio Project**

A full-stack Streamlit analytics dashboard covering 16 IPL seasons with:
- **Live Win Probability** — over-by-over logistic regression model (~79% accuracy)
- **Auction Intelligence** — overpaid vs undervalued player scoring engine
- **Player Analytics** — batting/bowling leaderboards + head-to-head matchups
- **Team Trends** — season win rates, radar comparisons, H2H matrices

---

## 🚀 Quick Start

### 1. Clone and set up
```bash
git clone https://github.com/1anishpandat/ipl-intelligence-engine
cd ipl-intelligence-engine
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

App opens at: `http://localhost:8501`

---

## 📁 Project Structure

```
ipl_project/
│
├── app.py                        # Main entry point + global CSS + routing
│
├── pages/
│   ├── overview.py               # KPI dashboard, win counts, season trends
│   ├── win_probability.py        # Live match simulator, over-by-over chart
│   ├── auction.py                # Auction value map, overpaid/bargain tables
│   ├── player_analytics.py       # Batting/bowling/H2H explorer
│   └── team_trends.py            # Season trends, radar, phase scoring
│
├── models/
│   └── win_probability.py        # Logistic regression model class + trainer
│
├── utils/
│   └── data_loader.py            # Synthetic data generator (swap for real CSVs)
│
├── requirements.txt
└── README.md
```

---

## 🔁 Swapping Synthetic Data for Real Kaggle Data

The project ships with a realistic synthetic data generator. To use **real IPL data**:

### Step 1 — Download datasets from Kaggle
- [IPL Complete Dataset 2008–2020](https://www.kaggle.com/datasets/patrickb1912/ipl-complete-dataset-20082020) → `matches.csv`, `deliveries.csv`
- [IPL Auction Dataset](https://www.kaggle.com/datasets/mcarujo/ipl-auction-data) → `auction.csv`

### Step 2 — Place in `/data` folder
```
data/
├── matches.csv
├── deliveries.csv
└── ipl_auction.csv
```

### Step 3 — Update `utils/data_loader.py`

Replace the generator functions with:

```python
@st.cache_data
def load_matches() -> pd.DataFrame:
    return pd.read_csv("data/matches.csv")

@st.cache_data
def load_deliveries() -> pd.DataFrame:
    return pd.read_csv("data/deliveries.csv")

@st.cache_data
def load_auction() -> pd.DataFrame:
    df = pd.read_csv("data/ipl_auction.csv")
    # Rename columns to match schema expected by pages/auction.py:
    # Required cols: player, role, season, team, sold_price_crore, fair_value_crore,
    #                value_ratio, matches, runs, strike_rate, wickets, economy_rate,
    #                performance_score, nationality
    return df
```

---

## 🧠 Win Probability Model

### Features (9 engineered)
| Feature | Description |
|---|---|
| `runs_required` | Runs still needed to win |
| `balls_remaining` | Balls left in innings |
| `wickets_in_hand` | 10 minus wickets fallen |
| `required_run_rate` | RRR = (runs_needed / balls) × 6 |
| `current_run_rate` | CRR = (score / balls faced) × 6 |
| `rrr_vs_crr` | Pressure delta (RRR − CRR) |
| `wickets_ratio` | Wickets / 10 |
| `over_phase` | 0=Powerplay, 1=Middle, 2=Death |
| `proportion_achieved` | Score / Target |

### Algorithm
- **Logistic Regression** (sklearn, `lbfgs` solver, C=1.0)
- Trained on 8,000+ simulated match states
- **Validation Accuracy: ~79%**
- Features scaled with `StandardScaler`

---

## 💰 Auction Intelligence Scoring

**Fair Value** is estimated from a composite performance score (0–100):

```
Bat Score = (strike_rate / 200) × 50 + min(runs / 3000, 1) × 50
Bowl Score = (100 - economy × 8) [capped at 100]

Performance Score:
  - Batsman/WK:    Bat Score
  - Bowler:        Bowl Score
  - All-Rounder:   Bat × 0.6 + Bowl × 0.4

Fair Value (Cr) = (perf_score / 100) × market_multiplier
Value Ratio     = sold_price / fair_value
```

**Verdict**:
- `< 0.7x` → 💎 Bargain
- `0.7–1.3x` → ✅ Fair Value
- `> 1.3x` → 💸 Overpaid

---

## 📊 Pages Summary

| Page | Key Features |
|---|---|
| 🏠 Overview | KPIs, title wins, season runs trend, venue counts, toss impact |
| 🎯 Win Probability | Live prob display, gauge, simulated trajectory, feature weights |
| 💰 Auction Intelligence | Value map scatter, top overpaid/bargain tables, team spend |
| 📊 Player Analytics | Batting/bowling leaderboards, player profiles, H2H matchup |
| 📈 Team Trends | Season win rate lines, radar chart, H2H matrix, scoring phases |

---

## 🛠️ Tech Stack

| Layer | Tools |
|---|---|
| UI | Streamlit 1.32+ |
| Data | Pandas, NumPy |
| ML | Scikit-learn (Logistic Regression, StandardScaler) |
| Viz | Plotly (px + go) |
| Fonts | Google Fonts — Bebas Neue + DM Sans |

---

## 📬 Contact

**Anish Pandat**  
📧 anishpandat05@gmail.com  
🐙 [GitHub](https://github.com/1anishpandat)  
💼 [LinkedIn](https://linkedin.com/in/anishpandat)
