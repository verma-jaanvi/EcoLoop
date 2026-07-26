"""Agent Activity Component."""
import streamlit as st
from typing import List, Dict, Any

def render_agent_activity(logs: List[Dict[str, Any]]) -> None:
    """Render a scrolling log of the agent's recent thoughts and reflections."""
    st.subheader("Agent Activity Log")
    
    # Placeholder for a customized log container
    with st.container(height=300):
        st.markdown("**14:00:01** - [Sense] Retrieved telemetry data.")
        st.markdown("**14:00:05** - [Reason] Indoor temp is high, predicting peak load in 2h.")
        st.markdown("**14:00:12** - [Act] Adjusting HVAC setpoint to 23.5 °C.")
