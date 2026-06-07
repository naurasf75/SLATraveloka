# ✈️ SLA Incident Dashboard — Traveloka
**Streamlit · Machine Learning · Incident Management**

---

## 📁 Struktur Folder

```
incident_dashboard/
├── app.py                        ← Entry point utama
├── requirements.txt
├── .streamlit/
│   └── config.toml               ← Tema warna Traveloka
├── assets/
│   └── traveloka.png             ← Logo (taruh di sini)
├── data/
│   ├── ticket_clean.csv          ← Data tiket hasil preprocessing
│   ├── risk_prediction.csv       ← Skor risiko semua tiket
│   ├── feature_importance.csv    ← Bobot fitur model
│   ├── ROC.csv                   ← Data kurva ROC
│   └── cm.csv                    ← Confusion matrix (2×2, tanpa header)
├── models/
│   ├── incident_model.pkl        ← RandomForestClassifier
│   └── encoders.pkl              ← Dict LabelEncoder per kolom
└── utils/
    ├── __init__.py
    └── data_loader.py            ← Semua fungsi load data & model
```

> ⚡ **Data belum ada?** Tidak masalah — dashboard otomatis generate **data dummy** agar langsung bisa dipreview.

---

## 🚀 Cara Jalankan

### 1. Install dependencies
```bash
cd incident_dashboard
pip install -r requirements.txt
```

### 2. Jalankan
```bash
streamlit run app.py
```

Buka browser → **http://localhost:8501**

---

## 📤 Export Data dari Google Colab

Tambahkan cell ini di **akhir notebook Colab** (setelah training selesai):

```python
import pickle, os
os.makedirs("data", exist_ok=True)
os.makedirs("models", exist_ok=True)

# ── CSV files ──
ticket.to_csv("data/ticket_clean.csv", index=False)

df_p[["Case ID","risk_score","is_late","priority","duration_hours","issue_type"]] \
    .to_csv("data/risk_prediction.csv", index=False)

IMPORTANCES.assign(label=IMPORTANCES["feature"].map({
    'n_events':'Jumlah Event','priority':'Prioritas',
    'create_hour':'Jam Pembuatan','issue_type':'Jenis Isu',
    'escalated_l2':'Eskalasi L2','variant':'Varian Proses',
    'report_channel':'Saluran Laporan','create_dow':'Hari Pembuatan',
    'escalated_l3':'Eskalasi L3','reopened':'Dibuka Ulang','rejected':'Ditolak',
})).to_csv("data/feature_importance.csv", index=False)

pd.DataFrame({"fpr": FPR, "tpr": TPR}).to_csv("data/ROC.csv", index=False)
pd.DataFrame(CM).to_csv("data/cm.csv", index=False, header=False)

# ── Model & encoders ──
with open("models/incident_model.pkl","wb") as f: pickle.dump(clf, f)
with open("models/encoders.pkl","wb") as f:       pickle.dump(ENCODERS, f)

print("✅ Semua file siap!")

# ── Download as zip ──
import shutil
shutil.make_archive("incident_dashboard_export","zip",".")
from google.colab import files
files.download("incident_dashboard_export.zip")
```

Copy isi folder ke dalam project ini, lalu `streamlit run app.py`.

---

## 📋 Format File Data

### `ticket_clean.csv` — kolom wajib:
| Kolom | Tipe | Keterangan |
|-------|------|------------|
| `Case ID` | string | ID tiket |
| `start_time` | datetime | Waktu tiket dibuat |
| `end_time` | datetime | Waktu tiket selesai |
| `duration_hours` | float | Lama penyelesaian |
| `priority` | string | High / Medium / Low |
| `is_late` | int | 1=Terlambat, 0=Normal |
| `n_events` | int | Jumlah event dalam tiket |
| `issue_type` | string | Jenis isu |
| `report_channel` | string | Saluran laporan |
| `variant` | string | Varian proses |
| `escalated_l2` | int | 1 jika eskalasi L2 |
| `escalated_l3` | int | 1 jika eskalasi L3 |
| `reopened` | int | 1 jika dibuka ulang |
| `rejected` | int | 1 jika ditolak |

---

## 🖥️ Halaman Dashboard

| Halaman | Fitur Utama |
|---------|-------------|
| **📊 Overview** | KPI cards, distribusi prioritas & isu, SLA threshold, tren bulanan |
| **🔄 Alur Aktivitas** | Frekuensi event, matriks transisi, eksplorasi tiket individual |
| **⚠️ Bottleneck** | Top 20 transisi lambat, heatmap keterlambatan, eskalasi, beban resolver |
| **🤖 Prediksi AI** | Evaluasi model, feature importance, prediksi tiket baru, batch filter |
