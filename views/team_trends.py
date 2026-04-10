"""pages/team_trends.py — Team performance trends and comparative analytics."""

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
    <div style='padding: 1.5rem 0 0.5rem;'>
        <p class='main-header'>TEAM TRENDS</p>
        <p class='sub-header'>Season-on-Season Performance · Win Rates · Matchup History</p>
    </div>
    """, unsafe_allow_html=True)

    matches = load_matches()
    deliveries = load_deliveries()

    # --- Team Selector ---
    sel_teams = st.multiselect(
        "Select Teams to Compare",
        TEAMS,
        default=["Mumbai Indians", "Chennai Super Kings", "Royal Challengers Bangalore"]
    )
    if not sel_teams:
        st.warning("Please select at least one team.")
        return

    # --- Win Rate by Season ---
    st.markdown("<div class='section-title'>WIN RATE BY SEASON</div>", unsafe_allow_html=True)
    
    season_team_wins = []
    for team in sel_teams:
        for season in sorted(matches["season"].unique()):
            season_df = matches[matches["season"] == season]
            played = season_df[(season_df["team1"] == team) | (season_df["team2"] == team)]
            won = played[played["winner"] == team]
            win_rate = len(won) / max(len(played), 1) * 100
            season_team_wins.append({
                "team": team, "season": season, "win_rate": round(win_rate, 1),
                "wins": len(won), "matches": len(played)
            })
    
    wr_df = pd.DataFrame(season_team_wins)
    
    fig = go.Figure()
    for team in sel_teams:
        t_df = wr_df[wr_df["team"] == team]
        fig.add_trace(go.Scatter(
            x=t_df["season"], y=t_df["win_rate"],
            mode="lines+markers",
            name=team,
            line=dict(color=TEAM_COLORS.get(team, "#f97316"), width=2.5),
            marker=dict(size=7),
            hovertemplate="<b>%{text}</b><br>Season %{x}<br>Win Rate: %{y:.1f}%<extra></extra>",
            text=[team] * len(t_df)
        ))
    
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0", font_family="DM Sans",
        height=380, margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(showgrid=True, gridcolor="#1e293b", dtick=2, title="Season"),
        yaxis=dict(showgrid=True, gridcolor="#1e293b", title="Win Rate (%)", range=[0, 100]),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#334155", borderwidth=1),
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- Overall Win Stats ---
    st.markdown("<div class='section-title'>OVERALL PERFORMANCE COMPARISON</div>", unsafe_allow_html=True)
    
    team_stats = []
    for team in sel_teams:
        played = matches[(matches["team1"] == team) | (matches["team2"] == team)]
        won = played[played["winner"] == team]
        win_pct = len(won) / max(len(played), 1) * 100
        
        # Avg runs scored
        team_del = deliveries[deliveries["batting_team"] == team]
        avg_score = team_del.groupby("match_id")["batsman_runs"].sum().mean()
        
        team_stats.append({
            "Team": team,
            "Matches": len(played),
            "Wins": len(won),
            "Win %": round(win_pct, 1),
            "Avg Score": round(avg_score, 1) if not np.isnan(avg_score) else 0,
        })
    
    stats_df = pd.DataFrame(team_stats).set_index("Team")
    st.dataframe(stats_df, use_container_width=True)

    # --- Radar Chart ---
    st.markdown("<div class='section-title'>TEAM STRENGTHS RADAR</div>", unsafe_allow_html=True)
    st.caption("Normalized across all teams. Higher = better.")
    
    categories = ["Win Rate", "Avg Score", "Matches Played"]
    all_stats = []
    for team in TEAMS:
        played = matches[(matches["team1"] == team) | (matches["team2"] == team)]
        won = played[played["winner"] == team]
        t_del = deliveries[deliveries["batting_team"] == team]
        avg_sc = t_del.groupby("match_id")["batsman_runs"].sum().mean() or 0
        all_stats.append({
            "team": team,
            "win_rate": len(won) / max(len(played), 1) * 100,
            "avg_score": avg_sc,
            "matches": len(played),
        })
    
    all_df = pd.DataFrame(all_stats)
    # Normalize 0-1
    for col in ["win_rate", "avg_score", "matches"]:
        all_df[col + "_n"] = (all_df[col] - all_df[col].min()) / \
                              (all_df[col].max() - all_df[col].min() + 1e-9)
    
    fig_r = go.Figure()
    for team in sel_teams:
        row = all_df[all_df["team"] == team].iloc[0]
        vals = [row["win_rate_n"], row["avg_score_n"], row["matches_n"]]
        vals += [vals[0]]  # close the polygon
        
        fig_r.add_trace(go.Scatterpolar(
            r=vals,
            theta=categories + [categories[0]],
            name=team,
            fill="toself",
            fillcolor="rgba({},{},{},0.2)".format(
    int(TEAM_COLORS.get(team, "#f97316")[1:3], 16),
    int(TEAM_COLORS.get(team, "#f97316")[3:5], 16),
    int(TEAM_COLORS.get(team, "#f97316")[5:7], 16)
),
            line=dict(color=TEAM_COLORS.get(team, "#f97316"), width=2),
            hovertemplate="<b>%{theta}</b>: %{r:.2f}<extra></extra>"
        ))
    
    fig_r.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 1],
                            tickfont=dict(color="#64748b"), gridcolor="#334155"),
            angularaxis=dict(tickfont=dict(color="#e2e8f0"), gridcolor="#334155"),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0", font_family="DM Sans",
        height=420, margin=dict(l=30, r=30, t=30, b=30),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig_r, use_container_width=True)

    # --- Head-to-Head Matrix ---
    st.markdown("<div class='section-title'>HEAD-TO-HEAD MATRIX</div>", unsafe_allow_html=True)
    
    h2h_mat = pd.DataFrame(0, index=sel_teams, columns=sel_teams)
    for _, row in matches.iterrows():
        if row["team1"] in sel_teams and row["team2"] in sel_teams:
            if row["winner"] in sel_teams:
                h2h_mat.loc[row["winner"], 
                             row["team2"] if row["winner"] == row["team1"] else row["team1"]] += 1
    
    fig_h = px.imshow(
        h2h_mat, text_auto=True,
        color_continuous_scale=["#0f172a", "#f97316"],
        labels=dict(x="Lost To", y="Team (Won)", color="Wins"),
        aspect="auto"
    )
    fig_h.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0", font_family="DM Sans",
        height=350, margin=dict(l=10, r=10, t=10, b=10),
        coloraxis_colorbar=dict(tickfont=dict(color="#e2e8f0")),
    )
    st.plotly_chart(fig_h, use_container_width=True)

    # --- Scoring Phases ---
    st.markdown("<div class='section-title'>SCORING BY PHASE</div>", unsafe_allow_html=True)
    
    phase_data = []
    for team in sel_teams:
        t_del = deliveries[deliveries["batting_team"] == team].copy()
        t_del["phase"] = pd.cut(t_del["over"], bins=[-1, 5, 14, 19],
                                 labels=["Powerplay\n(1–6)", "Middle\n(7–15)", "Death\n(16–20)"])
        phase_runs = t_del.groupby("phase")["batsman_runs"].mean().reset_index()
        phase_runs["team"] = team
        phase_data.append(phase_runs)
    
    phase_df = pd.concat(phase_data)
    
    fig_p = px.bar(
        phase_df, x="phase", y="batsman_runs",
        color="team", barmode="group",
        color_discrete_map=TEAM_COLORS,
        labels={"batsman_runs": "Avg Runs/Ball", "phase": "Game Phase"},
        text_auto=".2f"
    )
    fig_p.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0", font_family="DM Sans",
        height=340, margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#1e293b"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig_p, use_container_width=True)
