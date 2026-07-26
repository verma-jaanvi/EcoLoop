"""Settings and Configuration page."""
import streamlit as st

st.set_page_config(page_title="Settings", page_icon="🔧", layout="wide")

st.title("🔧 Settings & Configuration")
st.write("Adjust dashboard and agent preferences.")

st.subheader("General Settings")
theme = st.selectbox("Dashboard Theme", ["Dark", "Light", "System Default"])
refresh_rate = st.slider("Auto-refresh Interval (seconds)", 5, 60, 15)

st.markdown("---")
st.subheader("Agent Configuration")
st.toggle("Enable Autonomous HVAC Control", value=True)
st.toggle("Enable Autonomous Lighting Control", value=True)
st.toggle("Enable Grid-Interactive Response", value=False)

st.markdown("---")
st.subheader("Comfort vs Energy Trade-off")
st.select_slider(
    "Optimization Bias",
    options=["Max Comfort", "Balanced", "Max Energy Savings"],
    value="Balanced"
)

st.button("Save Settings", type="primary")
