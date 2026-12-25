# FILE: app.py
# FRONTEND (F1-F6) - Streamlit app.
# This file only shows things. Loading, cleaning, analysis and the model
# are done by the backend modules (loader, cleaner, B4, B5, B6).
import logging
import os
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from B4_analysis import Analyzer
from B5_pipeline import run_pipeline
from cleaner import clean_data
from loader import load_data
from story import build_story

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DEFAULT_FILE = Path(__file__).parent / "solar_home_energy_raw.csv"
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# ---------------------------------------------------------------- look and feel
# A warm editorial palette inspired by the reference website.
INK = "#33251D"
COCOA = "#4B382B"
COFFEE = "#6E5140"
CREAM = "#F5EFE5"
PAPER = "#FFFCF7"
SAND = "#E8D9C5"
GOLD = "#C58A43"
AMBER = "#E2A653"
OLIVE = "#78816A"
MUTED = "#88796B"
WHITE = "#FFFFFF"

SUN, ORANGE, TEAL, SKY, NAVY, GREY = GOLD, "#B96E3F", OLIVE, "#8FA9B0", INK, "#B8AA98"
WEATHER_COLORS = {"sunny": SUN, "partly_cloudy": SKY, "cloudy": GREY, "rainy": "#7892A6"}
WEATHER_LABELS = {"sunny": "Sunny", "partly_cloudy": "Partly cloudy",
                  "cloudy": "Cloudy", "rainy": "Rainy"}

plt.rcParams.update({
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": SAND, "axes.labelcolor": COCOA, "axes.titlecolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": "#EDE5DA", "grid.linewidth": 0.7,
    "axes.axisbelow": True, "font.size": 9, "legend.frameon": False,
    "figure.facecolor": PAPER, "axes.facecolor": PAPER,
})

