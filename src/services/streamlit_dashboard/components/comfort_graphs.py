"""Comfort Graphs Component."""
import streamlit as st
from typing import List, Dict, Any

def render_comfort_graphs(comfort_data: List[Dict[str, Any]]) -> None:
    """Render charts tracking PMV (Predicted Mean Vote) and indoor temperatures."""
    st.subheader("Thermal Comfort (PMV)")
    
    # Placeholder for comfort charts
    st.area_chart({"PMV": [0.1, 0.2, 0.5, 0.3, 0.1]})
