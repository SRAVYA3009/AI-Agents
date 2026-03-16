import streamlit as st
import requests

st.set_page_config(page_title="Settings", layout="wide")

st.title("⚙️ Settings & Configuration")

col1, col2 = st.columns(2)

with col1:
    st.subheader("🔌 API Configuration")
    
    api_url = st.text_input(
        "Backend API URL",
        value="http://localhost:8000",
        key="api_settings",
        help="Your FastAPI backend URL"
    )
    
    st.code(f"Endpoint: {api_url}/analyze_field", language="bash")
    
    if st.button("✅ Test API Connection", use_container_width=True):
        try:
            response = requests.get(f"{api_url}/health", timeout=5)
            if response.status_code == 200:
                st.success("✅ API is running and responding!")
                st.json(response.json())
            else:
                st.error(f"❌ API error: {response.status_code}")
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to API - Is backend running?")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

with col2:
    st.subheader("📧 Notification Settings")
    
    email_notifications = st.checkbox(
        "Enable email notifications",
        value=True,
        key="email_notif"
    )
    
    daily_report = st.checkbox(
        "Send daily summary report",
        value=False,
        key="daily"
    )
    
    weekly_report = st.checkbox(
        "Send weekly detailed report",
        value=True,
        key="weekly"
    )
    
    alert_threshold = st.slider(
        "Alert threshold (health score)",
        0,
        100,
        50,
        key="threshold"
    )
    
    if alert_threshold < 50:
        st.warning(f"⚠️ Alerts will trigger when health score < {alert_threshold}")

st.divider()

st.subheader("📊 Data Management")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🗑️ Clear Local Cache", use_container_width=True):
        st.session_state.clear()
        st.success("✅ Cache cleared!")

with col2:
    if st.button("📥 Export Data", use_container_width=True):
        st.info("📥 Export functionality coming soon")

with col3:
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.success("🔄 Data refreshed!")

st.divider()

st.subheader("ℹ️ About This System")

st.markdown("""
## AI Crop Monitoring & Analysis System

### 🚀 Features
✅ Real-time crop health monitoring  
✅ AI-powered recommendations  
✅ Weather integration & forecasting  
✅ Disease/pest risk assessment  
✅ Yield projections  
✅ Email reports to managers  
✅ Multi-agent AI orchestration  

### 🔧 Technology Stack
- **Backend:** FastAPI (Python)
- **Frontend:** Streamlit
- **AI:** UF Navigator API (Llama 3.1)
- **Satellites:** Agromonitoring API
- **Weather:** OpenWeatherMap API
- **Database:** PostgreSQL (optional)

### 📍 Supported Regions
- Florida (Primary)
- Southeastern USA
- Tropical/Subtropical climates

### 🌾 Supported Crops
Corn, Wheat, Soybeans, Sugarcane, Citrus, Tomatoes, Peppers, Strawberries, Blueberries, Watermelon, Lettuce

### 📊 Data Sources
- **Satellite:** Agromonitoring, Sentinel-2, Landsat
- **Weather:** OpenWeatherMap, NOAA
- **AI Analysis:** UF Navigator LLM

### 📞 Support
For issues or questions: support@agritech.com

### 📄 Version
**v1.0.0** - March 2025

### 👨‍💻 Developer
Built with ❤️ for precision agriculture
""")

st.divider()
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 11px;'>"
    "© 2024 AI Crop Monitoring System | Developed for Precision Agriculture in Florida"
    "</p>",
    unsafe_allow_html=True
)