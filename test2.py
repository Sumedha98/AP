import streamlit as st
import pandas as pd
import plotly.express as px
import json

# -------------------------------------------------
# PAGE CONFIG (Must be first)
# -------------------------------------------------
# -------------------------------------------------
# GLOBAL BACKGROUND COLOR
# -------------------------------------------------
st.markdown("""
<style>
.stApp {
    background-color: #f5f7fa;
}
[data-testid="stSidebar"] {
    background-color: #e5e7eb;
}
</style>
""", unsafe_allow_html=True)

st.set_page_config(
    page_title="India's State-wise Air Pollution Crisis Platform",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------------------------
# CORPORATE HEADER BANNER
# -------------------------------------------------
st.markdown("""
<div style='background: linear-gradient(90deg, #1f2937, #111827);
            padding:14px;
            border-radius:12px;
            text-align:center;
            font-size:15px;
            font-weight:600;
            color:white;
            letter-spacing:0.5px;
            margin-bottom:20px;
            box-shadow: 0px 4px 12px rgba(0,0,0,0.4);'>
India ESG Risk Intelligence Platform™ | Group No: III | Trimester III | AY 2025–26
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------
# DARK THEME CSS
# -------------------------------------------------
st.markdown("""
<style>
.main-title {font-size:34px; font-weight:700;}
.metric-card {
    background:#1c1f26;
    padding:16px;
    border-radius:10px;
    text-align:center;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🇮🇳 India ESG Risk Intelligence Platform</div>', unsafe_allow_html=True)
st.markdown("Pollution Analysis | Policy Simulation | ESG Strategy Engine")

st.markdown("""
### Platform Overview

This ESG Intelligence Platform provides a state-level assessment of environmental, agricultural, health, 
and economic vulnerability driven by air pollution indicators.

**Core Components:**
- **CSI (Crop Susceptibility Index)**
- **HSI (Health Susceptibility Index)**
- **EII (Economic Impact Index)**
- **Composite ESG Score (Dynamic Weight-Based Index)**

The scenario simulation module enables *policy stress-testing* under varying pollution reduction assumptions.
""")

st.markdown("---")

# -------------------------------------------------
# FAST DATA LOADING (Cached)
# -------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data():
    df = pd.read_csv("master.csv")
    df.columns = df.columns.str.strip()
    return df

@st.cache_resource(show_spinner=False)
def load_geojson():
    with open("india.geojson") as f:
        return json.load(f)

df = load_data()
india_geo = load_geojson()

# -------------------------------------------------
# SIDEBAR – ESG WEIGHT BUILDER
# -------------------------------------------------
st.sidebar.header("🧮 ESG Weight Builder")

w_csi = st.sidebar.slider("Agriculture (CSI)", 0.0, 1.0, 0.33)
w_hsi = st.sidebar.slider("Health (HSI)", 0.0, 1.0, 0.33)
w_eii = st.sidebar.slider("Economy (EII)", 0.0, 1.0, 0.34)

total = w_csi + w_hsi + w_eii
if total == 0:
    total = 1

w_csi, w_hsi, w_eii = w_csi/total, w_hsi/total, w_eii/total

# Composite Score
df["Composite_ESG"] = (
    w_csi * df["CSI"] +
    w_hsi * df["HSI"] +
    w_eii * df["EII"]
)

# -------------------------------------------------
# FILTER SECTION
# -------------------------------------------------
risk_filter = st.sidebar.multiselect(
    "Risk Zone",
    df["Risk_Zone"].unique(),
    default=df["Risk_Zone"].unique()
)

filtered_df = df[df["Risk_Zone"].isin(risk_filter)]

state_selected = st.sidebar.selectbox(
    "Select State",
    filtered_df["State"]
)

state_row = filtered_df[filtered_df["State"] == state_selected].iloc[0]

# -------------------------------------------------
# EXECUTIVE SNAPSHOT
# -------------------------------------------------
st.subheader(" Executive Snapshot")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("CSI", round(state_row["CSI"],2))
col2.metric("HSI", round(state_row["HSI"],2))
col3.metric("EII", round(state_row["EII"],2))
col4.metric("Composite ESG", round(state_row["Composite_ESG"],2))
col5.metric("ESG Rank", round(state_row["API_Rank"],1))

st.markdown("---")

# -------------------------------------------------
# INDIA HEATMAP
# -------------------------------------------------
st.subheader("🗺 Composite ESG Heatmap")

fig_map = px.choropleth(
    filtered_df,
    geojson=india_geo,
    featureidkey="properties.NAME_1",
    locations="State",
    color="Composite_ESG",
    color_continuous_scale="Viridis",
)

fig_map.update_geos(fitbounds="locations", visible=False)
fig_map.update_layout(
    margin={"r":0,"t":0,"l":0,"b":0},
    height=500
)

st.plotly_chart(fig_map, use_container_width=True)

st.markdown("---")

# -------------------------------------------------
# SCENARIO SIMULATION
# -------------------------------------------------
st.subheader(" Scenario Simulation")

improvement = st.slider("Pollution Reduction %", 0, 50, 10)

filtered_df = filtered_df.copy()

filtered_df["Projected_EII"] = (
    filtered_df["EII"] * (1 - improvement/100)
)

fig_projection = px.bar(
    filtered_df.sort_values("Projected_EII", ascending=False),
    x="State",
    y="Projected_EII",
    color="Projected_EII",
    color_continuous_scale="Teal",
    text="Projected_EII"
)

fig_projection.update_traces(
    texttemplate='%{text:.2f}',
    textposition='outside'
)

fig_projection.update_layout(
    xaxis_title=None,
    yaxis_title=None,
    showlegend=False
)

st.plotly_chart(fig_projection, use_container_width=True)

st.markdown("---")

# -------------------------------------------------
# POLICY RECOMMENDATION ENGINE
# -------------------------------------------------
st.subheader(" Policy Recommendation Engine")

recommendations = []

if state_row["CSI"] > df["CSI"].median():
    recommendations.append("Deploy stress-resistant crop hybrids.")

if state_row["HSI"] > df["HSI"].median():
    recommendations.append("Increase hospital capacity & respiratory clinics.")

if state_row["EII"] > df["EII"].median():
    recommendations.append("Introduce pollution-linked fiscal stimulus.")

if not recommendations:
    recommendations.append("Maintain preventive monitoring & green compliance.")

for rec in recommendations:
    st.success(rec)

st.markdown("---")

# -------------------------------------------------
# BENCHMARKING
# -------------------------------------------------
st.subheader(" Top High-Risk States")

top_n = st.slider("Top N", 3, 15, 5)

ranking = filtered_df.nlargest(top_n, "Composite_ESG")

st.dataframe(
    ranking[["State", "CSI", "HSI", "EII", "Composite_ESG", "API_Rank"]],
    use_container_width=True
)

st.caption("Optimized ESG Intelligence Platform | High-Performance Consulting Version")
