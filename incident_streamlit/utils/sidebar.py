"""
utils/sidebar.py — Sidebar shared untuk semua halaman
Panggil: from utils.sidebar import render_sidebar
"""

import streamlit as st
from pathlib import Path


def render_sidebar(active_page: str = ""):
    """
    Render sidebar Traveloka di halaman mana pun.
    active_page: nama halaman aktif (opsional, untuk highlight menu)
    """
    # Lazy import agar tidak circular
    from utils.data_loader import load_ticket, get_model_metrics
    from utils.style import BLUE_PRIMARY, ORANGE, GREEN, RED

    TICKET  = load_ticket()
    METRICS = get_model_metrics()

    with st.sidebar:
        logo_path = Path(__file__).resolve().parent.parent / "assets" / "traveloka.png"
        st.markdown('<div class="sidebar-logo-area">', unsafe_allow_html=True)
        if logo_path.exists():
            st.image(str(logo_path), width=140)
        else:
            st.markdown('<div style="font-size:2.4rem;margin-bottom:4px">✈️</div>', unsafe_allow_html=True)
            st.markdown('<div class="sidebar-logo-title">Traveloka</div>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-logo-sub">SLA Incident Dashboard</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("---")

        st.markdown(
            '<p style="font-size:0.7rem;opacity:0.6;letter-spacing:1px;'
            'text-transform:uppercase;margin-bottom:8px">Menu</p>',
            unsafe_allow_html=True,
        )

        # Tombol Back ke Beranda (tampil jika bukan di Beranda)
        if active_page and active_page != "home":
            if st.button("← Kembali ke Beranda", use_container_width=True, key="btn_back"):
                st.switch_page("app.py")
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

        st.page_link("app.py",               label="🏠  Beranda")
        st.page_link("pages/1_Overview.py",  label="📊  Overview Dataset")
        st.page_link("pages/2_Event_Log.py", label="🔄  Alur Aktivitas")
        st.page_link("pages/3_Bottleneck.py",label="⚠️  Bottleneck Analysis")
        st.page_link("pages/4_Prediksi.py",  label="🤖  Prediksi AI")

        st.markdown("---")

        late_pct = TICKET["is_late"].mean() * 100
        st.markdown(f"""
        <div style="padding:14px;background:rgba(255,255,255,0.12);border-radius:12px">
            <div style="font-size:0.7rem;opacity:0.7;text-transform:uppercase;
                        letter-spacing:0.5px;margin-bottom:10px">Statistik Cepat</div>
            <div style="display:flex;justify-content:space-between;margin-bottom:6px">
                <span style="font-size:0.82rem;opacity:0.85">Total Tiket</span>
                <span style="font-weight:700">{len(TICKET):,}</span>
            </div>
            <div style="display:flex;justify-content:space-between;margin-bottom:6px">
                <span style="font-size:0.82rem;opacity:0.85">Terlambat</span>
                <span style="font-weight:700;color:#FFB347">{late_pct:.1f}%</span>
            </div>
            <div style="display:flex;justify-content:space-between">
                <span style="font-size:0.82rem;opacity:0.85">AUC-ROC</span>
                <span style="font-weight:700;color:#7FDBCA">{METRICS['auc']:.3f}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown(
            '<div style="font-size:0.68rem;opacity:0.55;text-align:center">'
            "© 2025 Traveloka · ML Team</div>",
            unsafe_allow_html=True,
        )