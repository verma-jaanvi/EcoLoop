"""Main overview page."""
import streamlit as st
import random
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.title("🏢 AI-BMS Operations Dashboard")
st.caption("Live System Overview")

# Generate mock data
random.seed(42)
now = datetime.now()
times = [(now - timedelta(hours=i)).strftime("%H:00") for i in range(24)][::-1]
energy = [random.uniform(50, 150) for _ in range(24)]
comfort = [random.uniform(-0.5, 0.5) for _ in range(24)]

# Metrics
m1, m2, m3, m4 = st.columns(4)
m1.metric("Avg Temperature", "23.4 °C", "-0.7 °C")
m2.metric("Total Power", "145.2 kW", "-5%")
m3.metric("Est. Cost (Daily)", "$312.50", "-$12")
m4.metric("Comfort (PMV)", "0.3", "+0.05")

st.markdown("---")

# Charts
col1, col2 = st.columns(2)

with col1:
    st.subheader("⚡ Energy Consumption (24h)")
    fig_energy = go.Figure()
    fig_energy.add_trace(go.Scatter(
        x=times, y=energy, mode="lines+markers",
        name="Energy (kWh)", line=dict(color="#00FFAA", width=2),
    ))
    fig_energy.update_layout(
        template="plotly_dark",
        margin=dict(l=0, r=0, t=30, b=0), height=300,
    )
    st.plotly_chart(fig_energy, use_container_width=True)

with col2:
    st.subheader("🌡️ Comfort Index (PMV)")
    fig_comfort = go.Figure()
    fig_comfort.add_trace(go.Scatter(
        x=times, y=comfort, fill="tozeroy", mode="none",
        name="PMV", fillcolor="rgba(100, 149, 237, 0.5)",
    ))
    fig_comfort.update_layout(
        template="plotly_dark",
        margin=dict(l=0, r=0, t=30, b=0), height=300,
    )
    st.plotly_chart(fig_comfort, use_container_width=True)

st.markdown("---")
st.subheader("🤖 Agent Activity Feed")
st.info("**HVAC Agent**: Adjusted VAV-03 flow rate for local comfort. *(2 min ago)*")
st.info("**Lighting Agent**: Reduced corridor brightness via occupancy sensor. *(15 min ago)*")
st.info("**Energy Agent**: Curtailed chiller load due to grid price spike. *(1 hr ago)*")
