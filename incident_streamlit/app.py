"""
SLA Incident Dashboard — Traveloka
Jalankan: streamlit run app.py
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
import plotly.graph_objects as go
from utils.style import inject_css, BLUE_PRIMARY, ORANGE, GREEN, RED, PLOTLY_LAYOUT
from utils.data_loader import load_ticket, get_model_metrics
from utils.sidebar import render_sidebar

st.set_page_config(
    page_title="SLA Dashboard · Traveloka",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()

TICKET  = load_ticket()
METRICS = get_model_metrics()

# ── Sidebar ───────────────────────────────────────────────────
render_sidebar(active_page="home")  # home → tidak muncul tombol back

# ── Hero ──────────────────────────────────────────────────────
st.markdown("""
<div style="background: linear-gradient(135deg, #003F8A 0%, #0064D2 60%, #0080FF 100%);
            border-radius: 20px; padding: 40px; margin-bottom: 28px;
            box-shadow: 0 8px 32px rgba(0,100,210,0.25);">
    <div style="display:flex; align-items:center; gap:16px; margin-bottom:12px">
        <span style="font-size:2.8rem">✈️</span>
        <div>
            <div style="font-size:1.9rem; font-weight:800; color:white; font-family:'Nunito',sans-serif; line-height:1.1">
                SLA Incident Dashboard
            </div>
            <div style="font-size:0.95rem; color:rgba(255,255,255,0.8); margin-top:4px">
                Traveloka · Machine Learning & Process Mining
            </div>
        </div>
    </div>
    <div style="color:rgba(255,255,255,0.85); font-size:0.92rem; max-width:720px; line-height:1.7">
        Dashboard analitik berbasis <b>Machine Learning</b> untuk monitoring, analisis bottleneck,
        dan prediksi risiko keterlambatan penyelesaian tiket insiden secara real-time.
    </div>
</div>
""", unsafe_allow_html=True)

# ── KPI Cards ─────────────────────────────────────────────────
total  = len(TICKET)
late   = int(TICKET["is_late"].sum())
normal = total - late
avg_d  = TICKET["duration_hours"].mean()

c1, c2, c3, c4 = st.columns(4, gap="medium")
for col, icon, val, label, color in [
    (c1, "🎫", f"{total:,}",    "Total Tiket",      BLUE_PRIMARY),
    (c2, "🟢", f"{normal:,}",   "Tiket Normal",     GREEN),
    (c3, "🔴", f"{late:,}",     "Tiket Terlambat",  RED),
    (c4, "⏱️", f"{avg_d:.1f}h", "Rata-rata Durasi", ORANGE),
]:
    with col:
        st.markdown(f"""
        <div class="tvlk-card">
            <div class="tvlk-metric-icon">{icon}</div>
            <div class="tvlk-metric-value" style="color:{color}">{val}</div>
            <div class="tvlk-metric-label">{label}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

# ── Mini Charts ───────────────────────────────────────────────
# BASE tidak mengandung xaxis/yaxis agar tidak konflik saat di-unpack
BASE = dict(
    font=dict(family="DM Sans, Nunito, sans-serif", color="#1A1A2E"),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
)

col_left, col_mid, col_right = st.columns([1.4, 1, 1], gap="medium")

