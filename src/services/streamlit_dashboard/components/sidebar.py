"""Sidebar component."""
import streamlit as st


def render_sidebar() -> None:
    """Render the global navigation sidebar."""
    st.sidebar.title("🏢 AI BMS Platform")

    building_id = st.sidebar.selectbox(
        "Select Building",
        ["Bldg-HQ-01", "Bldg-Annex-02"],
        index=0,
    )
    st.session_state["building_id"] = building_id

    timeframe = st.sidebar.selectbox(
        "Timeframe",
        ["1h", "24h", "7d", "30d"],
        index=1,
    )
    st.session_state["timeframe"] = timeframe

    st.sidebar.divider()
    st.sidebar.markdown("### Agent Status")
    st.sidebar.success("🟢 Active - Optimizing")
