# pages/2_Event_Log.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import load_ticket, load_events
from utils.style import inject_css, BLUE_PRIMARY, BLUE_DARK, apply_template, section_header, chart_box
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Event Log · SLA Dashboard", page_icon="🔄", layout="wide")
inject_css()
render_sidebar(active_page="eventlog")  # ← tambah ini

TICKET = load_ticket()
EVENTS = load_events()

section_header("🔄", "Alur Aktivitas & Event Log", "Process Mining")

# ── Frekuensi aktivitas ───────────────────────────────────────
ev_cnt = EVENTS["Event"].value_counts().reset_index()
ev_cnt.columns = ["Aktivitas", "Frekuensi"]
ev_cnt = ev_cnt.sort_values("Frekuensi")

fig = px.bar(ev_cnt, x="Frekuensi", y="Aktivitas", orientation="h",
             color="Frekuensi",
             color_continuous_scale=[[0,"#E8F1FD"],[0.5,"#4DA3E8"],[1,BLUE_PRIMARY]],
             text="Frekuensi")
fig.update_traces(textposition="outside")
fig.update_layout(coloraxis_showscale=False, yaxis_title="")
chart_box("Frekuensi Setiap Aktivitas dalam Event Log", fig, 380)

# ── Matriks transisi ──────────────────────────────────────────
ev_s = EVENTS.sort_values(["Case ID","Timestamp"]).copy()
ev_s["next_event"] = ev_s.groupby("Case ID")["Event"].shift(-1)
trans = (ev_s.dropna(subset=["next_event"])
         .groupby(["Event","next_event"]).size().reset_index(name="count"))
pivot = trans.pivot(index="Event", columns="next_event", values="count").fillna(0)

fig = px.imshow(pivot,
                color_continuous_scale=[[0,"#F0F7FF"],[0.5,"#4DA3E8"],[1,BLUE_DARK]],
                aspect="auto",
                labels={"x":"Aktivitas Berikutnya","y":"Aktivitas Saat Ini","color":"Frekuensi"})
chart_box("Matriks Transisi Aktivitas (Process Map)", fig, 460)

# ── Eksplorasi tiket individual ───────────────────────────────
st.markdown("""<div class="tvlk-chart-box">
<div class="tvlk-chart-title">🔍 Eksplorasi Tiket Individual</div>""", unsafe_allow_html=True)

sample_ids = TICKET["Case ID"].sample(min(500, len(TICKET)), random_state=1).tolist()
col_sel, _ = st.columns([2, 3])
with col_sel:
    chosen = st.selectbox("Pilih Case ID", options=sample_ids)

if chosen:
    row  = TICKET[TICKET["Case ID"] == chosen].iloc[0]
    evts = EVENTS[EVENTS["Case ID"] == chosen].sort_values("Timestamp")
    is_late = int(row["is_late"])

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Case ID",    chosen)
    c2.metric("Prioritas",  row["priority"])
    c3.metric("Durasi",     f"{row['duration_hours']:.1f} jam")
    c4.metric("SLA",        f"{row.get('sla_threshold', '—')}")
    c5.metric("Status",     "🔴 Terlambat" if is_late else "🟢 Normal")

    st.dataframe(evts[["Timestamp","Event","Resolver"]].reset_index(drop=True),
                 use_container_width=True, hide_index=True)

st.markdown("</div>", unsafe_allow_html=True)