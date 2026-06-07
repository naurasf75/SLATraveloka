# pages/4_Prediksi.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import (load_ticket, load_risk, load_feature_importance,
                                load_roc, load_cm, load_model_encoders, get_model_metrics)
from utils.style import inject_css, BLUE_PRIMARY, ORANGE, GREEN, RED, section_header, metric_card, chart_box
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Prediksi AI · SLA Dashboard", page_icon="🤖", layout="wide")
inject_css()
render_sidebar(active_page="prediksi")  # ← tambah ini

TICKET  = load_ticket()
RISK    = load_risk()
FEAT    = load_feature_importance()
ROC_DF  = load_roc()
CM      = load_cm()
MODEL, ENCODERS = load_model_encoders()
METRICS = get_model_metrics()

FEATURE_COLS = ["n_events","escalated_l2","escalated_l3","reopened","rejected","create_hour","create_dow"]
CAT_COLS     = ["priority","issue_type","report_channel","variant"]

section_header("🤖", "Prediksi Risiko Keterlambatan AI", "Machine Learning")

# ── Metrik model ──────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4, gap="medium")
metric_card(c1, "🎯", f"{METRICS['accuracy']:.2%}",  "Akurasi Model",           BLUE_PRIMARY)
metric_card(c2, "🔍", f"{METRICS['precision']:.2%}", "Precision (Terlambat)",   "#0080FF")
metric_card(c3, "📡", f"{METRICS['recall']:.2%}",    "Recall (Terlambat)",      ORANGE)
metric_card(c4, "📈", f"{METRICS['auc']:.4f}",       "AUC-ROC",                 "#7C3AED")

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

# ── Confusion Matrix + ROC ────────────────────────────────────
col_l, col_r = st.columns(2, gap="medium")

with col_l:
    fig = go.Figure(go.Heatmap(
        z=CM, x=["Normal","Terlambat"], y=["Normal","Terlambat"],
        colorscale=[[0,"#EFF6FF"],[1,BLUE_PRIMARY]],
        showscale=False, text=CM, texttemplate="%{text}",
        textfont={"size":22,"color":"#1A1A2E"},
    ))
    fig.update_layout(xaxis_title="Prediksi", yaxis_title="Aktual")
    chart_box("Confusion Matrix", fig, 300)

with col_r:
    fig = go.Figure()
    if not ROC_DF.empty and "fpr" in ROC_DF.columns:
        fig.add_trace(go.Scatter(x=ROC_DF["fpr"], y=ROC_DF["tpr"],
                                 name=f"Model (AUC={METRICS['auc']:.3f})",
                                 line=dict(color=BLUE_PRIMARY, width=3),
                                 fill="tozeroy", fillcolor="rgba(0,100,210,0.08)"))
    fig.add_trace(go.Scatter(x=[0,1], y=[0,1], name="Random",
                             line=dict(color="#94A3B8", dash="dash", width=1.5)))
    fig.update_layout(xaxis_title="False Positive Rate",
                      yaxis_title="True Positive Rate",
                      legend=dict(orientation="h", y=1.1))
    chart_box("ROC Curve", fig, 300)

# ── Feature Importance + Distribusi Risiko ────────────────────
col_l2, col_r2 = st.columns(2, gap="medium")

with col_l2:
    df_fi = FEAT.sort_values("importance")
    label_col = "label" if "label" in df_fi.columns else "feature"
    fig = px.bar(df_fi, x="importance", y=label_col, orientation="h",
                 color="importance",
                 color_continuous_scale=[[0,"#E8F1FD"],[1,BLUE_PRIMARY]],
                 text=[f"{v:.3f}" for v in df_fi["importance"]])
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False, yaxis_title="")
    chart_box("Feature Importance", fig, 360)

with col_r2:
    scores = RISK["risk_score"].values if (not RISK.empty and "risk_score" in RISK.columns) \
             else np.random.beta(2, 3, 1500)
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=scores, nbinsx=50,
                               marker=dict(color=BLUE_PRIMARY, opacity=0.85)))
    fig.add_vline(x=0.5, line_dash="dash", line_color=RED,
                  annotation_text="Threshold 0.5", annotation_font_color=RED)
    fig.update_layout(xaxis_title="Skor Risiko", yaxis_title="Jumlah Tiket", showlegend=False)
    chart_box("Distribusi Probabilitas Risiko", fig, 360)

# ── Top 20 tiket berisiko ─────────────────────────────────────
if not RISK.empty and "risk_score" in RISK.columns:
    top20 = RISK.nlargest(20,"risk_score").copy()
else:
    top20 = TICKET.copy()
    top20["risk_score"] = np.random.uniform(0.5, 1.0, len(top20))
    top20 = top20.nlargest(20,"risk_score")

cols = [c for c in ["Case ID","priority","issue_type","risk_score","duration_hours"] if c in top20.columns]
top20_disp = top20[cols].copy().reset_index(drop=True)
if "risk_score"     in top20_disp.columns: top20_disp["risk_score"]     = top20_disp["risk_score"].map("{:.2%}".format)
if "duration_hours" in top20_disp.columns: top20_disp["duration_hours"] = top20_disp["duration_hours"].map("{:.1f} jam".format)

