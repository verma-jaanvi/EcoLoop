"""Simulation monitor page."""
import streamlit as st
import time
import random

st.set_page_config(page_title="Simulation Monitor", page_icon="⚙️", layout="wide")

st.title("⚙️ Simulation Monitor")
st.write("Monitor the status of the background simulation engine.")

# Mock progress
progress_col, stat_col = st.columns([3, 1])
with progress_col:
    st.progress(75, text="Simulation Progress: Day 45 of 60")

with stat_col:
    st.metric("Timestep", "4320 / 5760")

st.markdown("---")
st.subheader("Live Parameters")
col1, col2, col3 = st.columns(3)
col1.metric("Outdoor Temp", "88 °F", "Rising")
col2.metric("Solar Irradiance", "850 W/m²", "Sunny")
col3.metric("Grid Price", "$0.12 / kWh", "Normal")

st.subheader("Sub-system Status")
st.success("HVAC Systems: Nominal")
st.success("Lighting Controls: Nominal")
st.warning("Battery Storage: Charging (80%)")
