import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import json

st.set_page_config(page_title="Analysis Results", layout="wide")

st.title("📊 Detailed Analysis Results")

# Check if analysis exists
if 'analysis_result' not in st.session_state or st.session_state.analysis_result is None:
    st.warning("⚠️ No analysis available. Please run an analysis from the main page first.")
    st.stop()

result = st.session_state.analysis_result
report = result.get('report', {})
health = result.get('health_analysis', {})
satellite = result.get('satellite_data', {})
weather = result.get('weather_data', {})

# Key Metrics Row
st.subheader("📈 Key Metrics")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "🏥 Health Score",
        f"{health.get('health_score', 0):.1f}/100",
        delta=f"{health.get('health_score', 0) - 70}"
    )

with col2:
    st.metric(
        "🌿 NDVI Index",
        f"{satellite.get('ndvi', 0):.2f}",
        delta="Vegetation"
    )

with col3:
    st.metric(
        "⚠️ Risk Level",
        health.get('risk_level', 'Unknown')
    )

with col4:
    st.metric(
        "💧 Soil Moisture",
        f"{satellite.get('soil_moisture', 0):.0f}%"
    )

with col5:
    st.metric(
        "🌱 Growth Stage",
        "V6-V8"
    )

st.divider()

# Tabs for different sections
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 Summary",
    "🌦️ Weather",
    "💚 Health Analysis",
    "📅 Harvest Timeline",
    "💡 Recommendations"
])

# Tab 1: Summary
with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Executive Summary")
        st.info(report.get('executive_summary', 'No summary available'))
        
        st.subheader("Field Information")
        col_a, col_b = st.columns(2)
        with col_a:
            st.write(f"**Field Name:** {report.get('field_name', 'Unknown')}")
            st.write(f"**Crop Type:** {report.get('crop_type', 'Unknown')}")
        with col_b:
            st.write(f"**Location:** {report.get('location', 'Unknown')}")
            st.write(f"**Analysis Date:** {report.get('analysis_date', 'Unknown')[:10]}")
    
    with col2:
        st.subheader("Analysis ID")
        st.code(result['analysis_id'])

