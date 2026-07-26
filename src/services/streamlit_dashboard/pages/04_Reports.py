"""Energy and performance reports."""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import date

st.set_page_config(page_title="Reports", page_icon="📊", layout="wide")

st.title("📊 Energy Reports")
st.write("Generate and download system performance reports.")

col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input("Start Date", date(2023, 10, 1))
with col2:
    end_date = st.date_input("End Date", date(2023, 10, 31))

st.button("Generate Report", type="primary")

st.markdown("---")
st.subheader("Mock Data Export Preview")

# Generate mock report data
np.random.seed(42)
dates = pd.date_range(start="2023-10-01", periods=10)
data = {
    "Date": dates.strftime("%Y-%m-%d"),
    "Energy Consumed (kWh)": np.random.uniform(2000, 3000, size=10).round(2),
    "Peak Demand (kW)": np.random.uniform(100, 150, size=10).round(2),
    "Avg Comfort (PMV)": np.random.uniform(-0.3, 0.3, size=10).round(2),
    "Cost Savings ($)": np.random.uniform(50, 200, size=10).round(2)
}
df = pd.DataFrame(data)

st.dataframe(df, use_container_width=True)

csv = df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="Download CSV",
    data=csv,
    file_name='energy_report.csv',
    mime='text/csv',
)
