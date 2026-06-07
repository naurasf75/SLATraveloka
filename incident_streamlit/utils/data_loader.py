"""
utils/data_loader.py  –  loader data & model untuk Streamlit
Jika file CSV/PKL belum ada → data dummy otomatis agar app tetap bisa jalan.
"""

import warnings
import numpy as np
import pandas as pd
import streamlit as st
from pathlib import Path

warnings.filterwarnings("ignore")

BASE_DIR  = Path(__file__).resolve().parent.parent
DATA_DIR  = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"

# ──────────────────────────────────────────────────────────────────────────────
# DUMMY GENERATOR
# ──────────────────────────────────────────────────────────────────────────────

def _make_dummy_ticket(n: int = 1_500) -> pd.DataFrame:
    np.random.seed(42)
    priorities   = np.random.choice(["High","Medium","Low"], n, p=[0.3,0.5,0.2])
    issue_types  = np.random.choice(["Software","Hardware","Network","Access","Other"], n)
    channels     = np.random.choice(["Email","Phone","Portal","Chat"], n)
    variants     = np.random.choice([f"Variant {i}" for i in range(1,6)], n)
    resolvers    = [f"Team-{np.random.randint(1,6)}" for _ in range(n)]
    start_times  = pd.date_range("2023-01-01", periods=n, freq="3h")
    durations    = np.abs(np.random.lognormal(mean=3.5, sigma=1.2, size=n))

    df = pd.DataFrame({
        "Case ID":        [f"INC{str(i).zfill(5)}" for i in range(1, n+1)],
        "start_time":     start_times,
        "end_time":       start_times + pd.to_timedelta(durations, unit="h"),
        "n_events":       np.random.randint(1, 15, n),
        "priority":       priorities,
        "issue_type":     issue_types,
        "variant":        variants,
        "report_channel": channels,
        "reporter":       [f"User{np.random.randint(1,50)}" for _ in range(n)],
        "satisfaction":   np.random.choice([1,2,3,4,5], n),
        "duration_hours": durations,
        "escalated_l2":   np.random.randint(0,2,n),
        "escalated_l3":   np.random.randint(0,2,n),
        "reopened":       np.random.randint(0,2,n),
        "rejected":       np.random.randint(0,2,n),
        "create_hour":    start_times.hour,
        "create_dow":     start_times.dayofweek,
        "month":          start_times.to_period("M").astype(str),
        "Resolver":       resolvers,
    })
    thr = df.groupby("priority")["duration_hours"].quantile(0.75).to_dict()
    df["sla_threshold"] = df["priority"].map(thr)
    df["is_late"]       = (df["duration_hours"] > df["sla_threshold"]).astype(int)
    return df


def _make_mock_events(ticket: pd.DataFrame) -> pd.DataFrame:
    EVTS = ["Ticket Created","Assigned to L1","Escalates to L2",
            "Escalates to L3","Under Investigation","Waiting for User",
            "Solution Proposed","Resolved","Closed","Reopened","Rejected"]
    np.random.seed(42)
    rows = []
    for _, row in ticket.iterrows():
        n  = int(row.get("n_events", np.random.randint(2,8)))
        ev = [EVTS[0]] + list(np.random.choice(EVTS[1:-1],size=max(0,n-2),replace=True)) + [EVTS[-2]]
        t  = row["start_time"]
        for e in ev:
            rows.append({"Case ID": row["Case ID"], "Event": e,
                         "Timestamp": t, "is_late": row["is_late"],
                         "Resolver": row.get("Resolver","Team-1")})
            t += pd.to_timedelta(np.random.exponential(2), unit="h")
    return pd.DataFrame(rows)