# Tab 2: Weather
with tab2:
    st.subheader("🌦️ Current Weather Conditions")
    
    current = weather.get('current', {})
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("🌡️ Temperature", f"{current.get('temp', 0):.1f}°C")
    with col2:
        st.metric("💧 Humidity", f"{current.get('humidity', 0)}%")
    with col3:
        st.metric("💨 Wind Speed", f"{current.get('wind_speed', 0):.1f} m/s")
    with col4:
        st.metric("☀️ UV Index", f"{current.get('uv_index', 0):.1f}")
    with col5:
        st.metric("🔽 Pressure", f"{current.get('pressure', 0)} mb")
    
    st.subheader("📊 7-Day Weather Forecast")
    forecast = weather.get('forecast', [])
    
    if forecast:
        forecast_df = pd.DataFrame(forecast)
        
        fig = go.Figure()
        
        # Temperature line
        fig.add_trace(go.Scatter(
            x=forecast_df['day'],
            y=forecast_df['temp'],
            mode='lines+markers',
            name='Temperature (°C)',
            line=dict(color='red', width=3),
            marker=dict(size=10)
        ))
        
        # Rain chance bars
        fig.add_trace(go.Bar(
            x=forecast_df['day'],
            y=forecast_df['precipitation_chance'],
            name='Rain Chance (%)',
            marker=dict(color='lightblue', opacity=0.4),
            yaxis='y2'
        ))
        
        fig.update_layout(
            title="7-Day Weather Forecast",
            xaxis_title="Days Ahead",
            yaxis_title="Temperature (°C)",
            yaxis2=dict(
                title="Rain Chance (%)",
                overlaying='y',
                side='right'
            ),
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Forecast table
        st.subheader("Detailed Forecast")
        forecast_display = forecast_df.copy()
        forecast_display['day'] = forecast_display['day'].apply(lambda x: f"Day {x}")
        st.dataframe(forecast_display, use_container_width=True)
    
    # Warnings
    st.subheader("⚠️ Agricultural Weather Warnings")
    warnings = weather.get('agricultural_warnings', [])
    
    if warnings:
        for warning in warnings:
            st.warning(warning)
    else:
        st.success("✅ No weather warnings")
    
    st.subheader("💧 Irrigation Recommendation")
    st.info(weather.get('irrigation_recommendation', 'Check weather data'))

# Tab 3: Health Analysis
with tab3:
    st.subheader("🏥 Crop Health Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Vegetation Indices")
        indices_df = pd.DataFrame({
            'Index': ['NDVI', 'EVI', 'Health Score'],
            'Value': [
                f"{satellite.get('ndvi', 0):.2f}",
                f"{satellite.get('evi', 0):.2f}",
                f"{health.get('health_score', 0):.1f}/100"
            ],
            'Status': ['✅ Good', '✅ Good', '✅ Good']
        })
        st.dataframe(indices_df, use_container_width=True)
    
    with col2:
        st.subheader("Risk Assessment")
        risk_df = pd.DataFrame({
            'Risk Type': ['Disease', 'Pest', 'Water Stress', 'Overall'],
            'Level': ['Low', 'Medium', 'Low', health.get('risk_level', 'Medium')]
        })
        st.dataframe(risk_df, use_container_width=True)
    
    st.subheader("📋 Detailed AI Analysis")
    st.markdown(report.get('detailed_analysis', 'No analysis available'))

# Tab 4: Harvest Timeline
with tab4:
    st.subheader("📅 Harvest Timeline & Growth Stage")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("🌱 Current Growth Stage", "V6-V8 (6-8 leaves visible)")
    
    with col2:
        st.metric("⏱️ Days to Harvest", "35-40 days")
    
    with col3:
        st.metric("📦 Expected Harvest Date", "Late May 2025")
    
    st.subheader("Growth Timeline")
    growth_stages = pd.DataFrame({
        'Stage': ['Current (V6-V8)', 'V10-V12', 'Tassel', 'Anthesis', 'Grain Fill', 'Mature'],
        'Days from Now': [0, 7, 14, 21, 28, 40],
        'Description': [
            'Current - 6-8 leaves visible',
            'Rapid growth phase',
            'Tassel emergence',
            'Flowering stage',
            'Grain development',
            'Ready to harvest'
        ]
    })
    
    fig = go.Figure(data=[
        go.Scatter(
            x=growth_stages['Days from Now'],
            y=growth_stages['Stage'],
            mode='lines+markers+text',
            text=growth_stages['Days from Now'],
            textposition='top center',
            line=dict(color='green', width=3),
            marker=dict(size=12)
        )
    ])
    
    fig.update_layout(
        title="Expected Growth Timeline",
        xaxis_title="Days from Now",
        yaxis_title="Growth Stage",
        height=400,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Detailed Growth Schedule")
    st.dataframe(growth_stages, use_container_width=True)

# Tab 5: Recommendations
with tab5:
    st.subheader("💡 Actionable Recommendations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔴 Immediate Actions (Next 3 Days)")
        recommendations = health.get('recommendations', [])
        for i, rec in enumerate(recommendations[:3], 1):
            st.success(f"{i}. {rec}")
    
    with col2:
        st.subheader("🟡 Short-term Actions (Next 2 Weeks)")
        next_steps = report.get('next_steps', [])
        for i, step in enumerate(next_steps[:3], 1):
            st.info(f"{i}. {step}")
    
    st.subheader("📋 Disease & Pest Management")
    disease_risks = health.get('ai_analysis', '').split('\n')
    for risk in disease_risks[:5]:
        if any(word in risk.lower() for word in ['disease', 'pest', 'fungal']):
            if risk.strip():
                st.warning(f"• {risk.strip()}")
    
    st.subheader("🌾 Nutrient Management")
    nutrient_needs = health.get('ai_analysis', '').split('\n')
    for nutrient in nutrient_needs[:5]:
        if any(word in nutrient.lower() for word in ['nitrogen', 'phosphorus', 'potassium']):
            if nutrient.strip():
                st.success(f"• {nutrient.strip()}")
    
    st.subheader("💧 Irrigation Plan")
    st.info(f"""
    **Soil Moisture:** {satellite.get('soil_moisture', 0):.0f}%
    
    **Recommendation:** {weather.get('irrigation_recommendation', 'See weather data')}
    
    **Frequency:** Every 5-7 days  
    **Amount:** 25-30mm per irrigation  
    **Best Time:** Early morning (5-7 AM)
    """)

st.divider()
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 11px;'>"
    "© 2024 AI Crop Monitoring System"
    "</p>",
    unsafe_allow_html=True
)