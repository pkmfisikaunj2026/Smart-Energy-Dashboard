import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit.components.v1 as components
import base64
import os
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# ============================================================
# CONFIG
# ============================================================
st.set_page_config(
    page_title="Smart Energy Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSV_URL = "https://docs.google.com/spreadsheets/d/1MKbQlw-aTrndUHuZboKmGqpet8Tk3iu_nbmJJOvqgFM/export?format=csv"
REFRESH_SECONDS = 30  
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

# auto-refresh yang BENAR (rerun script Streamlit secara berkala).
# Catatan: cara lama pakai <meta http-equiv="refresh"> TIDAK berfungsi di
# Streamlit karena Streamlit adalah single-page app yang dirender via
# JavaScript -- tag <meta> yang disisipkan lewat st.markdown tidak pernah
# dieksekusi browser, jadi halaman tidak pernah benar-benar reload.
st_autorefresh(interval=REFRESH_SECONDS * 1000, key="dashboard_autorefresh")


def img_to_base64(path: str):
    """Baca file gambar lokal dan ubah jadi data-URI base64 untuk dipasang di HTML."""
    if not os.path.exists(path):
        return None
    ext = os.path.splitext(path)[1].lstrip(".").lower()
    mime = "svg+xml" if ext == "svg" else ext
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()
    return f"data:image/{mime};base64,{encoded}"


def topbar_logos_html() -> str:
    """Tampilkan satu file logo gabungan dari /assets/logos.png.
    Kalau file belum ada, fallback ke emoji lama."""
    data_uri = img_to_base64(os.path.join(ASSETS_DIR, "logos.png"))
    if data_uri:
        return f'<img src="{data_uri}" style="height:38px; width:auto; object-fit:contain;">'
    return '<span style="font-size:22px;">🎓 🌱 🔆</span>'

# ============================================================
# STYLE (meniru tampilan dashboard: background navy gelap,
# card putih membulat, card biru gradasi, aksen kuning petir)
# ============================================================
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .stApp {
        background: linear-gradient(180deg, #0b1f4d 0%, #0a1a42 100%);
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1250px;
    }

    /* ---------- Top bar ---------- */
    .topbar {
        background: #ffffff;
        border-radius: 16px;
        padding: 10px 22px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 22px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.25);
    }
    .topbar-title {
        font-weight: 800;
        letter-spacing: 1px;
        color: #0b1f4d;
        font-size: 15px;
    }
    .topbar-badges {
        display: flex;
        gap: 8px;
        align-items: center;
        font-size: 22px;
    }

    /* ---------- Header row ---------- */
    .dash-title {
        color: #ffffff;
        font-size: 28px;
        font-weight: 800;
        margin: 0;
    }

    /* ---------- Generic card ---------- */
    .card {
        border-radius: 18px;
        padding: 20px 22px;
        height: 100%;
        box-shadow: 0 6px 18px rgba(0,0,0,0.25);
    }
    .card-blue {
        background: linear-gradient(160deg, #2f6fed 0%, #1948c9 100%);
        color: #ffffff;
    }
    .card-dark {
        background: radial-gradient(circle at 30% 20%, #16234d 0%, #0c1430 70%);
        color: #ffffff;
    }
    .card-white {
        background: #ffffff;
        color: #0b1f4d;
    }
    .card-soil {
        background: linear-gradient(160deg, #8a5a34 0%, #5b3a1f 60%, #3d2712 100%);
        color: #ffffff;
        position: relative;
        overflow: hidden;
    }
    .card-solar {
        background: linear-gradient(160deg, #bfe6f5 0%, #8fd1ec 55%, #eaf7fb 100%);
        color: #06304a;
        position: relative;
        overflow: hidden;
    }

    .card-label {
        font-size: 12px;
        opacity: 0.85;
        font-weight: 600;
        text-transform: none;
        margin-bottom: 2px;
    }
    .card-value {
        font-size: 22px;
        font-weight: 800;
        line-height: 1.1;
    }
    .card-value-lg {
        font-size: 34px;
        font-weight: 900;
    }
    .card-unit {
        font-size: 12px;
        font-weight: 500;
        opacity: 0.85;
    }

    .mini-icon {
        width: 26px;
        height: 26px;
        border-radius: 50%;
        background: rgba(255,255,255,0.15);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 13px;
        margin-bottom: 6px;
    }

    /* semua card di baris atas dipatok sama tinggi (ROW_H) */
    :root { --row-h: 232px; }

    .type-card {
        display: flex;
        flex-direction: column;
        justify-content: center;
        height: var(--row-h);
        box-sizing: border-box;
    }
    .type-card .card-label { font-size: 14px; }
    .type-card .type-value {
        font-size: 40px;
        font-weight: 900;
        margin-top: 10px;
        margin-bottom: 4px;
    }

    .metric-card {
        height: calc((var(--row-h) - 16px) / 2);
        box-sizing: border-box;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    .card-soil, .card-solar {
        height: var(--row-h);
        box-sizing: border-box;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    .donut-title {
        text-align: center;
        font-weight: 700;
        color: #0b1f4d;
        font-size: 15px;
        margin: 2px 0 0 0;
    }

    .solar-icon-wrap, .soil-icon-wrap {
        position: absolute;
        right: 10px;
        top: 8px;
        font-size: 26px;
        opacity: 0.9;
    }

    div[data-testid="stMetric"] {
        background: transparent;
    }

    /* ---------- Analytics section ---------- */
    .section-title {
        color: #ffffff;
        font-size: 30px;
        font-weight: 800;
        margin-bottom: 4px;
    }
    .section-subtitle {
        color: #ffffff;
        font-size: 20px;
        font-weight: 700;
        margin-top: 4px;
        margin-bottom: 14px;
    }
    .summary-label {
        color: #a9b8dc;
        font-size: 14px;
        font-weight: 500;
        margin-bottom: 4px;
    }
    .summary-value {
        color: #ffffff;
        font-size: 30px;
        font-weight: 800;
    }

    /* dataframe (Live Data) dark theme tweak */
    div[data-testid="stDataFrame"] {
        background: #0c1430;
        border-radius: 12px;
        padding: 6px;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATA LOADING
# ============================================================
@st.cache_data(ttl=REFRESH_SECONDS)
def load_data(url: str) -> pd.DataFrame:
    df = pd.read_csv(url)
    df.columns = [c.strip() for c in df.columns]

    # buang baris yang benar-benar kosong (tidak ada Date/Time)
    df = df.dropna(subset=["Date", "Time"], how="all")
    df = df[df["Date"].notna() & (df["Date"].astype(str).str.strip() != "")]

    numeric_cols = [
        "Voltage (V)", "Current (A)", "Active Power (W)", "Energy (kWh)",
        "Power Factor", "Reactive Power (VAR)", "Apparent Power (VA)",
        "Temp Tanah (°C)", "Humidity Tanah (%)",
        "Temp  Matahari (°C)", "Humidity Matahari (%)",
    ]
    for c in numeric_cols:
        if c in df.columns:
            # Sheet pakai koma sebagai desimal (format Indonesia), mis. "0,03".
            # pd.to_numeric butuh titik, jadi koma diganti titik dulu sebelum parsing.
            df[c] = (
                df[c].astype(str)
                .str.strip()
                .str.replace(".", "", regex=False)   # buang titik ribuan kalau ada
                .str.replace(",", ".", regex=False)   # koma -> titik desimal
            )
            df[c] = pd.to_numeric(df[c], errors="coerce")

    df["Timestamp"] = pd.to_datetime(
        df["Date"].astype(str).str.strip() + " " + df["Time"].astype(str).str.strip(),
        dayfirst=True, errors="coerce"
    )
    df = df.dropna(subset=["Timestamp"])
    df["Type"] = df["Type"].astype(str).str.strip().str.upper()
    df = df.sort_values("Timestamp")
    return df


def safe_last_valid(series: pd.Series, default=0.0):
    s = series.dropna()
    if s.empty:
        return default
    return s.iloc[-1]


def fmt(val, decimals=2):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "0"
    return f"{val:,.{decimals}f}"


def donut_chart(value_pct: float, color: str):
    value_pct = 0 if value_pct is None or np.isnan(value_pct) else max(0, min(100, value_pct))
    fig = go.Figure(data=[go.Pie(
        values=[value_pct, 100 - value_pct],
        hole=0.72,
        marker=dict(colors=[color, "#e8eef8"]),
        textinfo="none",
        sort=False,
        direction="clockwise",
    )])
    fig.update_layout(
        showlegend=False,
        margin=dict(t=6, b=6, l=6, r=6),
        height=210,
        annotations=[dict(
            text=f"<b>{value_pct:.1f}%</b>",
            x=0.5, y=0.5, font_size=22, showarrow=False, font_color="#0b1f4d"
        )],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def render_donut_card(title: str, value_pct: float, color: str):
    """Render judul + donut chart sebagai SATU card putih yang benar-benar
    menyatu (bukan div terpisah dari chart), pakai components.html supaya
    tidak pecah seperti sebelumnya."""
    fig = donut_chart(value_pct, color)
    plot_html = fig.to_html(
        include_plotlyjs="cdn",
        full_html=False,
        config={"displayModeBar": False},
        default_width="100%",
        default_height="210px",
    )
    card_html = f"""
    <div style="background:#ffffff; border-radius:18px; padding:14px 8px 6px 8px;
                box-shadow:0 6px 18px rgba(0,0,0,0.25); font-family:-apple-system,
                Segoe UI, Roboto, sans-serif; box-sizing:border-box;">
        <div style="text-align:center; font-weight:700; color:#0b1f4d;
                    font-size:15px; margin-bottom:0;">{title}</div>
        {plot_html}
    </div>
    """
    components.html(card_html, height=260, scrolling=False)


# ============================================================
# LOAD & GUARD
# ============================================================
try:
    df_all = load_data(CSV_URL)
except Exception as e:
    st.error(f"Gagal memuat data dari Google Sheets: {e}")
    st.stop()

if df_all.empty:
    st.warning("Belum ada data valid pada spreadsheet.")
    st.stop()

# ============================================================
# TOP BAR
# ============================================================
st.markdown(f"""
<div class="topbar">
    <div class="topbar-title">PKM RUMPUN FISIKA UNJ 2026</div>
    <div class="topbar-badges">
        {topbar_logos_html()}
    </div>
</div>
""", unsafe_allow_html=True)

# ============================================================
# HEADER + FILTER
# ============================================================
col_title, col_filter, col_btn = st.columns([5, 2, 1])
with col_title:
    st.markdown('<p class="dash-title">⚡ Smart Energy Dashboard</p>', unsafe_allow_html=True)
with col_filter:
    filter_option = st.selectbox(
        "Filter periode",
        ["Hari Ini", "Minggu Ini", "Bulan Ini", "Semua Data"],
        index=2,
        label_visibility="collapsed",
    )
with col_btn:
    st.button("🔍 Filter", use_container_width=True)

now = df_all["Timestamp"].max()
if filter_option == "Hari Ini":
    df = df_all[df_all["Timestamp"].dt.date == now.date()]
elif filter_option == "Minggu Ini":
    start = now - pd.Timedelta(days=7)
    df = df_all[df_all["Timestamp"] >= start]
elif filter_option == "Bulan Ini":
    df = df_all[(df_all["Timestamp"].dt.month == now.month) & (df_all["Timestamp"].dt.year == now.year)]
else:
    df = df_all

if df.empty:
    df = df_all  # fallback kalau filter kosong

# Dashboard ini hanya menampilkan data AC (DC dihapus sepenuhnya)
df = df[df["Type"] == "AC"]
if df.empty:
    st.warning("Belum ada data AC pada periode yang dipilih.")
    st.stop()

latest_type = df["Type"].iloc[-1] if not df.empty else "AC"
latest_row = df.iloc[-1]

voltage = safe_last_valid(df["Voltage (V)"])
current = safe_last_valid(df["Current (A)"])
active_power = safe_last_valid(df["Active Power (W)"])
energy = latest_row["Energy (kWh)"]
reactive_power = safe_last_valid(df["Reactive Power (VAR)"])
apparent_power = safe_last_valid(df["Apparent Power (VA)"])
power_factor = safe_last_valid(df["Power Factor"])
temp_tanah = safe_last_valid(df["Temp Tanah (°C)"])
hum_tanah = safe_last_valid(df["Humidity Tanah (%)"])
temp_matahari = safe_last_valid(df["Temp  Matahari (°C)"])
hum_matahari = safe_last_valid(df["Humidity Matahari (%)"])

# ============================================================
# ROW 1 : Type | Metrics | Soil Temp | Solar Temp
# ============================================================
c1, c2, c3, c4 = st.columns([1.1, 2.1, 1.3, 1.3])

with c1:
    st.markdown(f"""
    <div class="card card-blue type-card">
        <div class="card-label">Type</div>
        <div class="type-value">{latest_type}</div>
        <div class="card-unit">Update: {latest_row['Timestamp'].strftime('%d/%m/%Y %H:%M:%S')}</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    m1, m2, m3 = st.columns(3)
    metrics_left = [
        ("⚡", "Voltage (V)", fmt(voltage, 1)),
        ("🔌", "Current (A)", fmt(current, 2)),
        ("🔋", "Active Power (W)", fmt(active_power, 2)),
    ]
    metrics_right = [
        ("💡", "Energy (kWh)", fmt(energy, 3)),
        ("🔁", "Reactive Power (VAR)", fmt(reactive_power, 2)),
        ("📶", "Apparent Power (VA)", fmt(apparent_power, 2)),
    ]
    with m1:
        st.markdown(f"""
        <div class="card card-dark metric-card" style="margin-bottom:16px;">
            <div class="mini-icon">⚡</div>
            <div class="card-label">Voltage (V)</div>
            <div class="card-value">{fmt(voltage, 1)}</div>
        </div>""", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="card card-dark metric-card">
            <div class="mini-icon">🔌</div>
            <div class="card-label">Current (A)</div>
            <div class="card-value">{fmt(current, 2)}</div>
        </div>""", unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="card card-blue metric-card" style="margin-bottom:16px;">
            <div class="mini-icon">💡</div>
            <div class="card-label">Energy (kWh)</div>
            <div class="card-value">{fmt(energy,3)}</div>
        </div>""", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="card card-dark metric-card">
            <div class="mini-icon">🔋</div>
            <div class="card-label">Active Power (W)</div>
            <div class="card-value">{fmt(active_power,2)}</div>
        </div>""", unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="card card-dark metric-card" style="margin-bottom:16px;">
            <div class="mini-icon">🔁</div>
            <div class="card-label">Reactive Power (VAR)</div>
            <div class="card-value">{fmt(reactive_power,2)}</div>
        </div>""", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="card card-dark metric-card">
            <div class="mini-icon">📶</div>
            <div class="card-label">Apparent Power (VA)</div>
            <div class="card-value">{fmt(apparent_power,2)}</div>
        </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="card card-soil">
        <div class="soil-icon-wrap">🌱</div>
        <div class="card-label">Soil Temperature (°C)</div>
        <div class="card-value-lg">{fmt(temp_tanah,1)}°C</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="card card-solar">
        <div class="solar-icon-wrap">☀️🏠</div>
        <div class="card-label">Solar Temperature (°C)</div>
        <div class="card-value-lg">{fmt(temp_matahari,1)}°C</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)

# ============================================================
# ROW 2 : 3 Donut Charts
# ============================================================
d1, d2, d3 = st.columns(3)

pf_pct = power_factor * 100 if power_factor is not None and power_factor <= 1.5 else power_factor

with d1:
    render_donut_card("Power Factor", pf_pct, "#2f6fed")

with d2:
    render_donut_card("Soil Humidity (%)", hum_tanah, "#4c8dfb")

with d3:
    render_donut_card("Solar Humidity (%)", hum_matahari, "#1948c9")

st.markdown("<div style='height:34px'></div>", unsafe_allow_html=True)

# ============================================================
# ANALYTICS : Performance Summary + Live Data
# ============================================================
st.markdown('<p class="section-title">Analytics</p>', unsafe_allow_html=True)
st.markdown('<p class="section-subtitle">Performance Summary</p>', unsafe_allow_html=True)

avg_voltage = df["Voltage (V)"].dropna().mean()
avg_current = df["Current (A)"].dropna().mean()
total_energy = df["Energy (kWh)"].dropna().sum()

s1, s2, s3 = st.columns(3)
with s1:
    st.markdown(f"""
    <div class="summary-label">Average Voltage</div>
    <div class="summary-value">{fmt(avg_voltage, 2)}</div>
    """, unsafe_allow_html=True)
with s2:
    st.markdown(f"""
    <div class="summary-label">Average Current</div>
    <div class="summary-value">{fmt(avg_current, 2)}</div>
    """, unsafe_allow_html=True)
with s3:
    st.markdown(f"""
    <div class="summary-label">Total Energy</div>
    <div class="summary-value">{fmt(total_energy, 2)}</div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)
st.markdown('<p class="section-title" style="font-size:24px;">Live Data</p>', unsafe_allow_html=True)

live_cols = [
    "Date", "Time", "Type", "Voltage (V)", "Current (A)", "Active Power (W)",
    "Energy (kWh)", "Power Factor", "Reactive Power (VAR)", "Apparent Power (VA)",
    "Temp Tanah (°C)", "Humidity Tanah (%)", "Temp  Matahari (°C)", "Humidity Matahari (%)",
]
live_cols = [c for c in live_cols if c in df.columns]
df_live = df.sort_values("Timestamp", ascending=False)[live_cols].reset_index(drop=True)

st.dataframe(df_live, use_container_width=True, height=380)

st.markdown(f"""
<div style="text-align:center; color:#8ea0d0; font-size:12px; margin-top:18px;">
    Data terakhir diperbarui: {latest_row['Timestamp']} &nbsp;|&nbsp; Sumber: Google Sheets (live)
</div>
""", unsafe_allow_html=True)