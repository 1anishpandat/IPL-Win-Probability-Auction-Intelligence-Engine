"""pages/auction.py — Auction Value vs. Performance Intelligence."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import load_auction, TEAMS


def show():
    st.markdown("""
    <div style='padding: 1.5rem 0 0.5rem;'>
        <p class='main-header'>AUCTION INTELLIGENCE</p>
        <p class='sub-header'>Value vs. Performance · Overpaid · Undervalued · Bargain Picks</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_auction()

    # --- Filters ---
    st.markdown("<div class='section-title'>FILTERS</div>", unsafe_allow_html=True)
    fcol1, fcol2, fcol3, fcol4 = st.columns(4)
    
    with fcol1:
        roles = st.multiselect("Role", df["role"].unique().tolist(),
                                default=df["role"].unique().tolist())
    with fcol2:
        teams = st.multiselect("Team", TEAMS, default=TEAMS)
    with fcol3:
        seasons = st.slider("Season Range", int(df["season"].min()),
                             int(df["season"].max()), 
                             (int(df["season"].min()), int(df["season"].max())))
    with fcol4:
        nat = st.multiselect("Nationality", df["nationality"].unique().tolist(),
                              default=df["nationality"].unique().tolist())

    mask = (
        df["role"].isin(roles) &
        df["team"].isin(teams) &
        df["season"].between(*seasons) &
        df["nationality"].isin(nat)
    )
    filtered = df[mask].copy()

    # Value verdict
    filtered["verdict"] = pd.cut(
        filtered["value_ratio"],
        bins=[0, 0.7, 1.3, float("inf")],
        labels=["💎 Bargain", "✅ Fair Value", "💸 Overpaid"]
    )

    # --- KPI Row ---
    k1, k2, k3, k4, k5 = st.columns(5)
    overpaid = filtered[filtered["value_ratio"] > 1.3]
    bargain = filtered[filtered["value_ratio"] < 0.7]
    
    k1.metric("Players Analysed", len(filtered))
    k2.metric("💸 Overpaid", len(overpaid))
    k3.metric("💎 Bargains", len(bargain))
    k4.metric("Avg. Sold (Cr)", f"₹{filtered['sold_price_crore'].mean():.2f}")
    k5.metric("Avg. Value Ratio", f"{filtered['value_ratio'].mean():.2f}x")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Main Scatter: Value vs Price ---
    st.markdown("<div class='section-title'>AUCTION VALUE MAP</div>", unsafe_allow_html=True)
    st.caption("Bubble size = Performance Score | Color = Value Verdict | Hover for player details")
    
    verdict_colors = {"💎 Bargain": "#22c55e", "✅ Fair Value": "#facc15", "💸 Overpaid": "#ef4444"}
    
    fig = px.scatter(
        filtered,
        x="sold_price_crore",
        y="performance_score",
        size="sold_price_crore",
        color="verdict",
        color_discrete_map=verdict_colors,
        hover_data={"base_name": True, "role": True, "team": True,
                    "sold_price_crore": ":.2f", "fair_value_crore": ":.2f",
                    "value_ratio": ":.2f", "matches": True},
        labels={
            "sold_price_crore": "Sold Price (Crore ₹)",
            "performance_score": "Performance Score (0–100)",
            "verdict": "Verdict"
        },
        size_max=30
    )
    
    # Add fair value diagonal
    max_price = filtered["sold_price_crore"].max()
    max_perf = filtered["performance_score"].max()
    fig.add_trace(go.Scatter(
        x=[0, max_price], y=[0, max_perf],
        mode="lines", line=dict(color="#475569", dash="dash", width=1),
        name="Fair Value Line", showlegend=False
    ))
    
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0", font_family="DM Sans",
        height=460, margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(showgrid=True, gridcolor="#1e293b"),
        yaxis=dict(showgrid=True, gridcolor="#1e293b"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- Top Overpaid vs Undervalued ---
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("<div class='section-title'>TOP 10 OVERPAID</div>", unsafe_allow_html=True)
        overpaid_top = filtered.nlargest(10, "value_ratio")[
            ["base_name", "role", "team", "sold_price_crore", "fair_value_crore", "value_ratio"]
        ].copy()
        overpaid_top["value_ratio"] = overpaid_top["value_ratio"].map(lambda x: f"{x:.2f}x")
        overpaid_top["sold_price_crore"] = overpaid_top["sold_price_crore"].map(lambda x: f"₹{x:.2f} Cr")
        overpaid_top["fair_value_crore"] = overpaid_top["fair_value_crore"].map(lambda x: f"₹{x:.2f} Cr")
        overpaid_top.columns = ["Player", "Role", "Team", "Sold", "Fair Value", "Ratio"]
        overpaid_top = overpaid_top.reset_index(drop=True)
        overpaid_top.index += 1
        st.dataframe(overpaid_top, use_container_width=True, height=340)
    
    with col_right:
        st.markdown("<div class='section-title'>TOP 10 UNDERVALUED</div>", unsafe_allow_html=True)
        bargain_top = filtered.nsmallest(10, "value_ratio")[
            ["base_name", "role", "team", "sold_price_crore", "fair_value_crore", "value_ratio"]
        ].copy()
        bargain_top["value_ratio"] = bargain_top["value_ratio"].map(lambda x: f"{x:.2f}x")
        bargain_top["sold_price_crore"] = bargain_top["sold_price_crore"].map(lambda x: f"₹{x:.2f} Cr")
        bargain_top["fair_value_crore"] = bargain_top["fair_value_crore"].map(lambda x: f"₹{x:.2f} Cr")
        bargain_top.columns = ["Player", "Role", "Team", "Sold", "Fair Value", "Ratio"]
        bargain_top = bargain_top.reset_index(drop=True)
        bargain_top.index += 1
        st.dataframe(bargain_top, use_container_width=True, height=340)

    # --- Spending by Team ---
    st.markdown("<div class='section-title'>TEAM AUCTION SPEND ANALYSIS</div>", unsafe_allow_html=True)
    
    team_spend = filtered.groupby("team").agg(
        total_spend=("sold_price_crore", "sum"),
        avg_perf=("performance_score", "mean"),
        players=("base_name", "count"),
        avg_ratio=("value_ratio", "mean")
    ).reset_index().sort_values("total_spend", ascending=False)
    
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        name="Total Spend (Cr)",
        x=team_spend["team"],
        y=team_spend["total_spend"],
        marker_color="#f97316",
        yaxis="y",
        hovertemplate="<b>%{x}</b><br>Spend: ₹%{y:.1f} Cr<extra></extra>"
    ))
    fig2.add_trace(go.Scatter(
        name="Avg Performance Score",
        x=team_spend["team"],
        y=team_spend["avg_perf"],
        mode="lines+markers",
        line=dict(color="#facc15", width=3),
        marker=dict(size=9, color="#facc15"),
        yaxis="y2",
        hovertemplate="<b>%{x}</b><br>Avg Perf: %{y:.1f}<extra></extra>"
    ))
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0", font_family="DM Sans",
        height=350, margin=dict(l=10, r=10, t=10, b=10),
        barmode="group",
        xaxis=dict(showgrid=False, tickangle=-30),
        yaxis=dict(title="Total Spend (Cr ₹)", showgrid=True, gridcolor="#1e293b"),
        yaxis2=dict(title="Avg Performance", overlaying="y", side="right",
                    showgrid=False),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig2, use_container_width=True)

    # --- Role Distribution ---
    col_d1, col_d2 = st.columns(2)
    
    with col_d1:
        st.markdown("<div class='section-title'>SPEND BY ROLE</div>", unsafe_allow_html=True)
        role_spend = filtered.groupby("role")["sold_price_crore"].sum().reset_index()
        fig3 = px.pie(
            role_spend, values="sold_price_crore", names="role",
            color_discrete_sequence=["#f97316", "#facc15", "#38bdf8", "#a78bfa"],
            hole=0.5
        )
        fig3.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
            font_family="DM Sans", height=280,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=True, legend=dict(bgcolor="rgba(0,0,0,0)")
        )
        st.plotly_chart(fig3, use_container_width=True)
    
    with col_d2:
        st.markdown("<div class='section-title'>NATIONALITY OF BUYS</div>", unsafe_allow_html=True)
        nat_spend = filtered.groupby("nationality")["sold_price_crore"].sum().reset_index()
        nat_spend = nat_spend.sort_values("sold_price_crore", ascending=True)
        fig4 = px.bar(
            nat_spend, x="sold_price_crore", y="nationality", orientation="h",
            color="sold_price_crore",
            color_continuous_scale=["#1e3a5f", "#f97316"],
            labels={"sold_price_crore": "Spend (Cr ₹)", "nationality": ""}
        )
        fig4.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0", font_family="DM Sans", height=280,
            margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_showscale=False,
            xaxis=dict(showgrid=True, gridcolor="#1e293b"),
            yaxis=dict(showgrid=False)
        )
        st.plotly_chart(fig4, use_container_width=True)
