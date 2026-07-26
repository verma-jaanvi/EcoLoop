"""Weather Graph Component."""
import streamlit as st
from typing import Dict, Any

def render_weather_graph(weather_data: Dict[str, Any]) -> None:
    """Render current external weather and forecast data."""
    st.subheader("External Weather Conditions")
    
    # Placeholder for weather viz
    st.bar_chart({"Outdoor Temp (°C)": [28, 29, 31, 30, 27]})
