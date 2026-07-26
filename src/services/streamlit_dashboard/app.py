"""Main Streamlit Entrypoint."""
from __future__ import annotations

import streamlit as st
import random
import plotly.graph_objects as go
from datetime import datetime, timedelta

from config import DashboardSettings
from core.session_state import init_session_state

def generate_mock_data():
    """Generate realistic mock data."""
    random.seed(42)
    now = datetime.now()
    times = [(now - timedelta(hours=i)).strftime("%H:00") for i in range(24)][::-1]
    energy = [random.uniform(50, 150) for _ in range(24)]
    comfort = [random.uniform(-0.5, 0.5) for _ in range(24)]
    return times, energy, comfort

def render_dashboard():
    """Render the main dashboard content."""
    st.title("🏢 AI-BMS Operations Dashboard")
    st.caption("Live System Overview")

    # Metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Avg Temperature", "23.4 °C", "-0.7 °C")
    m2.metric("Total Power", "145.2 kW", "-5%")
    m3.metric("Est. Cost (Daily)", "$312.50", "-$12")
    m4.metric("Comfort (PMV)", "0.3", "+0.05")

    st.markdown("---")

    # Charts
    times, energy, comfort = generate_mock_data()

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

def main() -> None:
    """Main application."""
    settings = DashboardSettings()

    st.set_page_config(
        page_title=settings.page_title,
        page_icon=settings.page_icon,
        layout=settings.layout,
        initial_sidebar_state="expanded",
    )

    init_session_state()

    # Sidebar
    st.sidebar.title("🏢 AI-BMS Platform")
    st.sidebar.selectbox("Building", ["Bldg-HQ-01", "Bldg-West-02", "Campus-North"])
    st.sidebar.markdown("---")
    st.sidebar.subheader("Service Status")
    st.sidebar.success("Backend API: Connected")
    st.sidebar.success("Simulation Engine: Running")
    st.sidebar.success("AI Agents: Active")
    st.sidebar.markdown("---")
    st.sidebar.caption("v1.0.0 · AI-BMS Platform")

    render_dashboard()


if __name__ == "__main__":
    main()
