import streamlit as st
import requests
import pandas as pd
import folium
from streamlit_folium import st_folium
from datetime import datetime

st.set_page_config(
    page_title="AI Crop Monitoring",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None
if 'page' not in st.session_state:
    st.session_state.page = "home"
if 'api_url' not in st.session_state:
    st.session_state.api_url = "http://localhost:8000"
if 'selected_location' not in st.session_state:
    st.session_state.selected_location = None
if 'map_coords' not in st.session_state:
    st.session_state.map_coords = None

# ====== SIDEBAR ======
with st.sidebar:
    st.header("🌾 Navigation")
    
    page = st.radio(
        "Select Page",
        ["🏠 Home", "📊 Analysis Report", "⚙️ Settings"],
        key="page_nav"
    )
    
    st.session_state.page = {"🏠 Home": "home", "📊 Analysis Report": "analysis", "⚙️ Settings": "settings"}[page]
    
    st.divider()
    
    st.subheader("⚙️ API Configuration")
    api_url = st.text_input(
        "API URL",
        value="http://localhost:8000",
        key="api_url_input"
    )
    st.session_state.api_url = api_url
    
    st.divider()
    
    if st.session_state.analysis_result:
        report = st.session_state.analysis_result.get('report', {})
        st.success("✅ Analysis Ready")
        st.write(f"**Location:** {report.get('location_name', 'Unknown')}")
        st.write(f"**Crop:** {st.session_state.analysis_result.get('crop_type', 'Unknown')}")

# ====== HOME PAGE ======
if st.session_state.page == "home":
    st.title("🌾 AI Crop Monitoring System")
    st.markdown("*Select location on map → Get real weather → Check crop suitability*")
    
    st.divider()
    
    # Two columns: Map + Info
    map_col, info_col = st.columns([2, 1])
    
    with map_col:
        st.subheader("📍 Select Location on Map")
        st.info("Click on the map to select your location, OR search by location name")
        
        # Search box for location
        search_location = st.text_input(
            "🔍 Search Location",
            value="",
            placeholder="e.g., Miami Florida, Orlando, Chicago",
            key="location_search"
        )
        
        # Default center coordinates
        if st.session_state.map_coords:
            center_lat = st.session_state.map_coords['latitude']
            center_lon = st.session_state.map_coords['longitude']
        else:
            center_lat = 27.6648
            center_lon = -81.5158
        
        # Create map
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=7,
            tiles="OpenStreetMap"
        )
        
        # Add example locations
        example_locations = [
            {"name": "Miami, FL", "lat": 25.7617, "lon": -80.1918, "color": "blue"},
            {"name": "Orlando, FL", "lat": 28.5383, "lon": -81.3792, "color": "green"},
            {"name": "Tampa, FL", "lat": 27.9506, "lon": -82.4572, "color": "red"},
            {"name": "Jacksonville, FL", "lat": 30.3322, "lon": -81.6557, "color": "purple"},
            {"name": "Chicago, IL", "lat": 41.8781, "lon": -87.6298, "color": "orange"},
            {"name": "Des Moines, IA", "lat": 41.5868, "lon": -93.6250, "color": "gray"},
        ]
        
        for loc in example_locations:
            folium.Marker(
                location=[loc['lat'], loc['lon']],
                popup=f"{loc['name']}",
                tooltip=loc['name'],
                icon=folium.Icon(color=loc['color'], icon='leaf', prefix='fa')
            ).add_to(m)
        
        # Display map and get click data
        map_data = st_folium(m, width=700, height=500)
        
        # Handle map click
        if map_data and map_data['last_clicked']:
            clicked_lat = map_data['last_clicked']['lat']
            clicked_lon = map_data['last_clicked']['lng']
            st.session_state.map_coords = {
                'latitude': clicked_lat,
                'longitude': clicked_lon
            }
            st.success(f"✅ Location Selected: {clicked_lat:.4f}, {clicked_lon:.4f}")
    
    with info_col:
        st.subheader("📋 Analysis Form")
        
        # Form
        with st.form("analysis_form"):
            
            # Location selection
            st.markdown("### 📍 Location")
            
            if search_location.strip():
                location_input = search_location.strip()
                st.write(f"📍 **Searching:** {location_input}")
            elif st.session_state.map_coords:
                location_input = f"Location: {st.session_state.map_coords['latitude']:.4f}, {st.session_state.map_coords['longitude']:.4f}"
                st.write(f"📍 **Map Selected:** {location_input}")
            else:
                location_input = ""
                st.warning("Please click map or enter location")
            
            st.divider()
            
            # Crop selection
            st.markdown("### 🌾 Crop Type")
            crop_type = st.selectbox(
                "Select Crop",
                ["Corn", "Wheat", "Soybeans", "Sugarcane", "Citrus", 
                 "Tomatoes", "Peppers", "Strawberries", "Blueberries", "Rice"],
                key="crop_select"
            )
            
            st.divider()
            
            # Soil moisture
            st.markdown("### 💧 Soil Moisture")
            soil_moisture = st.slider(
                "Current Soil Moisture",
                min_value=20,
                max_value=90,
                value=65,
                key="moisture_select"
            )
            
            st.divider()
            
            # Email
            st.markdown("### 📧 Email")
            manager_email = st.text_input(
                "Your Email",
                value="",
                placeholder="your@email.com",
                key="email_select"
            )
            
            send_email = st.checkbox("Send Report", value=True, key="send_check")
            
            st.divider()
            
            # Submit button
            submit = st.form_submit_button(
                "🚀 Analyze Location",
                use_container_width=True,
                type="primary"
            )
        
        if submit:
            if not location_input:
                st.error("❌ Please select location on map or enter location name")
            elif not manager_email.strip():
                st.error("❌ Please enter your email")
            else:
                with st.spinner("🔄 Analyzing location..."):
                    try:
                        # Use search location if provided, otherwise use map coordinates
                        if search_location.strip():
                            final_location = search_location.strip()
                        else:
                            final_location = location_input
                        
                        # Call API
                        response = requests.post(
                            f"{st.session_state.api_url}/analyze_field",
                            json={
                                "location_name": final_location,
                                "crop_type": crop_type,
                                "soil_moisture": soil_moisture,
                                "manager_email": manager_email,
                                "send_email": send_email
                            },
                            timeout=90
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.analysis_result = result
                            st.session_state.page = "analysis"
                            
                            st.success("✅ Analysis Complete!")
                            st.balloons()
                            st.info("👉 Go to **Analysis Report** to see results")
                        else:
                            error_detail = response.json().get('detail', 'Unknown error')
                            st.error(f"❌ Error: {error_detail}")
                    
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

# ====== ANALYSIS REPORT PAGE ======
elif st.session_state.page == "analysis":
    
    if not st.session_state.analysis_result:
        st.warning("⚠️ No analysis available. Run analysis from Home page.")
        st.stop()
    
    result = st.session_state.analysis_result
    report = result.get('report', {})
    weather = result.get('weather_data', {})
    location = weather.get('location', {})
    current = weather.get('current_weather', {})
    yearly = weather.get('yearly_analysis', {})
    insights = weather.get('agricultural_insights', {})
    
    st.title("📊 Weather & Crop Analysis Report")
    
    # Location header
    st.markdown(f"# 📍 {location.get('name', 'Unknown')}, {location.get('country', '')}")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Latitude", f"{location.get('latitude', 'N/A')}°")
    with col2:
        st.metric("Longitude", f"{location.get('longitude', 'N/A')}°")
    with col3:
        st.metric("Timezone", location.get('timezone', 'N/A'))
    with col4:
        st.metric("Country", location.get('country', 'N/A'))
    
    st.divider()
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🌡️ Current Weather",
        "📊 Yearly Climate",
        "🌾 Crop Suitability",
        "💡 Recommendations"
    ])
    
    # ====== TAB 1: CURRENT WEATHER ======
    with tab1:
        st.subheader("🌡️ Current Weather Conditions at Your Location")
        
        # Current conditions metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("🌡️ Temperature", f"{current.get('temperature_fahrenheit', 'N/A')}°F")
        with col2:
            st.metric("💧 Humidity", f"{current.get('humidity_percent', 'N/A')}%")
        with col3:
            st.metric("💨 Wind", f"{current.get('wind_speed_mph', 'N/A')} mph")
        with col4:
            st.metric("☁️ Conditions", current.get('description', 'N/A'))
        with col5:
            st.metric("🤔 Feels Like", f"{current.get('feels_like_fahrenheit', 'N/A')}°F")
        
        st.divider()
        
        # Weather suitability for plants
        st.subheader("🌱 Can You Grow Plants Now?")
        
        temp = current.get('temperature_fahrenheit', 70)
        humidity = current.get('humidity_percent', 70)
        
        can_grow = True
        growth_status = []
        
        if temp < 32:
            st.error("🔴 **FREEZING CONDITIONS** - Do not plant frost-sensitive crops")
            can_grow = False
            growth_status.append("Too cold")
        elif temp < 50:
            st.warning("🟡 **COLD** - Limited growth, plant hardy crops only")
            growth_status.append("Very cold")
        elif temp > 95:
            st.warning("🟡 **VERY HOT** - Heat stress risk, provide shade/irrigation")
            growth_status.append("Very hot")
        else:
            st.success("✅ **TEMPERATURE SUITABLE** - Good for plant growth")
            growth_status.append("Good temperature")
        
        if humidity > 85:
            st.warning("💧 **HIGH HUMIDITY** - Disease risk, monitor for fungal issues")
            growth_status.append("High humidity/disease risk")
        elif humidity < 35:
            st.warning("💧 **LOW HUMIDITY** - Drought stress, increase irrigation")
            growth_status.append("Low humidity/drought risk")
        else:
            st.success("✅ **HUMIDITY OPTIMAL** - Good for growth")
            growth_status.append("Good humidity")
        
        st.divider()
        
        # 7-day forecast
        st.subheader("📅 7-Day Weather Forecast")
        forecast = weather.get('forecast_7day', [])
        if forecast:
            forecast_data = []
            for day in forecast[:7]:
                forecast_data.append({
                    'Day': f"Day {day['day']}",
                    'High': f"{day['high_fahrenheit']}°F",
                    'Low': f"{day['low_fahrenheit']}°F",
                    'Conditions': day['description'],
                    'Rain': f"{day['precipitation_probability']}%"
                })
            st.dataframe(pd.DataFrame(forecast_data), use_container_width=True, hide_index=True)
    
    # ====== TAB 2: YEARLY CLIMATE ======
    with tab2:
        st.subheader("📊 Annual Climate Data (365-Day Analysis)")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🌡️ Average Temp", f"{yearly.get('yearly_avg_temp_fahrenheit', 'N/A')}°F")
        with col2:
            st.metric("📈 Max Temp", f"{yearly.get('max_temp_fahrenheit', 'N/A')}°F")
        with col3:
            st.metric("📉 Min Temp", f"{yearly.get('min_temp_fahrenheit', 'N/A')}°F")
        with col4:
            st.metric("💧 Total Rain", f"{yearly.get('total_precipitation_inches', 'N/A')}\"")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("☔ Rainy Days/Year", yearly.get('wet_days', 'N/A'))
        with col2:
            st.metric("🌤️ Climate Type", insights.get('climate_classification', 'N/A'))
        with col3:
            st.metric("Data Period", yearly.get('period', 'N/A')[:16])
        
        st.divider()
        
        st.subheader("🌍 Seasonal Pattern")
        st.info(f"**{insights.get('seasonal_pattern', 'N/A')}**")
    
    # ====== TAB 3: CROP SUITABILITY ======
    with tab3:
        st.subheader(f"🌾 {result.get('crop_type', 'Crop')} Suitability for {location.get('name', 'This Location')}")
        
        crop_type = result.get('crop_type', '')
        suitable_crops = insights.get('suitable_crops', [])
        
        if crop_type in suitable_crops:
            st.success(f"✅ **{crop_type} is HIGHLY SUITABLE** for this location!")
            st.balloons()
        else:
            st.warning(f"⚠️ **{crop_type} may be CHALLENGING** for this location")
        
        st.divider()
        
        st.subheader("🌾 Best Crops for This Climate")
        cols = st.columns(min(3, len(suitable_crops)))
        for i, crop in enumerate(suitable_crops[:6]):
            with cols[i % 3]:
                st.success(f"✅ **{crop}**")
        
        st.divider()
        
        st.subheader("💧 Irrigation Needs")
        st.info(insights.get('irrigation_needs', 'N/A'))
        
        st.divider()
        
        st.subheader("📊 Climate Suitability Summary")
        st.markdown(f"""
        **Temperature Profile:**
        - Year Average: {yearly.get('yearly_avg_temp_fahrenheit', 'N/A')}°F
        - Hottest: {yearly.get('max_temp_fahrenheit', 'N/A')}°F
        - Coldest: {yearly.get('min_temp_fahrenheit', 'N/A')}°F
        
        **Water Availability:**
        - Annual Rainfall: {yearly.get('total_precipitation_inches', 'N/A')} inches
        - Rainy Days: {yearly.get('wet_days', 'N/A')} days/year
        
        **Climate Classification:** {insights.get('climate_classification', 'N/A')}
        """)
    
    # ====== TAB 4: RECOMMENDATIONS ======
    with tab4:
        st.subheader("💡 Farming Recommendations")
        
        recommendations = report.get('recommendations', [])
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                st.success(f"{i}. {rec}")
        
        st.divider()
        
        st.subheader("⚠️ Disease & Pest Risks")
        disease_risks = insights.get('disease_risks', {})
        
        col1, col2, col3 = st.columns(3)
        with col1:
            fungal = disease_risks.get('fungal', 'LOW')
            if 'HIGH' in fungal:
                st.error(f"🍄 Fungal: {fungal}")
            elif 'MODERATE' in fungal:
                st.warning(f"🍄 Fungal: {fungal}")
            else:
                st.success(f"🍄 Fungal: {fungal}")
        
        with col2:
            bacterial = disease_risks.get('bacterial', 'LOW')
            if 'HIGH' in bacterial:
                st.error(f"🦠 Bacterial: {bacterial}")
            elif 'MODERATE' in bacterial:
                st.warning(f"🦠 Bacterial: {bacterial}")
            else:
                st.success(f"🦠 Bacterial: {bacterial}")
        
        with col3:
            pest = disease_risks.get('pest', 'LOW')
            if 'HIGH' in pest:
                st.error(f"🐛 Pest: {pest}")
            elif 'MODERATE' in pest:
                st.warning(f"🐛 Pest: {pest}")
            else:
                st.success(f"🐛 Pest: {pest}")
        
        st.divider()
        
        st.subheader("🚨 Alerts")
        alerts = insights.get('alerts', [])
        for alert in alerts:
            if 'EXTREME' in alert or 'FROST' in alert:
                st.error(alert)
            elif 'WARNING' in alert or 'HEAVY' in alert:
                st.warning(alert)
            else:
                st.success(alert)

# ====== SETTINGS PAGE ======
elif st.session_state.page == "settings":
    st.title("⚙️ Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔌 API Settings")
        api_test = st.text_input("API URL", value="http://localhost:8000")
        
        if st.button("✅ Test API"):
            try:
                resp = requests.get(f"{api_test}/health", timeout=5)
                st.success("✅ API Running!")
                st.json(resp.json())
            except:
                st.error("❌ Cannot connect to API")
    
    with col2:
        st.subheader("ℹ️ About")
        st.markdown("""
        **AI Crop Monitoring System v1.0**
        
        **Features:**
        - 🗺️ Interactive location selection
        - 🌡️ Real-time weather data
        - 📊 Yearly climate analysis
        - 🌾 Crop suitability check
        - ⚠️ Disease & pest risks
        - 💡 Farm recommendations
        """)

st.divider()
st.markdown("<p style='text-align: center; font-size: 11px; color: gray;'>© 2024 AI Crop Monitoring</p>", unsafe_allow_html=True)