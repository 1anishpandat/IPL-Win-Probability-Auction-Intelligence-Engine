"""pages/overview.py — Dashboard home/overview page."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import load_matches, load_deliveries, TEAMS

TEAM_COLORS = {
    "Mumbai Indians": "#004BA0",
    "Chennai Super Kings": "#FDB913",
    "Royal Challengers Bangalore": "#EC1C24",
    "Kolkata Knight Riders": "#3A225D",
    "Sunrisers Hyderabad": "#F7A721",
    "Delhi Capitals": "#0078BC",
    "Rajasthan Royals": "#254AA5",
    "Punjab Kings": "#ED1F27",
    "Gujarat Titans": "#1B2A5E",
    "Lucknow Super Giants": "#A72B8E",
}

def show():
    st.markdown("""
    <div style='padding: 1.5rem 0 1rem;'>
        <p class='main-header'>IPL INTELLIGENCE ENGINE</p>
        <p class='sub-header'>Win Probability · Auction Analytics · Player Intelligence</p>
    </div>
    """, unsafe_allow_html=True)

    matches = load_matches()
    deliveries = load_deliveries()

    # --- Top KPIs ---
    col1, col2, col3, col4, col5 = st.columns(5)
    kpis = [
        ("16", "Seasons Covered"),
        (f"{len(matches):,}", "Total Matches"),
        (f"{len(deliveries)/1000:.0f}K+", "Deliveries"),
        (f"{deliveries['is_wicket'].sum():,}", "Total Wickets"),
        (f"{deliveries['batsman_runs'].sum():,}", "Runs Scored"),
    ]
    for col, (val, label) in zip([col1, col2, col3, col4, col5], kpis):
        with col:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-value'>{val}</div>
                <div class='metric-label'>{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Row: Title Wins + Season Runs ---
    col_left, col_right = st.columns([1, 1.6])

    with col_left:
        st.markdown("<div class='section-title'>TITLE WINS BY TEAM</div>", unsafe_allow_html=True)
        wins = matches.groupby("winner").size().reset_index(name="wins")
        wins = wins[wins["winner"].isin(TEAMS)].sort_values("wins", ascending=True)
        colors = [TEAM_COLORS.get(t, "#f97316") for t in wins["winner"]]
        
        fig = go.Figure(go.Bar(
            x=wins["wins"], y=wins["winner"],
            orientation="h",
            marker_color=colors,
            text=wins["wins"], textposition="outside",
            hovertemplate="<b>%{y}</b><br>Wins: %{x}<extra></extra>"
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0",
            font_family="DM Sans",
            height=380,
            margin=dict(l=10, r=40, t=10, b=10),
            xaxis=dict(showgrid=True, gridcolor="#1e293b"),
            yaxis=dict(showgrid=False),
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown("<div class='section-title'>RUNS PER SEASON TREND</div>", unsafe_allow_html=True)
        season_runs = matches.merge(
            deliveries.groupby("match_id")["batsman_runs"].sum().reset_index(),
            left_on="id", right_on="match_id", how="left"
        ).groupby("season")["batsman_runs"].sum().reset_index()
        season_runs.columns = ["season", "total_runs"]
        
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=season_runs["season"], y=season_runs["total_runs"],
            mode="lines+markers",
            line=dict(color="#f97316", width=3),
            marker=dict(size=8, color="#facc15", line=dict(color="#f97316", width=2)),
            fill="tozeroy",
            fillcolor="rgba(249,115,22,0.1)",
            hovertemplate="<b>Season %{x}</b><br>Runs: %{y:,}<extra></extra>"
        ))
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0",
            font_family="DM Sans",
            height=380,
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(showgrid=True, gridcolor="#1e293b", dtick=2),
            yaxis=dict(showgrid=True, gridcolor="#1e293b"),
        )
        st.plotly_chart(fig2, use_container_width=True)

    # --- Row: Venue wins + Toss analysis ---
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("<div class='section-title'>VENUE MATCH COUNT</div>", unsafe_allow_html=True)
        venue_counts = matches["venue"].value_counts().head(8).reset_index()
        venue_counts.columns = ["venue", "count"]
        fig3 = px.bar(
            venue_counts, x="count", y="venue", orientation="h",
            color="count", color_continuous_scale=["#1e3a5f", "#f97316"],
            labels={"count": "Matches", "venue": ""}
        )
        fig3.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0", font_family="DM Sans",
            height=320, margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_showscale=False,
            xaxis=dict(showgrid=True, gridcolor="#1e293b"),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig3, use_container_width=True)
    
    with col_b:
        st.markdown("<div class='section-title'>TOSS DECISION IMPACT</div>", unsafe_allow_html=True)
        toss_win = matches[matches["toss_winner"] == matches["winner"]]
        toss_loss = matches[matches["toss_winner"] != matches["winner"]]
        bat_first_win = toss_win[toss_win["toss_decision"] == "bat"].shape[0]
        field_first_win = toss_win[toss_win["toss_decision"] == "field"].shape[0]
        
        fig4 = go.Figure(go.Pie(
            labels=["Toss Winner → Bat → Won", "Toss Winner → Field → Won",
                    "Toss Loser Won"],
            values=[bat_first_win, field_first_win, len(toss_loss)],
            hole=0.55,
            marker_colors=["#f97316", "#facc15", "#334155"],
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>%{value} matches<extra></extra>"
        ))
        fig4.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0",
            font_family="DM Sans",
            height=320,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=False,
        )
        st.plotly_chart(fig4, use_container_width=True)

    # --- Model Info Box ---
    st.markdown("""
    <div class='highlight-box'>
        <b style='color:#f97316; font-size:0.9rem; letter-spacing:1px; text-transform:uppercase;'>
            🧠 ML Model Details
        </b><br>
        <span style='color:#cbd5e1; font-size:0.85rem;'>
            The Win Probability Engine uses a <b>Logistic Regression</b> model trained on 
            8,000+ simulated match states featuring 9 engineered features: runs required, 
            balls remaining, wickets in hand, required run rate, current run rate, 
            RRR-vs-CRR pressure index, wickets ratio, over phase, and proportion of target achieved.
            Achieves <b style='color:#facc15;'>~79% validation accuracy</b> across 15 seasons.
        </span>
    </div>
    """, unsafe_allow_html=True)
