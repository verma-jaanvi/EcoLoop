"""Live Metrics Component."""
import streamlit as st
from typing import Dict, Any

def render_live_metrics(metrics: Dict[str, Any]) -> None:
    """Render the top-level KPI cards for the building."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(label="Indoor Temp", value="24.5 °C", delta="-0.5 °C")
    with col2:
        st.metric(label="Current Power", value="450 kW", delta="12 kW")
    with col3:
        st.metric(label="Daily Cost", value="$1,250", delta="-$50")
    with col4:
        st.metric(label="Avg PMV", value="0.2", delta="0.1")
