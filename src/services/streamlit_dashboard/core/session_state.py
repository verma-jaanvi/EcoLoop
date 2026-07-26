"""Session state manager for Streamlit."""
import streamlit as st
from typing import Any
from config import DashboardSettings
from core.api_client import APIClient


def init_session_state() -> None:
    """Initialize default variables in st.session_state."""
    if "building_id" not in st.session_state:
        st.session_state.building_id = "Bldg-HQ-01"
    if "timeframe" not in st.session_state:
        st.session_state.timeframe = "24h"
    if "api_client" not in st.session_state:
        settings = DashboardSettings()
        st.session_state.api_client = APIClient(base_url=settings.backend_url)


def get_state(key: str, default: Any = None) -> Any:
    """Safely get a value from session state."""
    return st.session_state.get(key, default)


def set_state(key: str, value: Any) -> None:
    """Safely set a value in session state."""
    st.session_state[key] = value