st.set_page_config(page_title="Solara | Solar Home Energy", page_icon="☀️",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

:root { --ink:#33251D; --coffee:#4B382B; --cream:#F5EFE5;
        --paper:#FFFCF7; --sand:#E8D9C5; --gold:#C58A43; --muted:#88796B; }
.stApp { background:var(--cream); color:var(--ink); font-family:'DM Sans',sans-serif; }
.block-container { padding-top:1.4rem; padding-bottom:3rem; max-width:1440px; }
h1,h2,h3 { color:var(--ink); font-family:'Playfair Display',serif !important; }
p, label, .stMarkdown, .stCaption { color:var(--coffee); }
[data-testid="stSidebar"] { background:#EDE2D2; border-right:1px solid #DCCAB4; }
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color:var(--ink); font-family:'Playfair Display',serif !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:var(--coffee); }
.hero { background:#382A22; color:#F7EFE4; border-radius:24px; padding:34px 38px;
        margin:4px 0 24px; position:relative; overflow:hidden; }
.hero:after { content:""; position:absolute; width:300px; height:300px; right:-70px; top:-130px;
              border:1px solid rgba(232,201,156,.25); border-radius:50%;
              box-shadow:0 0 0 35px rgba(232,201,156,.04),0 0 0 75px rgba(232,201,156,.035); }
.eyebrow { color:#D9B98F; letter-spacing:3px; font-size:.68rem; font-weight:700; }
.hero h1 { color:#FFF8EF; font-family:'Playfair Display',serif !important;
           font-size:clamp(2.2rem,5vw,4.4rem); line-height:1.03; max-width:850px;
           margin:12px 0; letter-spacing:-1.5px; }
.hero p { color:#E4D5C3; font-size:1rem; max-width:720px; line-height:1.7; }
.hero-meta { display:flex; flex-wrap:wrap; gap:9px; margin-top:22px; }
.hero-chip { border:1px solid rgba(232,201,156,.35); color:#E8D7C2; border-radius:30px;
             padding:7px 13px; font-size:.75rem; }
.section-kicker { color:#A8783F; letter-spacing:2.5px; font-size:.68rem;
                  font-weight:700; text-transform:uppercase; margin-bottom:5px; }
.section-title { font-family:'Playfair Display',serif; color:var(--ink);
                 font-size:1.8rem; margin:0 0 5px; }
.section-copy { color:var(--muted); font-size:.9rem; margin-bottom:18px; }
.kpi { background:var(--paper); border:1px solid #E8DDCF; border-radius:17px;
       padding:18px 19px; min-height:112px; box-shadow:0 5px 18px rgba(66,46,30,.035); }
.kpi .label { font-size:.76rem; color:var(--muted); margin-bottom:9px; }
.kpi .value { font-family:'Playfair Display',serif; font-size:1.75rem;
              font-weight:600; color:var(--ink); line-height:1.1; }
.kpi .sub { font-size:.72rem; color:#A09283; margin-top:7px; }
.insight { background:#EDE2D2; border-left:3px solid var(--gold); border-radius:3px 12px 12px 3px;
           padding:13px 16px; margin:4px 0; color:var(--coffee); }
.result { background:#382A22; color:#FFF8EF; border-radius:18px;
          padding:24px 28px; margin-top:14px; border:1px solid #6D5542; }
.result .big { font-family:'Playfair Display',serif; font-size:2.7rem; font-weight:600; }
.stTabs [data-baseweb="tab-list"] { gap:8px; background:transparent; }
.stTabs [data-baseweb="tab"] { background:#E9DECF; border:1px solid #E1D2C0;
  border-radius:30px; padding:9px 19px; color:#6E5140; }
.stTabs [aria-selected="true"] { background:#382A22 !important; color:#FFF8EF !important; }
.stTabs [aria-selected="true"] p { color:#FFF8EF !important; }
.stButton > button, .stDownloadButton > button { border-radius:30px; border:1px solid #6E5140;
  background:#382A22; color:#FFF8EF; padding:.55rem 1.1rem; }
.stButton > button:hover, .stDownloadButton > button:hover { background:#6E5140; color:white; border-color:#6E5140; }
div[data-testid="stDataFrame"], div[data-testid="stTable"] { background:var(--paper); border-radius:12px; }
div[data-testid="stExpander"] { background:rgba(255,252,247,.65); border:1px solid #E8DDCF; border-radius:12px; }
.stSelectbox div[data-baseweb="select"], .stMultiSelect div[data-baseweb="select"] { background:var(--paper); }
hr { border-color:#E5D8C8; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)


def kpi(col, icon, label, value, accent, sub=""):
    col.markdown(
        f'<div class="kpi" style="border-left:6px solid {accent}">'
        f'<div class="label">{icon} {label}</div><div class="value">{value}</div>'
        f'<div class="sub">{sub}</div></div>', unsafe_allow_html=True)


def style_chart(ax, title, xlabel, ylabel):
    ax.set_title(title, fontsize=11, fontweight="bold", loc="left", pad=10)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)


def embed_html(html, height):
    """Show an HTML page in the app (new Streamlit: st.iframe, older: components.html)."""
    if hasattr(st, "iframe"):
        st.iframe(html.strip(), height=height)
    else:
        import streamlit.components.v1 as components
        components.html(html, height=height)


def show(fig):
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# ---------------------------------------------------------------- backend calls
@st.cache_data(show_spinner="Loading and cleaning data...")
def prepare_data(file_bytes, file_name):
    """Save the bytes to a temp file, then call backend loader + cleaner."""
    suffix = Path(file_name).suffix  # keep the extension so loader validation works
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(file_bytes)
        path = tmp.name
    try:
        raw = load_data(path)
        return len(raw), clean_data(raw)
    finally:
        os.remove(path)


@st.cache_resource(show_spinner="Training model...")
def train_model(clean_df, n_estimators):
    """Run the backend pipeline (analysis + Random Forest) on cleaned data."""
    return run_pipeline(clean_df, n_estimators=n_estimators, save_path=None)


# ---------------------------------------------------------------- sidebar: data
st.sidebar.title("☀️ Controls")
st.sidebar.subheader("1. Data")
source = st.sidebar.radio("Data source", ["Default dataset", "Upload CSV"])
if source == "Upload CSV":
    uploaded = st.sidebar.file_uploader("Upload a raw solar home energy CSV")
    if uploaded is None:
        st.info("Upload a CSV file in the sidebar, or switch to the default dataset.")
        st.stop()
    file_bytes, file_name = uploaded.getvalue(), uploaded.name
else:
    if not DEFAULT_FILE.exists():
        st.error(f"Default dataset not found: {DEFAULT_FILE.name}")
        st.stop()
    file_bytes, file_name = DEFAULT_FILE.read_bytes(), DEFAULT_FILE.name

try:
    raw_rows, df = prepare_data(file_bytes, file_name)
except (ValueError, FileNotFoundError) as error:
    logger.error("Data error: %s", error)
    st.error(f"Could not use this file: {error}")
    st.stop()

# ---------------------------------------------------------------- sidebar: controls
st.sidebar.subheader("2. Filters")
months = st.sidebar.slider("Months", 1, 12, (1, 12))
hours = st.sidebar.slider("Hours of day", 0, 23, (0, 23))
weather_options = sorted(df["weather_condition"].unique())
weather = st.sidebar.multiselect("Weather", weather_options, default=weather_options,
                                 format_func=lambda w: WEATHER_LABELS.get(w, w))
daytime_only = st.sidebar.checkbox("Daytime only (06:00 - 18:00)")

st.sidebar.subheader("3. Model")
n_trees = st.sidebar.slider("Trees in the Random Forest", 50, 300, 100, step=50)

# ---------------------------------------------------------------- hero banner
st.markdown(f"""
<div class="hero">
  <div class="eyebrow">SOLARA · ENERGY INTELLIGENCE</div>
  <h1>Power your home.<br>Understand your energy.</h1>
  <p>A clearer view of how your home produces, consumes and shares solar energy.
     Explore the data, discover patterns and estimate future solar production.</p>
  <div class="hero-meta">
    <span class="hero-chip">DATASET · {file_name}</span>
    <span class="hero-chip">CLEANED · {raw_rows:,} → {len(df):,} RECORDS</span>
    <span class="hero-chip">MACHINE LEARNING · RANDOM FOREST</span>
  </div>
</div>
""", unsafe_allow_html=True)
st.markdown('<div class="section-kicker">01 / YOUR ENERGY AT A GLANCE</div>'
            '<div class="section-title">The numbers behind your power.</div>'
            '<div class="section-copy">Use the controls on the left to explore a different slice of your dataset.</div>',
            unsafe_allow_html=True)


mask = (df["month"].between(*months) & df["hour"].between(*hours)
        & df["weather_condition"].isin(weather))
if daytime_only:
    mask &= df["is_daytime"] == 1
view = df[mask]
if view.empty:
    st.warning("No data matches these filters. Please widen them.")
    st.stop()

analyzer = Analyzer(view)  # backend does the statistics
tab_story, tab_overview, tab_charts, tab_model, tab_download = st.tabs(
    ["00  Solar day", "01  Overview", "02  Explore data", "03  Prediction studio", "04  Reports"])

# ---------------------------------------------------------------- scroll story
with tab_story:
    st.markdown('<div class="section-kicker">00 / A DAY OF SOLAR</div>'
                '<div class="section-title">Scroll to watch one day unfold.</div>'
                '<div class="section-copy">Scroll inside the box: the sun moves, the sky changes and your real '
                'hourly data draws itself, from 05:00 until night.</div>', unsafe_allow_html=True)
    full = Analyzer(df)  # the story uses all the data, not only the filtered view
    embed_html(build_story(full.hourly_profile(), full.summary(), GOLD, OLIVE), height=620)

# ---------------------------------------------------------------- overview
with tab_overview:
    summary = analyzer.summary()
    c1, c2, c3, c4 = st.columns(4)
    kpi(c1, "📅", "Hours in view", f"{len(view):,}", NAVY, "after your filters")
    kpi(c2, "☀️", "Solar produced", f"{summary['solar_kwh']:,.0f} kWh", SUN, "total in view")
    kpi(c3, "🏠", "Home consumption", f"{summary['consumption_kwh']:,.0f} kWh", ORANGE, "total in view")
    kpi(c4, "♻️", "Solar used at home", f"{summary['solar_used_at_home_percent']}%", TEAL,
        "rest is exported to the grid")

    hourly, monthly = analyzer.hourly_profile(), analyzer.monthly_totals()
    peak_hour = int(hourly["solar_production_kwh"].idxmax())
    best_month = MONTH_NAMES[int(monthly["solar_production_kwh"].idxmax()) - 1]
    st.write("")
    i1, i2 = st.columns(2)
    i1.markdown(f'<div class="insight">⏰ Solar output peaks around <b>{peak_hour}:00</b>.</div>',
                unsafe_allow_html=True)
    i2.markdown(f'<div class="insight">📈 The best month for solar is <b>{best_month}</b>.</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="section-kicker">DATA PROFILE</div><div class="section-title">Descriptive statistics</div>', unsafe_allow_html=True)
    st.dataframe(analyzer.describe())

    with st.expander("🔍 Outliers in solar production (IQR method)"):
        outliers = analyzer.outliers("solar_production_kwh")
        st.write(f"{len(outliers)} outlier rows found.")
        st.dataframe(outliers.head(100))

    with st.expander("🧼 Cleaned data preview"):
        st.dataframe(view.head(100))

# ---------------------------------------------------------------- charts
with tab_charts:
    st.markdown('<div class="section-kicker">02 / DISCOVER PATTERNS</div><div class="section-title">Explore your energy data</div><div class="section-copy">Six visual perspectives reveal when energy is produced, where it goes and which conditions matter.</div>', unsafe_allow_html=True)
    left, right = st.columns(2)

    # Chart 1 - line chart
    with left, st.container(border=True):
        fig, ax = plt.subplots(figsize=(6, 3.8))
        ax.plot(hourly.index, hourly["solar_production_kwh"], color=SUN, linewidth=2.5,
                marker="o", markersize=4, label="Solar production")
        ax.fill_between(hourly.index, hourly["solar_production_kwh"], color=SUN, alpha=0.18)
        ax.plot(hourly.index, hourly["household_consumption_kwh"], color=TEAL, linewidth=2.5,
                marker="s", markersize=4, label="Home consumption")
        style_chart(ax, "Solar production vs consumption by hour", "Hour of day", "Average energy (kWh)")
        ax.legend()
        show(fig)

    # Chart 2 - bar chart
    with right, st.container(border=True):
        fig, ax = plt.subplots(figsize=(6, 3.8))
        x = monthly.index.to_numpy()
        ax.bar(x - 0.2, monthly["solar_production_kwh"], width=0.4, color=SUN, label="Solar production")
        ax.bar(x + 0.2, monthly["household_consumption_kwh"], width=0.4, color=TEAL, label="Home consumption")
        ax.set_xticks(x)
        ax.set_xticklabels([MONTH_NAMES[m - 1] for m in x])
        style_chart(ax, "Monthly solar production vs consumption", "Month", "Total energy (kWh)")
        ax.legend()
        show(fig)

    left, right = st.columns(2)

    # Chart 3 - scatter plot (dropdown)
    with left, st.container(border=True):
        x_col = st.selectbox("Scatter: compare solar production with",
                             ["irradiance_wm2", "temperature_c", "cloud_cover_pct"])
        sample = view.sample(min(len(view), 2000), random_state=1)
        fig, ax = plt.subplots(figsize=(6, 3.6))
        for name, group in sample.groupby("weather_condition"):
            ax.scatter(group[x_col], group["solar_production_kwh"], s=10, alpha=0.6,
                       color=WEATHER_COLORS.get(name, GREY), label=name.replace("_", " ").title())
        style_chart(ax, f"Solar production vs {x_col}", x_col, "Solar production (kWh)")
        ax.legend(title="Weather")
        show(fig)

    # Chart 4 - histogram (dropdown + slider)
    with right, st.container(border=True):
        h_col = st.selectbox("Histogram: column",
                             ["solar_production_kwh", "household_consumption_kwh",
                              "temperature_c", "cloud_cover_pct"])
        bins = st.slider("Number of bins", 5, 60, 25)
        fig, ax = plt.subplots(figsize=(6, 3.3))
        ax.hist(view[h_col], bins=bins, color=ORANGE, edgecolor="white", alpha=0.9, label="Readings")
        ax.axvline(view[h_col].mean(), color=NAVY, linestyle="--", linewidth=1.8, label="Mean")
        style_chart(ax, f"Distribution of {h_col}", h_col, "Number of hours")
        ax.legend()
        show(fig)

    left, right = st.columns(2)

    # Chart 5 - grouped bar chart of appliances
    with left, st.container(border=True):
        appliances = analyzer.appliance_by_time_of_day()
        fig, ax = plt.subplots(figsize=(6, 3.8))
        appliances.plot(kind="bar", ax=ax, rot=0, width=0.8,
                        color=[SUN, ORANGE, TEAL, SKY, "#8B5CF6"])
        style_chart(ax, "Appliance use by time of day", "Time of day", "Average energy (kWh)")
        ax.legend(title="Appliance", fontsize=7, ncol=2)
        show(fig)

    # Chart 6 - correlation heatmap
    with right, st.container(border=True):
        corr = analyzer.correlation()
        fig, ax = plt.subplots(figsize=(6, 3.8))
        ax.grid(False)
        image = ax.imshow(corr, cmap="RdYlBu_r", vmin=-1, vmax=1)
        ax.set_xticks(range(len(corr.columns)))
        ax.set_yticks(range(len(corr.columns)))
        ax.set_xticklabels(corr.columns, rotation=45, ha="right", fontsize=7)
        ax.set_yticklabels(corr.columns, fontsize=7)
        for i in range(len(corr)):
            for j in range(len(corr)):
                ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=6.5)
        fig.colorbar(image, ax=ax, label="Correlation")
        ax.set_title("Correlation between numeric columns", fontsize=11, fontweight="bold",
                     loc="left", pad=10)
        show(fig)

# ---------------------------------------------------------------- model
result = train_model(df, n_trees)  # trained on all cleaned data, not only the filtered view
metrics = result["results"]
with tab_model:
    st.markdown('<div class="section-kicker">03 / MACHINE LEARNING</div><div class="section-title">Solar prediction studio</div><div class="section-copy">Estimate solar production using weather and time-based inputs.</div>', unsafe_allow_html=True)
    m1, m2, m3 = st.columns(3)
    kpi(m1, "🎯", "R² score (test set)", f"{metrics['r2']}", TEAL, "1.0 = perfect")
    kpi(m2, "📏", "Mean absolute error", f"{metrics['mae']} kWh", ORANGE, "average miss per hour")
    kpi(m3, "🌲", "Trees", f"{n_trees}", SUN, "change in the sidebar")
    st.caption("Inputs: hour, month, temperature, cloud cover and weather. Trained on 80% of the data "
               "and tested on the other 20%. Grid import/export are not used because they would leak the answer.")

    y_test, pred = metrics["y_test"], metrics["pred"]
    pick = pd.DataFrame({"actual": y_test, "predicted": pred}).sample(
        min(len(y_test), 1500), random_state=1)
    with st.container(border=True):
        fig, ax = plt.subplots(figsize=(7, 3.8))
        ax.scatter(pick["actual"], pick["predicted"], s=10, alpha=0.5, color=TEAL, label="Test hours")
        top = max(pick["actual"].max(), pick["predicted"].max())
        ax.plot([0, top], [0, top], color=ORANGE, linestyle="--", linewidth=2, label="Perfect prediction")
        style_chart(ax, "Actual vs predicted solar production", "Actual (kWh)", "Predicted (kWh)")
        ax.legend()
        show(fig)

    st.markdown('<div class="section-title">Try your own scenario</div><div class="section-copy">Adjust the conditions and ask the trained model to estimate solar output.</div>', unsafe_allow_html=True)
    with st.container(border=True):
        p1, p2, p3 = st.columns(3)
        hour = p1.slider("Hour", 0, 23, 12)
        month = p1.slider("Month", 1, 12, 6)
        temp = p2.slider("Temperature (°C)", float(df["temperature_c"].min()),
                         float(df["temperature_c"].max()), float(df["temperature_c"].median()))
        cloud = p2.slider("Cloud cover (%)", 0, 100, 30)
        weather_in = p3.selectbox("Weather", weather_options,
                                  format_func=lambda w: WEATHER_LABELS.get(w, w))
        if st.button("⚡ Predict solar production", type="primary"):
            try:
                value = result["trainer"].predict(hour, month, temp, cloud, weather_in)
                st.markdown(
                    f'<div class="result"><div>Predicted solar production</div>'
                    f'<div class="big">{value:.2f} kWh</div>'
                    f'<div>Typical error ± {metrics["mae"]} kWh · R² = {metrics["r2"]}</div></div>',
                    unsafe_allow_html=True)
            except (ValueError, KeyError) as error:
                logger.error("Prediction failed: %s", error)
                st.error(f"Prediction failed: {error}")

# ---------------------------------------------------------------- download
with tab_download:
    st.markdown('<div class="section-kicker">04 / TAKE YOUR RESULTS</div><div class="section-title">Reports & downloads</div><div class="section-copy">Export the cleaned dataset or a compact summary of your analysis.</div>', unsafe_allow_html=True)
    report = pd.DataFrame({
        "item": ["rows in raw file", "rows after cleaning", "solar_kwh", "consumption_kwh",
                 "solar_used_at_home_percent", "model_r2", "model_mae_kwh"],
        "value": [raw_rows, len(df), summary["solar_kwh"], summary["consumption_kwh"],
                  summary["solar_used_at_home_percent"], metrics["r2"], metrics["mae"]],
    })
    d1, d2 = st.columns(2)
    with d1, st.container(border=True):
        st.markdown("**🧼 Cleaned data**")
        st.caption(f"{len(df):,} rows, ready for analysis.")
        st.download_button("Download cleaned data (CSV)", df.to_csv(index=False).encode("utf-8"),
                           file_name="solar_data_clean.csv", mime="text/csv")
    with d2, st.container(border=True):
        st.markdown("**📄 Summary report**")
        st.caption("Key totals and model scores.")
        st.download_button("Download summary report (CSV)", report.to_csv(index=False).encode("utf-8"),
                           file_name="summary_report.csv", mime="text/csv")
    st.dataframe(report, hide_index=True)
