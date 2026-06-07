# pages/1_Overview.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from utils.data_loader import load_ticket
from utils.style import inject_css, BLUE_PRIMARY, ORANGE, GREEN, RED, BLUE_DARK, apply_template, section_header, metric_card, chart_box
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Overview · SLA Dashboard", page_icon="📊", layout="wide")
inject_css()
render_sidebar(active_page="overview")  # ← tambah ini

TICKET = load_ticket()

# ── Metrik utama ──────────────────────────────────────────────
total_tickets = len(TICKET)
total_events  = int(TICKET["n_events"].sum()) if "n_events" in TICKET.columns else 0
late_pct      = TICKET["is_late"].mean() * 100
avg_dur       = TICKET["duration_hours"].mean()
thresholds    = TICKET.groupby("priority")["duration_hours"].quantile(0.75).to_dict()

section_header("📊", "Overview Dataset", "Ringkasan")

c1, c2, c3, c4 = st.columns(4, gap="medium")
metric_card(c1, "🎫", f"{total_tickets:,}",  "Total Tiket",      BLUE_PRIMARY)
metric_card(c2, "📋", f"{total_events:,}",   "Total Event",      "#0080FF")
metric_card(c3, "⚠️", f"{late_pct:.1f}%",    "Tiket Terlambat",  RED)
metric_card(c4, "⏱️", f"{avg_dur:.1f}h",     "Rata-rata Durasi", ORANGE)

st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

# ── Pie + Bar ─────────────────────────────────────────────────
col_l, col_r = st.columns([1, 1.4], gap="medium")

with col_l:
    prio_cnt = TICKET["priority"].value_counts()
    fig = go.Figure(go.Pie(
        labels=prio_cnt.index, values=prio_cnt.values, hole=0.52,
        marker=dict(colors=[BLUE_PRIMARY, ORANGE, GREEN],
                    line=dict(color="white", width=2)),
        textinfo="label+percent", textfont_size=12,
    ))
    fig.update_layout(showlegend=False, annotations=[dict(
        text=f"<b>{total_tickets:,}</b><br><span style='font-size:10px'>tiket</span>",
        x=0.5, y=0.5, font_size=14, showarrow=False
    )])
    chart_box("Distribusi Prioritas Tiket", fig, 320)

with col_r:
    issue_cnt = TICKET["issue_type"].value_counts().sort_values()
    fig = px.bar(x=issue_cnt.values, y=issue_cnt.index, orientation="h",
                 color=issue_cnt.values,
                 color_continuous_scale=[[0,"#E8F1FD"],[1,BLUE_PRIMARY]],
                 text=issue_cnt.values)
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Jumlah Tiket")
    chart_box("Distribusi Jenis Isu", fig, 320)

# ── Durasi + SLA ──────────────────────────────────────────────
col_l2, col_r2 = st.columns([1.6, 1], gap="medium")

with col_l2:
    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=["Distribusi Durasi (jam)", "Status per Prioritas"])
    fig.add_trace(go.Histogram(x=TICKET["duration_hours"], nbinsx=55,
                               marker_color=BLUE_PRIMARY, opacity=0.8, name="Durasi"),
                  row=1, col=1)
    for val, color, label in [(0, GREEN, "Normal"), (1, RED, "Terlambat")]:
        sub = TICKET[TICKET["is_late"]==val].groupby("priority").size().reset_index(name="n")
        fig.add_trace(go.Bar(x=sub["priority"], y=sub["n"], name=label,
                             marker_color=color, text=sub["n"], textposition="outside"),
                      row=1, col=2)
    fig.update_layout(barmode="group")
    chart_box("Durasi & Status Tiket per Prioritas", fig, 360)

with col_r2:
    st.markdown("""<div class="tvlk-chart-box">
    <div class="tvlk-chart-title">⏱️ Ambang Batas SLA (P75)</div>""", unsafe_allow_html=True)
    for p, v in sorted(thresholds.items()):
        badge_color = {"High": RED, "Medium": ORANGE, "Low": GREEN}.get(p, "#64748B")
        pct_late = TICKET[TICKET["priority"]==p]["is_late"].mean()*100
        st.markdown(f"""
        <div style="display:flex;align-items:center;justify-content:space-between;
                    padding:12px 0;border-bottom:1px solid #F1F5F9">
            <div style="display:flex;align-items:center;gap:10px">
                <span style="background:{badge_color};color:white;padding:3px 10px;
                             border-radius:8px;font-size:0.78rem;font-weight:700">{p}</span>
            </div>
            <div style="text-align:right">
                <div style="font-weight:700;color:#1A1A2E">{v:.1f} jam</div>
                <div style="font-size:0.72rem;color:{badge_color}">{pct_late:.0f}% terlambat</div>
            </div>
        </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ── Tren bulanan ──────────────────────────────────────────────
monthly = TICKET.groupby("month").size().reset_index(name="n_tickets")
monthly_late = TICKET[TICKET["is_late"]==1].groupby("month").size().reset_index(name="n_late")
monthly = monthly.merge(monthly_late, on="month", how="left").fillna(0)

fig = go.Figure()
fig.add_trace(go.Scatter(x=monthly["month"], y=monthly["n_tickets"], name="Total Tiket",
                         fill="tozeroy", line=dict(color=BLUE_PRIMARY, width=2.5),
                         fillcolor="rgba(0,100,210,0.10)"))
fig.add_trace(go.Scatter(x=monthly["month"], y=monthly["n_late"], name="Terlambat",
                         fill="tozeroy", line=dict(color=RED, width=2, dash="dot"),
                         fillcolor="rgba(230,57,70,0.07)"))
fig.update_layout(xaxis_title="Bulan", yaxis_title="Jumlah Tiket",
                  legend=dict(orientation="h", y=1.12))
chart_box("📈 Volume Tiket Baru per Bulan (Total vs Terlambat)", fig, 280)