import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(page_title="Field History", layout="wide")
st.title("📈 Field History & Trends")

st.info("Historical data and trends for your fields")

# Create sample historical data (in production, fetch from database)
dates = pd.date_range('2024-01-01', periods=12, freq='M')
sample_data = pd.DataFrame({
    'Date': dates,
    'Health Score': [65 + i*2 for i in range(12)],
    'NDVI': [0.55 + i*0.02 for i in range(12)],
    'Yield Estimate (%)': [75 + i*1.5 for i in range(12)],
    'Soil Moisture (%)': [60 + (i % 5) for i in range(12)]
})

col1, col2 = st.columns(2)

with col1:
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=sample_data['Date'], 
        y=sample_data['Health Score'], 
        mode='lines+markers', 
        name='Health Score',
        line=dict(color='green', width=3)
    ))
    fig1.update_layout(
        title="Health Score Trend",
        xaxis_title="Date",
        yaxis_title="Score (0-100)",
        hovermode='x unified'
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=sample_data['Date'], 
        y=sample_data['NDVI'], 
        mode='lines+markers', 
        name='NDVI',
        line=dict(color='orange', width=3)
    ))
    fig2.update_layout(
        title="NDVI Trend (Vegetation Index)",
        xaxis_title="Date",
        yaxis_title="NDVI Value",
        hovermode='x unified'
    )
    st.plotly_chart(fig2, use_container_width=True)

col1, col2 = st.columns(2)

with col1:
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=sample_data['Date'], 
        y=sample_data['Yield Estimate (%)'], 
        mode='lines+markers+text',
        name='Yield Estimate',
        line=dict(color='gold', width=3),
        text=sample_data['Yield Estimate (%)'].round(1),
        textposition='top center'
    ))
    fig3.update_layout(
        title="Yield Projection Trend",
        xaxis_title="Date",
        yaxis_title="Yield (%)",
        hovermode='x unified'
    )
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(
        x=sample_data['Date'], 
        y=sample_data['Soil Moisture (%)'], 
        mode='lines+markers', 
        name='Soil Moisture',
        line=dict(color='blue', width=3),
        fill='tozeroy'
    ))
    fig4.update_layout(
        title="Soil Moisture Trend",
        xaxis_title="Date",
        yaxis_title="Moisture (%)",
        hovermode='x unified'
    )
    st.plotly_chart(fig4, use_container_width=True)

st.divider()
st.subheader("Historical Data Table")
st.dataframe(sample_data, use_container_width=True)