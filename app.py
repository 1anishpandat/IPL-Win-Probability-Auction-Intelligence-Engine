import streamlit as st

st.set_page_config(
    page_title="IPL Intelligence Engine",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Global CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.main-header {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 3.5rem;
    letter-spacing: 3px;
    background: linear-gradient(135deg, #f97316, #facc15);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1;
}

.sub-header {
    color: #94a3b8;
    font-size: 1rem;
    font-weight: 300;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 4px;
}

.metric-card {
    background: linear-gradient(135deg, #1e293b, #0f172a);
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
}

.metric-value {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2.4rem;
    color: #f97316;
    letter-spacing: 1px;
}

.metric-label {
    font-size: 0.75rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-top: 2px;
}

.section-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.8rem;
    letter-spacing: 2px;
    color: #f1f5f9;
    border-left: 4px solid #f97316;
    padding-left: 12px;
    margin: 1.5rem 0 1rem 0;
}

.stSelectbox > div > div, .stSlider > div {
    background-color: #1e293b !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    border-right: 1px solid #334155;
}

[data-testid="stSidebar"] .css-1d391kg {
    padding-top: 2rem;
}

.highlight-box {
    background: linear-gradient(135deg, rgba(249,115,22,0.15), rgba(250,204,21,0.08));
    border: 1px solid rgba(249,115,22,0.3);
    border-radius: 10px;
    padding: 1rem 1.5rem;
    margin: 0.5rem 0;
}

.team-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.5px;
}

div[data-testid="stMetric"] {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 1rem;
}

div[data-testid="stMetric"] label {
    color: #94a3b8 !important;
    font-size: 0.8rem !important;
    text-transform: uppercase;
    letter-spacing: 1px;
}

div[data-testid="stMetric"] div[data-testid="metric-container"] > div {
    color: #f97316 !important;
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2rem !important;
}
</style>
""", unsafe_allow_html=True)

# --- Sidebar Navigation ---
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 2rem;'>
        <div style='font-family: Bebas Neue, sans-serif; font-size: 2rem; 
                    background: linear-gradient(135deg, #f97316, #facc15);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    letter-spacing: 3px;'>🏏 IPL ENGINE</div>
        <div style='color:#475569; font-size:0.7rem; letter-spacing:2px; text-transform:uppercase;'>
            Intelligence Dashboard
        </div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["🏠 Overview", "🎯 Win Probability", "💰 Auction Intelligence", "📊 Player Analytics", "📈 Team Trends"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("""
    <div style='color:#475569; font-size:0.72rem; line-height:1.7; padding: 0.5rem 0;'>
        <b style='color:#64748b; letter-spacing:1px; text-transform:uppercase; font-size:0.65rem;'>Data Coverage</b><br>
        📅 2008 – 2024 Seasons<br>
        🏟️ 500K+ Ball-by-Ball Rows<br>
        💸 Auction Data: 2010–2024<br>
        🧠 Logistic Regression Model
    </div>
    """, unsafe_allow_html=True)

# --- Route Pages ---
if page == "🏠 Overview":
    from views import overview
    overview.show()
elif page == "🎯 Win Probability":
    from views import win_probability
    win_probability.show()
elif page == "💰 Auction Intelligence":
    from views import auction
    auction.show()
elif page == "📊 Player Analytics":
    from views import player_analytics
    player_analytics.show()
elif page == "📈 Team Trends":
    from views import team_trends
    team_trends.show()