# ──────────────────────────────────────────────────────────────────────────────
# CACHED LOADERS
# ──────────────────────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_ticket() -> pd.DataFrame:
    p = DATA_DIR / "ticket_clean.csv"
    if p.exists():
        df = pd.read_csv(p, parse_dates=["start_time","end_time"])
        if "create_hour" not in df.columns: df["create_hour"] = df["start_time"].dt.hour
        if "create_dow"  not in df.columns: df["create_dow"]  = df["start_time"].dt.dayofweek
        if "month"       not in df.columns: df["month"]       = df["start_time"].dt.to_period("M").astype(str)
        return df
    return _make_dummy_ticket()


@st.cache_data(show_spinner=False)
def load_events() -> pd.DataFrame:
    return _make_mock_events(load_ticket())


@st.cache_data(show_spinner=False)
def load_risk() -> pd.DataFrame:
    p = DATA_DIR / "risk_prediction.csv"
    if p.exists(): return pd.read_csv(p)
    return pd.DataFrame()


@st.cache_data(show_spinner=False)
def load_feature_importance() -> pd.DataFrame:
    p = DATA_DIR / "feature_importance.csv"
    if p.exists(): return pd.read_csv(p)
    return pd.DataFrame({
        "feature":    ["n_events","priority","create_hour","issue_type",
                       "escalated_l2","variant","report_channel","create_dow",
                       "escalated_l3","reopened","rejected"],
        "importance": [0.28,0.20,0.12,0.10,0.09,0.07,0.06,0.04,0.02,0.01,0.01],
        "label":      ["Jumlah Event","Prioritas","Jam Pembuatan","Jenis Isu",
                       "Eskalasi L2","Varian Proses","Saluran Laporan","Hari Pembuatan",
                       "Eskalasi L3","Dibuka Ulang","Ditolak"],
    })


@st.cache_data(show_spinner=False)
def load_roc() -> pd.DataFrame:
    p = DATA_DIR / "ROC.csv"
    if p.exists(): return pd.read_csv(p)
    fpr = np.linspace(0,1,100)
    tpr = np.clip(np.sort(fpr**0.4 + np.random.normal(0,0.02,100)),0,1)
    return pd.DataFrame({"fpr": fpr, "tpr": tpr})


@st.cache_data(show_spinner=False)
def load_cm() -> np.ndarray:
    p = DATA_DIR / "cm.csv"
    if p.exists(): return pd.read_csv(p, header=None).values
    return np.array([[350,50],[80,220]])


@st.cache_resource(show_spinner=False)
def load_model_encoders():
    """
    Load model dan encoders pakai joblib (lebih stabil lintas versi Python/sklearn).
    File yang dicari: models/incident_model.pkl dan models/encoders.pkl
    """
    try:
        import joblib
    except ImportError:
        st.warning("joblib tidak terinstall. Jalankan: pip install joblib")
        return None, None

    mp = MODEL_DIR / "incident_model.pkl"
    ep = MODEL_DIR / "encoders.pkl"

    if not mp.exists():
        st.info(f"ℹ️ Model tidak ditemukan di: {mp}")
        return None, None
    if not ep.exists():
        st.info(f"ℹ️ Encoders tidak ditemukan di: {ep}")
        return None, None

    try:
        model = joblib.load(mp)
        enc   = joblib.load(ep)
        return model, enc
    except Exception as e:
        st.warning(f"⚠️ Gagal load model: {e}")
        return None, None


def get_model_metrics() -> dict:
    risk = load_risk()
    if not risk.empty and "risk_score" in risk.columns and "is_late" in risk.columns:
        from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
        y_true = risk["is_late"]
        y_pred = (risk["risk_score"] >= 0.5).astype(int)
        try:
            return {
                "accuracy":  accuracy_score(y_true, y_pred),
                "precision": precision_score(y_true, y_pred, zero_division=0),
                "recall":    recall_score(y_true, y_pred, zero_division=0),
                "auc":       roc_auc_score(y_true, risk["risk_score"]),
            }
        except Exception:
            pass
    return {"accuracy":0.82,"precision":0.79,"recall":0.76,"auc":0.88}