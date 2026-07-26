"""Agent insights and reasoning trace."""
import streamlit as st

st.set_page_config(page_title="Agent Insights", page_icon="🧠", layout="wide")

st.title("🧠 Agent Insights")
st.write("Understand AI decision-making processes and trace logic.")

st.markdown("### Active Policies")
col1, col2 = st.columns(2)
with col1:
    st.info("**Energy Minimization Mode**: Active\n\nTargeting 15% reduction during peak hours.")
with col2:
    st.success("**Comfort Priority**: Enabled\n\nMaintaining PMV strictly between -0.5 and +0.5.")

st.markdown("---")
st.subheader("Decision Timeline & Reasoning Trace")

with st.expander("14:30 - Chiller Setpoint Adjustment", expanded=True):
    st.write("**Action**: Increased Chiller-1 chilled water setpoint from 42°F to 44°F.")
    st.markdown("""
    **Reasoning Trace**:
    1. Detected rising grid prices (Peak pricing started at 14:00).
    2. Analyzed zone temperatures: all zones are currently within 1°F of setpoint.
    3. Simulated setpoint increase: predicted comfort impact is minimal (PMV +0.1).
    4. Projected energy savings: 45 kW over the next hour.
    5. **Decision**: Proceed with adjustment to optimize cost without violating comfort bounds.
    """)

with st.expander("12:15 - Pre-cooling Strategy Executed"):
    st.write("**Action**: Lowered zone setpoints by 2°F temporarily.")
    st.write("**Reasoning**: Anticipating afternoon heat wave. Using thermal mass to store cooling energy while electricity is cheap.")

with st.expander("09:00 - Demand Response Event Started"):
    st.write("**Action**: Reduced total load by 150 kW.")
    st.write("**Reasoning**: Responding to grid signal. Curtailed non-essential ventilation and slightly dimmed perimeter lighting.")
