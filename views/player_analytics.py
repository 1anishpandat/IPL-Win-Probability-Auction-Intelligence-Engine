"""pages/player_analytics.py — Batting and bowling player stats explorer."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import get_player_stats, load_deliveries, BATSMEN, BOWLERS


def show():
    st.markdown("""
    <div style='padding: 1.5rem 0 0.5rem;'>
        <p class='main-header'>PLAYER ANALYTICS</p>
        <p class='sub-header'>Batting · Bowling · Strike Rates · Career Stats</p>
    </div>
    """, unsafe_allow_html=True)

    batting_df, bowling_df = get_player_stats()
    deliveries = load_deliveries()

    tab1, tab2, tab3 = st.tabs(["🏏 Batting", "🎯 Bowling", "⚔️ Head-to-Head"])

    # ─── BATTING TAB ────────────────────────────────────────────────────────────
    with tab1:
        st.markdown("<div class='section-title'>BATTING LEADERBOARD</div>", unsafe_allow_html=True)
        
        bc1, bc2 = st.columns([3, 1])
        with bc2:
            min_innings = st.slider("Min Innings", 1, 30, 10, key="bat_min")
            sort_by = st.selectbox("Sort By", ["runs", "strike_rate", "avg", "sixes"],
                                    format_func=lambda x: x.replace("_", " ").title())
        
        with bc1:
            bat_filt = batting_df[batting_df["innings"] >= min_innings].copy()
            bat_top = bat_filt.nlargest(15, sort_by)
            
            fig = px.bar(
                bat_top, x="runs", y="batsman",
                orientation="h",
                color="strike_rate",
                color_continuous_scale=["#1e3a5f", "#f97316", "#facc15"],
                hover_data={"innings": True, "avg": ":.1f", "strike_rate": ":.1f",
                            "sixes": True, "fours": True},
                labels={"runs": "Total Runs", "batsman": "", "strike_rate": "SR"}
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#e2e8f0", font_family="DM Sans",
                height=420, margin=dict(l=10, r=10, t=10, b=10),
                xaxis=dict(showgrid=True, gridcolor="#1e293b"),
                yaxis=dict(showgrid=False),
                coloraxis_colorbar=dict(title="SR", tickfont=dict(color="#e2e8f0")),
            )
            st.plotly_chart(fig, use_container_width=True)

        # Scatter: runs vs strike rate
        st.markdown("<div class='section-title'>RUNS vs STRIKE RATE</div>", unsafe_allow_html=True)
        fig2 = px.scatter(
            bat_filt.nlargest(40, "runs"),
            x="runs", y="strike_rate", size="sixes",
            hover_name="batsman",
            color="avg",
            color_continuous_scale=["#334155", "#f97316"],
            labels={"runs": "Total Runs", "strike_rate": "Strike Rate", "avg": "Avg"}
        )
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0", font_family="DM Sans",
            height=380, margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(showgrid=True, gridcolor="#1e293b"),
            yaxis=dict(showgrid=True, gridcolor="#1e293b"),
        )
        st.plotly_chart(fig2, use_container_width=True)

        # Player career detail
        st.markdown("<div class='section-title'>PLAYER CAREER PROFILE</div>", unsafe_allow_html=True)
        selected_bat = st.selectbox("Select Batsman", bat_filt["batsman"].tolist())
        player_row = bat_filt[bat_filt["batsman"] == selected_bat].iloc[0]
        
        p1, p2, p3, p4, p5 = st.columns(5)
        p1.metric("Innings", int(player_row["innings"]))
        p2.metric("Runs", int(player_row["runs"]))
        p3.metric("Strike Rate", f"{player_row['strike_rate']:.1f}")
        p4.metric("Batting Avg", f"{player_row['avg']:.1f}")
        p5.metric("6s / 4s", f"{int(player_row['sixes'])} / {int(player_row['fours'])}")

        # Per-over run rate for this player
        player_del = deliveries[deliveries["batsman"] == selected_bat]
        if len(player_del) > 0:
            over_runs = player_del.groupby("over")["batsman_runs"].mean().reset_index()
            fig3 = go.Figure(go.Bar(
                x=over_runs["over"], y=over_runs["batsman_runs"],
                marker_color=[
                    "#f97316" if o <= 5 else ("#38bdf8" if o <= 14 else "#a78bfa")
                    for o in over_runs["over"]
                ],
                hovertemplate="Over %{x}<br>Avg Runs: %{y:.2f}<extra></extra>"
            ))
            fig3.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#e2e8f0", font_family="DM Sans",
                height=260, margin=dict(l=10, r=10, t=20, b=10),
                title=dict(text=f"{selected_bat} — Avg Runs Per Over", 
                           font=dict(color="#94a3b8", size=13)),
                xaxis=dict(showgrid=True, gridcolor="#1e293b", title="Over"),
                yaxis=dict(showgrid=True, gridcolor="#1e293b", title="Avg Runs"),
            )
            st.plotly_chart(fig3, use_container_width=True)

    # ─── BOWLING TAB ─────────────────────────────────────────────────────────────
    with tab2:
        st.markdown("<div class='section-title'>BOWLING LEADERBOARD</div>", unsafe_allow_html=True)
        
        bc1b, bc2b = st.columns([3, 1])
        with bc2b:
            min_wkts = st.slider("Min Wickets", 1, 30, 10, key="bowl_min")
            sort_bowl = st.selectbox("Sort By", ["wickets_taken", "economy", "bowling_avg"],
                                      format_func=lambda x: x.replace("_", " ").title())
        
        with bc1b:
            bowl_filt = bowling_df[bowling_df["wickets_taken"] >= min_wkts].copy()
            bowl_top = bowl_filt.nlargest(15, sort_bowl) if sort_bowl == "wickets_taken" else \
                       bowl_filt.nsmallest(15, sort_bowl)
            
            fig_b = px.bar(
                bowl_top, x="wickets_taken", y="bowler",
                orientation="h",
                color="economy",
                color_continuous_scale=["#22c55e", "#f97316", "#ef4444"],
                hover_data={"economy": ":.2f", "bowling_avg": ":.1f", "overs_bowled": True},
                labels={"wickets_taken": "Wickets", "bowler": "", "economy": "Economy"}
            )
            fig_b.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#e2e8f0", font_family="DM Sans",
                height=420, margin=dict(l=10, r=10, t=10, b=10),
                xaxis=dict(showgrid=True, gridcolor="#1e293b"),
                yaxis=dict(showgrid=False),
            )
            st.plotly_chart(fig_b, use_container_width=True)

        # Economy vs Wickets scatter
        st.markdown("<div class='section-title'>ECONOMY vs WICKETS</div>", unsafe_allow_html=True)
        fig_b2 = px.scatter(
            bowl_filt,
            x="economy", y="wickets_taken",
            size="wickets_taken",
            hover_name="bowler",
            color="economy",
            color_continuous_scale=["#22c55e", "#facc15", "#ef4444"],
            labels={"economy": "Economy Rate", "wickets_taken": "Total Wickets"}
        )
        fig_b2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0", font_family="DM Sans",
            height=380, margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(showgrid=True, gridcolor="#1e293b"),
            yaxis=dict(showgrid=True, gridcolor="#1e293b"),
        )
        st.plotly_chart(fig_b2, use_container_width=True)

        # Bowler profile
        st.markdown("<div class='section-title'>BOWLER PROFILE</div>", unsafe_allow_html=True)
        selected_bowl = st.selectbox("Select Bowler", bowl_filt["bowler"].tolist())
        bowl_row = bowl_filt[bowl_filt["bowler"] == selected_bowl].iloc[0]
        
        b1, b2, b3, b4 = st.columns(4)
        b1.metric("Wickets", int(bowl_row["wickets_taken"]))
        b2.metric("Economy", f"{bowl_row['economy']:.2f}")
        b3.metric("Bowling Avg", f"{bowl_row['bowling_avg']:.1f}" 
                  if not pd.isna(bowl_row["bowling_avg"]) else "N/A")
        b4.metric("Overs Bowled", int(bowl_row["overs_bowled"]))

    # ─── HEAD-TO-HEAD TAB ────────────────────────────────────────────────────────
    with tab3:
        st.markdown("<div class='section-title'>BATSMAN vs BOWLER</div>", unsafe_allow_html=True)
        
        h2h_c1, h2h_c2 = st.columns(2)
        with h2h_c1:
            h2h_bat = st.selectbox("Batsman", BATSMEN, key="h2h_bat")
        with h2h_c2:
            h2h_bowl = st.selectbox("Bowler", BOWLERS, key="h2h_bowl")
        
        matchup = deliveries[
            (deliveries["batsman"] == h2h_bat) & (deliveries["bowler"] == h2h_bowl)
        ]
        
        if len(matchup) == 0:
            st.info("Not enough data for this matchup — try different players.")
        else:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Balls Faced", len(matchup))
            m2.metric("Runs Scored", int(matchup["batsman_runs"].sum()))
            m3.metric("Dismissals", int(matchup["is_wicket"].sum()))
            sr = matchup["batsman_runs"].sum() / max(len(matchup), 1) * 100
            m4.metric("Strike Rate", f"{sr:.1f}")
            
            # Runs distribution
            run_dist = matchup["batsman_runs"].value_counts().sort_index().reset_index()
            run_dist.columns = ["runs_off_ball", "count"]
            fig_h = px.bar(
                run_dist, x="runs_off_ball", y="count",
                color="runs_off_ball",
                color_continuous_scale=["#334155", "#f97316", "#facc15"],
                labels={"runs_off_ball": "Runs Off Ball", "count": "Times"},
                title=f"{h2h_bat} vs {h2h_bowl} — Ball Outcome Distribution"
            )
            fig_h.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#e2e8f0", font_family="DM Sans",
                height=300, margin=dict(l=10, r=10, t=40, b=10),
                coloraxis_showscale=False,
                xaxis=dict(showgrid=False, dtick=1),
                yaxis=dict(showgrid=True, gridcolor="#1e293b"),
            )
            st.plotly_chart(fig_h, use_container_width=True)
