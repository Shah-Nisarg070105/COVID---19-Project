import streamlit as st
import pandas as pd
import plotly.express as px

# Load the actual and forecast data
actual_df = pd.read_excel("COVID_Dashboard_Data.xlsx", sheet_name=0)

# Convert date column
actual_df['Date'] = pd.to_datetime(actual_df['Date'], errors='coerce')
actual_df = actual_df.dropna(subset=['Date'])

# Set up Streamlit app
st.set_page_config(page_title="COVID-19 Forecast Dashboard", layout="wide")
st.title("COVID-19 Country-wise Forecast Dashboard")

# Country selector
countries = actual_df['Country'].dropna().unique().tolist()
selected_country = st.selectbox("Select a Country", countries)

# Filtered data
filtered_df = actual_df[actual_df['Country'] == selected_country].sort_values('Date')

# Latest record
latest_data = filtered_df[filtered_df['Source'] == 'Forecast'].dropna(subset=['daily_cases'])
latest_data = latest_data.iloc[-1:] if not latest_data.empty else pd.DataFrame()

# Metrics section
st.subheader("Latest Metrics")
col1, col2, col3 = st.columns(3)

if not latest_data.empty:
    # Daily cases
    cases_val = latest_data['daily_cases'].values[0]
    col1.metric("Latest Daily Cases", f"{int(cases_val):,}" if pd.notna(cases_val) else "N/A")

    # Vaccinated %
    vacc_val = latest_data['vaccinated_pct'].values[0]
    col2.metric("Vaccinated %", f"{vacc_val * 100:.2f}%" if pd.notna(vacc_val) else "N/A")

    # Forecast Upper Bound
    upper_val = latest_data['Upper Bound'].values[0] if 'Upper Bound' in latest_data.columns else None
    col3.metric("Forecast Upper Bound", f"{int(upper_val):,}" if pd.notna(upper_val) else "N/A")
else:
    col1.metric("Latest Daily Cases", "N/A")
    col2.metric("Vaccinated %", "N/A")
    col3.metric("Forecast Upper Bound", "N/A")

# Line Chart: Daily Cases (Actual vs Forecast)
st.subheader("Daily COVID-19 Cases (Actual vs Forecast)")
line_fig = px.line(
    filtered_df,
    x='Date',
    y='daily_cases',
    color='Source',
    title=f"Daily Cases in {selected_country}",
    markers=True
)
st.plotly_chart(line_fig, use_container_width=True)

# Confidence Band (Forecast Bounds)
if 'Lower Bound' in filtered_df.columns and 'Upper Bound' in filtered_df.columns:
    forecast_only = filtered_df[filtered_df['Source'] == 'Forecast'].dropna(subset=['Lower Bound', 'Upper Bound'])
    st.subheader("Forecast Confidence Range")
    band_fig = px.line(
        forecast_only,
        x='Date',
        y='daily_cases',
        title="Forecast with Confidence Bands"
    )
    band_fig.add_scatter(
        x=forecast_only['Date'],
        y=forecast_only['Lower Bound'],
        mode='lines',
        name='Lower Bound',
        line=dict(dash='dot', color='red')
    )
    band_fig.add_scatter(
        x=forecast_only['Date'],
        y=forecast_only['Upper Bound'],
        mode='lines',
        name='Upper Bound',
        line=dict(dash='dot', color='green')
    )
    st.plotly_chart(band_fig, use_container_width=True)

# Vaccination Trends
if 'vaccinated_pct' in filtered_df.columns:
    st.subheader("Vaccination Percentage Over Time")
    vacc_fig = px.line(
        filtered_df,
        x='Date',
        y='vaccinated_pct',
        title=f"Vaccination Trends in {selected_country}",
        labels={'vaccinated_pct': 'Vaccinated %'}
    )
    st.plotly_chart(vacc_fig, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("Developed by Nisarg Shah — COVID-19 Forecast & Impact Analysis Dashboard")