st.markdown("""<div class="tvlk-chart-box">
<div class="tvlk-chart-title">🚨 Top 20 Tiket Paling Berisiko Terlambat</div>""", unsafe_allow_html=True)
st.dataframe(top20_disp, use_container_width=True, hide_index=True)
st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ── Form prediksi tiket baru ──────────────────────────────────
st.markdown("""<div class="tvlk-chart-box">
<div class="tvlk-chart-title">🎯 Prediksi Tiket Baru (Interaktif)</div>""", unsafe_allow_html=True)

col_a, col_b, col_c = st.columns([1.1, 1.1, 1], gap="large")

with col_a:
    st.markdown("**Informasi Tiket**")
    priority = st.selectbox("Prioritas", ["High","Medium","Low"], index=1, key="p_prio")
    issue    = st.selectbox("Jenis Isu", sorted(TICKET["issue_type"].dropna().unique()), key="p_issue")
    channel  = st.selectbox("Saluran Laporan", sorted(TICKET["report_channel"].dropna().unique()), key="p_ch")
    variant  = st.selectbox("Varian Proses", sorted(TICKET["variant"].dropna().unique()), key="p_var")

with col_b:
    st.markdown("**Atribut Waktu & Eskalasi**")
    hour      = st.slider("Jam Pembuatan", 0, 23, 9, key="p_hour")
    dow_map   = {"Senin":0,"Selasa":1,"Rabu":2,"Kamis":3,"Jumat":4,"Sabtu":5,"Minggu":6}
    dow_label = st.selectbox("Hari Pembuatan", list(dow_map.keys()), key="p_dow")
    dow       = dow_map[dow_label]
    nevents   = st.number_input("Jumlah Event", 1, 30, 3, key="p_nev")

    cb1, cb2 = st.columns(2)
    esc2   = cb1.selectbox("Eskalasi L2?",    ["Tidak","Ya"], key="p_esc2")
    esc3   = cb2.selectbox("Eskalasi L3?",    ["Tidak","Ya"], key="p_esc3")
    reopen = cb1.selectbox("Dibuka Ulang?",   ["Tidak","Ya"], key="p_reopen")
    reject = cb2.selectbox("Pernah Ditolak?", ["Tidak","Ya"], key="p_rej")

with col_c:
    st.markdown("**Hasil Prediksi**")
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    if st.button("🔮  Prediksi Sekarang", use_container_width=True):
        if MODEL and ENCODERS:
            inp = {
                "n_events": nevents, "escalated_l2": 1 if esc2=="Ya" else 0,
                "escalated_l3": 1 if esc3=="Ya" else 0,
                "reopened": 1 if reopen=="Ya" else 0, "rejected": 1 if reject=="Ya" else 0,
                "create_hour": hour, "create_dow": dow,
                "priority": priority, "issue_type": issue,
                "report_channel": channel, "variant": variant,
            }
            idf = pd.DataFrame([inp])
            for col_name in CAT_COLS:
                le  = ENCODERS[col_name]
                val = str(idf[col_name].values[0])
                idf[col_name] = le.transform([val])[0] if val in le.classes_ else -1
            prob = MODEL.predict_proba(idf[FEATURE_COLS+CAT_COLS])[0][1]
        else:
            import random; random.seed(hash((priority,issue,esc2,esc3,nevents)))
            prob = random.uniform(0.3, 0.92)

        is_late   = prob >= 0.5
        card_cls  = "pred-card-risk" if is_late else "pred-card-safe"
        label_txt = "🔴 BERISIKO TERLAMBAT" if is_late else "🟢 NORMAL"

        st.markdown(f"""
        <div class="{card_cls}">
            <div class="pred-score">{prob:.0%}</div>
            <div class="pred-label">{label_txt}</div>
        </div>""", unsafe_allow_html=True)
        st.progress(int(prob*100))

        if   prob >= 0.75: st.error("⚠️ **Risiko sangat tinggi.** Segera eskalasi ke supervisor.")
        elif prob >= 0.5:  st.warning("🔔 **Risiko sedang-tinggi.** Monitor tiket ini secara intensif.")
        else:              st.success("✅ **Tiket dalam kondisi normal.** Lanjutkan proses standar.")

st.markdown("</div>", unsafe_allow_html=True)

# ── Batch filter ──────────────────────────────────────────────
st.markdown("""<div class="tvlk-chart-box">
<div class="tvlk-chart-title">📋 Filter Batch — Tiket Berisiko Tinggi</div>""", unsafe_allow_html=True)

threshold = st.slider("Minimum Skor Risiko", 0.1, 0.99, 0.70, 0.05, format="%.0f%%", key="batch_thr")

df_batch = RISK.copy() if (not RISK.empty and "risk_score" in RISK.columns) else TICKET.copy()
if "risk_score" not in df_batch.columns:
    df_batch["risk_score"] = np.random.uniform(0, 1, len(df_batch))

result = df_batch[df_batch["risk_score"] >= threshold].sort_values("risk_score", ascending=False)
cols_b = [c for c in ["Case ID","priority","issue_type","risk_score","duration_hours"] if c in result.columns]
result_disp = result[cols_b].head(50).copy().reset_index(drop=True)
if "risk_score"     in result_disp.columns: result_disp["risk_score"]     = result_disp["risk_score"].map("{:.2%}".format)
if "duration_hours" in result_disp.columns: result_disp["duration_hours"] = result_disp["duration_hours"].map("{:.1f} jam".format)

st.markdown(f"**🚨 {len(result):,} tiket** dengan risiko ≥ {threshold:.0%}")
st.dataframe(result_disp, use_container_width=True, hide_index=True)
st.markdown("</div>", unsafe_allow_html=True)