
"""pages/win_probability.py — Interactive match win probability simulator."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from models.win_probability import get_trained_model
from utils.data_loader import TEAMS


def show():
    st.markdown("""
    <div style='padding: 1.5rem 0 0.5rem;'>
        <p class='main-header'>WIN PROBABILITY</p>
        <p class='sub-header'>Live Match Simulator · Over-by-Over Intelligence</p>
    </div>
    """, unsafe_allow_html=True)

    model = get_trained_model()

    # --- Controls ---
    st.markdown("<div class='section-title'>MATCH SETUP</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        batting_team = st.selectbox("🏏 Batting Team (Chasing)", TEAMS, index=0)
    with col2:
        bowling_team = st.selectbox("🎯 Bowling Team (Defending)", 
                                     [t for t in TEAMS if t != batting_team], index=0)

    col3, col4, col5, col6 = st.columns(4)
    with col3:
        target = st.number_input("Target Score", min_value=80, max_value=300, value=172, step=1)
    with col4:
        current_score = st.number_input("Current Score", min_value=0, max_value=target - 1, value=68, step=1)
    with col5:
        wickets = st.number_input("Wickets Fallen", min_value=0, max_value=9, value=2, step=1)
    with col6:
        overs_done = st.number_input("Overs Completed", min_value=0.0, max_value=19.5, value=9.0, step=0.5)

    # --- Prediction ---
    bat_prob, bowl_prob = model.predict_proba(target, current_score, wickets, int(overs_done))
    
    runs_req = target - current_score
    balls_left = int((20 - overs_done) * 6)
    rrr = (runs_req / max(balls_left, 1)) * 6

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Win prob display
    col_prob1, col_prob2, col_prob3 = st.columns([1, 0.3, 1])
    
    with col_prob1:
        bat_color = "#22c55e" if bat_prob > 50 else "#ef4444"
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #0f2027, #203a43);
                    border: 2px solid {bat_color}; border-radius: 16px;
                    padding: 2rem; text-align: center;'>
            <div style='color: #94a3b8; font-size: 0.8rem; letter-spacing: 2px; 
                        text-transform: uppercase; margin-bottom: 0.5rem;'>
                {batting_team}
            </div>
            <div style='font-family: Bebas Neue, sans-serif; font-size: 5rem; 
                        color: {bat_color}; line-height: 1;'>
                {bat_prob}%
            </div>
            <div style='color: #64748b; font-size: 0.75rem; margin-top: 0.5rem;'>
                WIN PROBABILITY
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col_prob2:
        st.markdown("""
        <div style='display: flex; align-items: center; justify-content: center; 
                    height: 100%; font-family: Bebas Neue; font-size: 1.5rem; 
                    color: #475569; padding-top: 2rem;'>VS</div>
        """, unsafe_allow_html=True)
    
    with col_prob3:
        bowl_color = "#22c55e" if bowl_prob > 50 else "#ef4444"
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #0f2027, #203a43);
                    border: 2px solid {bowl_color}; border-radius: 16px;
                    padding: 2rem; text-align: center;'>
            <div style='color: #94a3b8; font-size: 0.8rem; letter-spacing: 2px; 
                        text-transform: uppercase; margin-bottom: 0.5rem;'>
                {bowling_team}
            </div>
            <div style='font-family: Bebas Neue, sans-serif; font-size: 5rem; 
                        color: {bowl_color}; line-height: 1;'>
                {bowl_prob}%
            </div>
            <div style='color: #64748b; font-size: 0.75rem; margin-top: 0.5rem;'>
                WIN PROBABILITY
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Match State Metrics ---
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🏃 Runs Required", f"{runs_req}")
    m2.metric("⚡ Required RR", f"{rrr:.2f}")
    m3.metric("🎯 Balls Remaining", f"{balls_left}")
    m4.metric("🧠 Model Accuracy", "~79%")

    # --- Win Probability Bar ---
    st.markdown("<div class='section-title'>PROBABILITY GAUGE</div>", unsafe_allow_html=True)
    
    fig_gauge = go.Figure(go.Bar(
        x=[bat_prob, bowl_prob],
        y=[batting_team, bowling_team],
        orientation="h",
        marker_color=["#22c55e" if bat_prob > 50 else "#ef4444",
                       "#22c55e" if bowl_prob > 50 else "#ef4444"],
        text=[f"{bat_prob}%", f"{bowl_prob}%"],
        textposition="inside",
        insidetextanchor="middle",
        hovertemplate="<b>%{y}</b><br>Win Prob: %{x}%<extra></extra>"
    ))
    fig_gauge.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0", font_family="DM Sans",
        height=160, margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(range=[0, 100], showgrid=True, gridcolor="#1e293b"),
        yaxis=dict(showgrid=False),
    )
    st.plotly_chart(fig_gauge, use_container_width=True)

    # --- Simulated Probability Timeline ---
    st.markdown("<div class='section-title'>SIMULATED CHASE TRAJECTORY</div>", unsafe_allow_html=True)
    
    col_sim1, col_sim2 = st.columns([3, 1])
    with col_sim2:
        strategy = st.radio("Chase Strategy", ["aggressive", "average", "defensive"],
                             format_func=lambda x: x.title())
        n_sims = st.slider("Simulations", 1, 5, 3)
    
    with col_sim1:
        fig_tl = go.Figure()
        colors_sim = ["#f97316", "#facc15", "#38bdf8", "#a78bfa", "#34d399"]
        
        for i in range(n_sims):
            tl = model.simulate_chase(target, strategy)
            fig_tl.add_trace(go.Scatter(
                x=tl["over"], y=tl["batting_win_prob"],
                mode="lines",
                line=dict(color=colors_sim[i % len(colors_sim)], width=2),
                name=f"Sim {i+1}",
                opacity=0.85,
                hovertemplate="Over %{x}<br>Win Prob: %{y:.1f}%<extra></extra>"
            ))
        
        fig_tl.add_hline(y=50, line_dash="dash", line_color="#475569",
                          annotation_text="50% Line", annotation_font_color="#475569")
        fig_tl.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0", font_family="DM Sans",
            height=350, margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(title="Over", showgrid=True, gridcolor="#1e293b", dtick=2),
            yaxis=dict(title="Win Prob (%)", showgrid=True, gridcolor="#1e293b",
                       range=[0, 100]),
            legend=dict(bgcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(fig_tl, use_container_width=True)

    # --- Feature Importance ---
    st.markdown("<div class='section-title'>MODEL FEATURE WEIGHTS</div>", unsafe_allow_html=True)
    
    features = ["Runs Required", "Balls Remaining", "Wickets in Hand",
                 "Required RR", "Current RR", "RRR vs CRR", "Wickets Ratio",
                 "Over Phase", "Target % Achieved"]
    coefs = model.model.coef_[0]
    
    fig_feat = go.Figure(go.Bar(
        x=features,
        y=coefs,
        marker_color=["#22c55e" if c > 0 else "#ef4444" for c in coefs],
        hovertemplate="<b>%{x}</b><br>Coefficient: %{y:.3f}<extra></extra>"
    ))
    fig_feat.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0", font_family="DM Sans",
        height=280, margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(showgrid=False, tickangle=-30),
        yaxis=dict(showgrid=True, gridcolor="#1e293b", zeroline=True,
                   zerolinecolor="#475569"),
    )
    st.plotly_chart(fig_feat, use_container_width=True)
