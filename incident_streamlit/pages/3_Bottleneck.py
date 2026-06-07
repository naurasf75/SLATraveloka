# pages/3_Bottleneck.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import load_ticket, load_events
from utils.style import inject_css, BLUE_PRIMARY, ORANGE, GREEN, RED, section_header, chart_box
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Bottleneck · SLA Dashboard", page_icon="⚠️", layout="wide")
inject_css()
render_sidebar(active_page="bottleneck")

TICKET = load_ticket()
EVENTS = load_events()

section_header("⚠️", "Bottleneck Analysis", "SLA Risk")

# ── Hitung waktu tunggu antar aktivitas ───────────────────────
ev_w = EVENTS.sort_values(["Case ID","Timestamp"]).copy()
ev_w["prev_event"] = ev_w.groupby("Case ID")["Event"].shift(1)
ev_w["prev_time"]  = ev_w.groupby("Case ID")["Timestamp"].shift(1)
ev_w["wait_hours"] = (ev_w["Timestamp"] - ev_w["prev_time"]).dt.total_seconds() / 3600

# Pastikan kolom is_late ada — pakai dari EVENTS kalau sudah ada, merge dari TICKET kalau belum
if "is_late" not in ev_w.columns:
    ticket_slim = TICKET[["Case ID","is_late"]].drop_duplicates("Case ID")
    ev_w = ev_w.merge(ticket_slim, on="Case ID", how="left")

# Bersihkan suffix _x/_y kalau merge bikin duplikat kolom
for _col in list(ev_w.columns):
    if _col.endswith("_x"):
        _base = _col[:-2]
        ev_w.rename(columns={_col: _base}, inplace=True)
        if f"{_base}_y" in ev_w.columns:
            ev_w.drop(columns=[f"{_base}_y"], inplace=True)

ev_w = ev_w.dropna(subset=["prev_event","wait_hours"])
ev_w = ev_w[ev_w["wait_hours"] >= 0]

# is_late: isi NaN dengan 0, pastikan tipe int
if "is_late" in ev_w.columns:
    ev_w["is_late"] = ev_w["is_late"].fillna(0).astype(int)
else:
    ev_w["is_late"] = 0

wait_agg = (ev_w.groupby(["prev_event","Event"])["wait_hours"]
            .mean().reset_index()
            .rename(columns={"prev_event":"Dari","Event":"Ke","wait_hours":"Tunggu (jam)"})
            .sort_values("Tunggu (jam)", ascending=False).head(20))
wait_agg["Transisi"] = wait_agg["Dari"] + "  →  " + wait_agg["Ke"]

fig = px.bar(wait_agg, x="Tunggu (jam)", y="Transisi", orientation="h",
             color="Tunggu (jam)",
             color_continuous_scale=[[0,"#FFF5F5"],[0.5,"#FC8181"],[1,RED]],
             text="Tunggu (jam)")
fig.update_traces(texttemplate="%{text:.2f}h", textposition="outside")
fig.update_layout(coloraxis_showscale=False, yaxis_title="")
chart_box("🔴 Top 20 Transisi Bottleneck (Waktu Tunggu Terlama)", fig, 520)

# ── Durasi per tahap + heatmap ────────────────────────────────
col_l, col_r = st.columns([1.3, 1], gap="medium")

with col_l:
    stage_late = ev_w.groupby(["Event","is_late"])["wait_hours"].mean().reset_index()
    stage_late["Status"] = stage_late["is_late"].map({0:"Normal",1:"Terlambat"})
    fig = px.bar(stage_late, x="Event", y="wait_hours", color="Status", barmode="group",
                 color_discrete_map={"Normal": GREEN, "Terlambat": RED},
                 labels={"Event":"Aktivitas","wait_hours":"Rata-rata Tunggu (jam)"})
    fig.update_layout(xaxis_tickangle=-30, legend=dict(orientation="h", y=1.1))
    chart_box("Durasi per Tahap: Terlambat vs Normal", fig, 380)

with col_r:
    hm = TICKET[TICKET["is_late"]==1].groupby(["create_hour","create_dow"]).size().reset_index(name="count")
    pivot = hm.pivot(index="create_dow", columns="create_hour", values="count").fillna(0)
    day_labels = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
    pivot.index = [day_labels[i] for i in pivot.index if i < 7]
    fig = px.imshow(pivot, color_continuous_scale=[[0,"#FFF5F5"],[1,RED]],
                    aspect="auto",
                    labels={"x":"Jam","y":"Hari","color":"Terlambat"})
    chart_box("Heatmap: Tiket Terlambat (Jam vs Hari)", fig, 380)

# ── Eskalasi + Resolver ───────────────────────────────────────
col_l2, col_r2 = st.columns(2, gap="medium")

with col_l2:
    esc = TICKET.groupby("priority").agg(
        total=("Case ID","count"), eskalasi=("escalated_l2","sum")).reset_index()
    esc["pct"] = esc["eskalasi"] / esc["total"] * 100
    fig = px.bar(esc, x="priority", y="pct",
                 color="priority",
                 color_discrete_map={"High":RED,"Medium":ORANGE,"Low":GREEN},
                 text=[f"{v:.1f}%" for v in esc["pct"]],
                 labels={"priority":"Prioritas","pct":"% Eskalasi L2"})
    fig.update_traces(textposition="outside")
    fig.update_layout(showlegend=False)
    chart_box("Tingkat Eskalasi L2 per Prioritas", fig, 300)

with col_r2:
    res = (EVENTS.groupby("Resolver").size()
           .reset_index(name="n")
           .sort_values("n", ascending=False).head(12))
    fig = px.bar(res, x="n", y="Resolver", orientation="h",
                 color="n",
                 color_continuous_scale=[[0,"#EDE9FE"],[1,"#7C3AED"]],
                 text="n")
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False, yaxis_title="")
    chart_box("Beban Kerja Resolver (Top 12)", fig, 300)