with col_left:
    monthly = TICKET.groupby("month").size().reset_index(name="n")
    monthly_late = TICKET[TICKET["is_late"]==1].groupby("month").size().reset_index(name="late")
    monthly = monthly.merge(monthly_late, on="month", how="left").fillna(0)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["n"],
        name="Total", fill="tozeroy",
        line=dict(color=BLUE_PRIMARY, width=2.5),
        fillcolor="rgba(0,100,210,0.10)"
    ))
    fig.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["late"],
        name="Terlambat", fill="tozeroy",
        line=dict(color=RED, width=2, dash="dot"),
        fillcolor="rgba(230,57,70,0.08)"
    ))
    fig.update_layout(
        **BASE,
        height=240,
        margin=dict(t=8, b=8, l=8, r=8),
        legend=dict(orientation="h", y=1.18, x=0, bgcolor="rgba(0,0,0,0)"),
        yaxis_title="Tiket",
    )
    fig.update_xaxes(showticklabels=False, gridcolor="#E2E8F0", linecolor="#E2E8F0")
    fig.update_yaxes(gridcolor="#E2E8F0", linecolor="#E2E8F0")

    st.markdown('<div class="tvlk-chart-box"><div class="tvlk-chart-title">📈 Tren Tiket per Bulan</div>', unsafe_allow_html=True)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_mid:
    prio = TICKET["priority"].value_counts()
    fig = go.Figure(go.Pie(
        labels=prio.index, values=prio.values,
        hole=0.55,
        marker=dict(colors=[RED, ORANGE, GREEN], line=dict(color="white", width=2)),
        textinfo="label+percent", textfont_size=11,
    ))
    fig.update_layout(
        **BASE,
        height=240,
        margin=dict(t=8, b=8, l=8, r=8),
        showlegend=False,
        annotations=[dict(text=f"<b>{total:,}</b>", x=0.5, y=0.5, font_size=16, showarrow=False)]
    )

    st.markdown('<div class="tvlk-chart-box"><div class="tvlk-chart-title">🎯 Prioritas Tiket</div>', unsafe_allow_html=True)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    sla = TICKET.groupby("priority").agg(
        total=("Case ID","count"),
        terlambat=("is_late","sum")
    ).reset_index()
    sla["pct"] = sla["terlambat"] / sla["total"] * 100

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=sla["priority"], y=sla["pct"],
        marker=dict(color=[
            RED if p=="High" else ORANGE if p=="Medium" else GREEN
            for p in sla["priority"]
        ]),
        text=[f"{v:.0f}%" for v in sla["pct"]],
        textposition="outside",
    ))
    fig.update_layout(
        **BASE,
        height=240,
        margin=dict(t=8, b=8, l=8, r=8),
        showlegend=False,
        yaxis_title="% Terlambat",
    )
    fig.update_xaxes(gridcolor="#E2E8F0", linecolor="#E2E8F0")
    fig.update_yaxes(gridcolor="#E2E8F0", linecolor="#E2E8F0")

    st.markdown('<div class="tvlk-chart-box"><div class="tvlk-chart-title">⚠️ % Terlambat per Prioritas</div>', unsafe_allow_html=True)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

# ── Nav Cards ─────────────────────────────────────────────────
st.markdown("""
<div style="font-size:1.05rem;font-weight:700;color:#1A1A2E;margin-bottom:14px;font-family:'Nunito',sans-serif">
    📌 Jelajahi Dashboard
</div>""", unsafe_allow_html=True)

nav_pages = [
    ("📊", "Overview Dataset",    "pages/1_Overview.py",
     "Distribusi prioritas, jenis isu, SLA threshold, tren volume tiket.", "#0064D2"),
    ("🔄", "Alur Aktivitas",      "pages/2_Event_Log.py",
     "Frekuensi event, matriks transisi, eksplorasi tiket individual.",   "#0080FF"),
    ("⚠️", "Bottleneck Analysis", "pages/3_Bottleneck.py",
     "Transisi terlambat, heatmap keterlambatan, beban resolver.",        "#E63946"),
    ("🤖", "Prediksi AI",         "pages/4_Prediksi.py",
     "Evaluasi model ML, feature importance, prediksi tiket baru.",       "#7C3AED"),
]

cols = st.columns(4, gap="medium")
for col, (icon, title, path, desc, color) in zip(cols, nav_pages):
    with col:
        st.markdown(f"""
        <div class="tvlk-card" style="border-top:4px solid {color};padding:20px;text-align:center">
            <div style="font-size:2rem;margin-bottom:8px">{icon}</div>
            <div style="font-weight:700;font-size:0.95rem;color:#1A1A2E;
                        font-family:'Nunito',sans-serif;margin-bottom:8px">{title}</div>
            <div style="font-size:0.78rem;color:#64748B;line-height:1.5;margin-bottom:14px">{desc}</div>
        </div>""", unsafe_allow_html=True)
        if st.button(f"Buka →", key=f"btn_{title}", use_container_width=True):
            st.switch_page(path)

st.markdown("---")
st.markdown("""
<div style="text-align:center;color:#94A3B8;font-size:0.78rem;padding:8px 0">
    © 2026 Traveloka · SLA Incident Dashboard · Powered by Machine Learning
</div>""", unsafe_allow_html=True)