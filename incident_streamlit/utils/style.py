"""
utils/style.py — Tema & komponen visual Traveloka
"""

import streamlit as st

BLUE_PRIMARY = "#0064D2"
BLUE_DARK    = "#003F8A"
BLUE_LIGHT   = "#E8F1FD"
ORANGE       = "#FF6B35"
GREEN        = "#00A651"
RED          = "#E63946"
GRAY_BG      = "#F5F7FA"
GRAY_TEXT    = "#64748B"
WHITE        = "#FFFFFF"

PLOTLY_LAYOUT = dict(
    font=dict(family="DM Sans, Nunito, sans-serif", color="#1A1A2E"),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    colorway=[BLUE_PRIMARY, ORANGE, GREEN, RED, "#8B5CF6", "#06B6D4"],
    margin=dict(t=32, b=16, l=8, r=8),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(gridcolor="#E2E8F0", linecolor="#E2E8F0"),
    yaxis=dict(gridcolor="#E2E8F0", linecolor="#E2E8F0"),
)

def apply_template(fig):
    fig.update_layout(**PLOTLY_LAYOUT)
    return fig


def inject_css():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700;800&family=Nunito:wght@400;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #003F8A 0%, #0064D2 60%, #0080FF 100%) !important;
    border-right: none !important;
    display: block !important;
    visibility: visible !important;
}
section[data-testid="stSidebar"] * { color: white !important; }

/* Tombol buka/tutup sidebar — support multi-versi Streamlit */
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarNavToggleButton"] {
    background-color: #0064D2 !important;
    border-radius: 0 8px 8px 0 !important;
    color: white !important;
    visibility: visible !important;
    opacity: 1 !important;
    display: flex !important;
    z-index: 999999 !important;
}
[data-testid="collapsedControl"]:hover,
[data-testid="stSidebarCollapsedControl"]:hover {
    background-color: #003F8A !important;
}

/* st.page_link di sidebar */
section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {
    background: rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    padding: 9px 14px !important;
    margin-bottom: 3px !important;
    font-weight: 500 !important;
    font-size: 0.9rem !important;
    transition: background 0.2s !important;
    color: white !important;
}
section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {
    background: rgba(255,255,255,0.20) !important;
}
section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"] {
    background: rgba(255,255,255,0.28) !important;
    font-weight: 700 !important;
}

/* ── Main ── */
.main .block-container {
    background: #F5F7FA;
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
    max-width: 1400px;
}

/* ── Metric card ── */
.tvlk-card {
    background: white;
    border-radius: 16px;
    padding: 22px 24px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(0,100,210,0.08);
    border: 1px solid #EDF2F7;
    transition: transform 0.2s, box-shadow 0.2s;
}
.tvlk-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 24px rgba(0,100,210,0.14);
}
.tvlk-metric-value {
    font-size: 2.1rem; font-weight: 800;
    font-family: 'Nunito', sans-serif;
    line-height: 1.1; margin-bottom: 4px;
}
.tvlk-metric-label {
    font-size: 0.82rem; font-weight: 500;
    color: #64748B; text-transform: uppercase; letter-spacing: 0.5px;
}
.tvlk-metric-icon { font-size: 1.6rem; margin-bottom: 8px; }

/* ── Section header ── */
.tvlk-section-header {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 20px; padding-bottom: 12px;
    border-bottom: 2px solid #E8F1FD;
}
.tvlk-section-title {
    font-size: 1.25rem; font-weight: 700;
    color: #1A1A2E; font-family: 'Nunito', sans-serif;
}
.tvlk-section-badge {
    background: #E8F1FD; color: #0064D2;
    font-size: 0.72rem; font-weight: 700;
    padding: 3px 10px; border-radius: 20px;
    text-transform: uppercase; letter-spacing: 0.5px;
}

/* ── Chart box ── */
.tvlk-chart-box {
    background: white; border-radius: 16px; padding: 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05), 0 2px 12px rgba(0,100,210,0.06);
    border: 1px solid #EDF2F7; margin-bottom: 20px;
}
.tvlk-chart-title {
    font-size: 0.9rem; font-weight: 700; color: #374151;
    margin-bottom: 12px; padding-bottom: 8px;
    border-bottom: 1px solid #F1F5F9;
}

/* ── Prediction cards ── */
.pred-card-risk {
    background: linear-gradient(135deg, #E63946, #C62B35);
    border-radius: 16px; padding: 28px; color: white;
    text-align: center; box-shadow: 0 8px 32px rgba(230,57,70,0.35);
}
.pred-card-safe {
    background: linear-gradient(135deg, #00A651, #007A3D);
    border-radius: 16px; padding: 28px; color: white;
    text-align: center; box-shadow: 0 8px 32px rgba(0,166,81,0.35);
}
.pred-score {
    font-size: 3rem; font-weight: 800;
    font-family: 'Nunito', sans-serif; line-height: 1;
}
.pred-label { font-size: 1.1rem; font-weight: 600; margin-top: 8px; opacity: 0.95; }

/* ── Sidebar logo ── */
.sidebar-logo-area  { text-align: center; padding: 24px 16px 20px; }
.sidebar-logo-title {
    font-size: 1.4rem; font-weight: 800;
    font-family: 'Nunito', sans-serif; color: white; letter-spacing: -0.3px;
}
.sidebar-logo-sub { font-size: 0.75rem; opacity: 0.75; margin-top: 2px; }

/* ── Tombol "Buka →" nav card ── */
section.main div[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #0064D2, #003F8A) !important;
    color: white !important; border: none !important;
    border-radius: 0 0 12px 12px !important;
    font-weight: 600 !important; font-size: 0.88rem !important;
    padding: 10px !important;
    transition: opacity 0.2s, transform 0.2s !important;
}
section.main div[data-testid="stButton"] > button:hover {
    opacity: 0.88 !important; transform: translateY(-1px) !important;
}

/* ── Progress ── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #0064D2, #0080FF) !important;
    border-radius: 4px !important;
}

/* ── Misc ── */
/* header TIDAK di-hide — kalau di-hide tombol toggle sidebar ikut hilang! */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
.stDeployButton { display: none; }
hr { border: none; border-top: 1px solid #E2E8F0; margin: 20px 0; }
.stDataFrame { border-radius: 12px; overflow: hidden; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #f1f1f1; }
::-webkit-scrollbar-thumb { background: #c0c0c0; border-radius: 3px; }
</style>
    """, unsafe_allow_html=True)


def section_header(icon: str, title: str, badge: str = ""):
    badge_html = f'<span class="tvlk-section-badge">{badge}</span>' if badge else ""
    st.markdown(f"""
    <div class="tvlk-section-header">
        <span style="font-size:1.4rem">{icon}</span>
        <span class="tvlk-section-title">{title}</span>
        {badge_html}
    </div>""", unsafe_allow_html=True)


def metric_card(col, icon, value, label, color=BLUE_PRIMARY):
    with col:
        st.markdown(f"""
        <div class="tvlk-card">
            <div class="tvlk-metric-icon">{icon}</div>
            <div class="tvlk-metric-value" style="color:{color}">{value}</div>
            <div class="tvlk-metric-label">{label}</div>
        </div>""", unsafe_allow_html=True)


def chart_box(title: str, fig, height: int = 380):
    st.markdown(f"""<div class="tvlk-chart-box">
    <div class="tvlk-chart-title">{title}</div>""", unsafe_allow_html=True)
    fig.update_layout(**PLOTLY_LAYOUT, height=height)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)