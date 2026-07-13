import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Company Health Matrix", page_icon="📊", layout="wide")

st.title("📊 Company Health Matrix")
st.caption("Sector-adaptive scoring for Indian companies — financial, operational, governance & market health")

# Sector selection
sectors = [
    "Manufacturing", "IT & Software", "FMCG", "Banking", "Pharma", 
    "Auto", "Power", "Telecom", "Retail", "Infrastructure"
]
selected_sector = st.selectbox("Select Sector", sectors)

# Company input
company_name = st.text_input("Company Name", "TATA MOTORS")

# Parameter inputs (with sector-aware defaults)
st.subheader("🔍 Enter Key Metrics")

col1, col2 = st.columns(2)

with col1:
    roce = st.number_input("ROCE (%)", min_value=0.0, max_value=100.0, value=12.5)
    debt_equity = st.number_input("Debt/Equity", min_value=0.0, max_value=10.0, value=0.8)
    op_margin = st.number_input("Operating Margin (%)", min_value=0.0, max_value=100.0, value=15.0)
    fcf_yield = st.number_input("FCF Yield (%)", min_value=0.0, max_value=50.0, value=3.2)

with col2:
    rev_cagr = st.number_input("Revenue CAGR (3Y) (%)", min_value=0.0, max_value=100.0, value=8.5)
    asset_turnover = st.number_input("Asset Turnover (x)", min_value=0.0, max_value=10.0, value=0.9)
    wc_cycle = st.number_input("Working Capital Cycle (days)", min_value=0, max_value=365, value=75)
    promoter_pledge = st.number_input("Promoter Pledging (%)", min_value=0.0, max_value=100.0, value=12.0)

# Sector weights (simplified for demo)
weights = {
    "Manufacturing": {
        "roce": 0.20, "debt_equity": 0.18, "op_margin": 0.15, "fcf_yield": 0.15,
        "rev_cagr": 0.12, "asset_turnover": 0.10, "wc_cycle": 0.08, "promoter_pledge": 0.12
    },
    "IT & Software": {
        "roce": 0.12, "debt_equity": 0.08, "op_margin": 0.15, "fcf_yield": 0.15,
        "rev_cagr": 0.20, "asset_turnover": 0.10, "wc_cycle": 0.05, "promoter_pledge": 0.10
    },
    "FMCG": {
        "roce": 0.18, "debt_equity": 0.15, "op_margin": 0.17, "fcf_yield": 0.15,
        "rev_cagr": 0.10, "asset_turnover": 0.12, "wc_cycle": 0.08, "promoter_pledge": 0.15
    },
    # Add others as needed
}

# Scoring logic
def score_parameter(value, param, sector):
    w = weights[sector][param]
    
    if param == "roce": return w * min(100, max(0, (value - 5) / 15))  # 5% = 0, 20% = 100
    if param == "debt_equity": return w * min(100, max(0, (2.0 - value) / 2.0))  # 2.0 = 0, 0 = 100
    if param == "op_margin": return w * min(100, max(0, (value - 5) / 20))  # 5% = 0, 25% = 100
    if param == "fcf_yield": return w * min(100, max(0, (value - 1) / 5))  # 1% = 0, 6% = 100
    if param == "rev_cagr": return w * min(100, max(0, (value - 5) / 15))  # 5% = 0, 20% = 100
    if param == "asset_turnover": return w * min(100, max(0, (value - 0.5) / 1.5))  # 0.5 = 0, 2.0 = 100
    if param == "wc_cycle": return w * min(100, max(0, (120 - value) / 120))  # 120d = 0, 0d = 100
    if param == "promoter_pledge": return w * min(100, max(0, (50 - value) / 50))  # 50% = 0, 0% = 100
    
    return 0

# Calculate scores
scores = {}
for param in ["roce", "debt_equity", "op_margin", "fcf_yield", "rev_cagr", "asset_turnover", "wc_cycle", "promoter_pledge"]:
    val = locals()[param]
    scores[param] = score_parameter(val, param, selected_sector)

total_score = sum(scores.values())

# Health rating
if total_score >= 85:
    health = "🟢 Excellent"
    color = "green"
elif total_score >= 70:
    health = "🟡 Good"
    color = "yellow"
elif total_score >= 55:
    health = "🔴 Fair"
    color = "orange"
else:
    health = "❌ Poor"
    color = "red"

# Display
st.markdown(f"### 🏆 {company_name} — {selected_sector} Sector")
st.markdown(f"**Overall Health Score**: <span style='font-size:24px; font-weight:bold; color:{color}'>{total_score:.1f}/100</span> — {health}", unsafe_allow_html=True)

# Radar chart
fig = make_subplots(
    rows=1, cols=1,
    subplot_titles=[f"{company_name} Health Profile"],
    specs=[[{"type": "polar"}]]
)

categories = list(scores.keys())
values = [scores[k] for k in categories]

fig.add_trace(
    go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Health Score',
        line=dict(color='blue'),
        fillcolor='rgba(0,100,255,0.2)'
    ),
    row=1, col=1
)

fig.update_layout(
    polar=dict(
        radialaxis=dict(visible=True, range=[0, 100])
    ),
    showlegend=False,
    height=500
)

st.plotly_chart(fig, use_container_width=True)

# Detailed breakdown
st.subheader("📋 Parameter Breakdown")
df = pd.DataFrame({
    "Parameter": ["ROCE", "Debt/Equity", "Op Margin", "FCF Yield", "Rev CAGR", "Asset Turnover", "WC Cycle", "Promoter Pledge"],
    "Score": [scores["roce"], scores["debt_equity"], scores["op_margin"], scores["fcf_yield"], scores["rev_cagr"], scores["asset_turnover"], scores["wc_cycle"], scores["promoter_pledge"]],
    "Ideal": [">15%", "<0.5", ">20%", ">4%", ">10%", ">1.0x", "<60d", "<10%"]
})
st.dataframe(df.style.format({"Score": "{:.1f}"}))

# Insights
st.subheader("💡 Key Insights")
if roce < 10:
    st.warning("⚠️ ROCE below 10% — capital efficiency needs improvement")
if debt_equity > 1.0:
    st.warning("⚠️ High leverage — monitor interest coverage")
if promoter_pledge > 20:
    st.error("🔴 High promoter pledging — governance risk")
if total_score > 80:
    st.success("✅ Strong fundamentals — competitive advantage evident")

st.markdown("---")
st.caption("📊 Company Health Matrix v1.0 | Data for illustration only | Based on SEBI/NSE guidelines")
