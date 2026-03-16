import logging
import sys
import os
from typing import Dict, Any
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.navigator_api import call_navigator_text

logger = logging.getLogger(__name__)

class ReportAgentLocation:
    """Generates location-specific reports with climate suitability"""
    
    async def generate_report(self,
                             location_name: str,
                             weather_data: Dict[str, Any],
                             crop_type: str,
                             soil_moisture: float) -> Dict[str, Any]:
        """Generate location-specific report"""
        try:
            logger.info(f"📋 Generating report for {location_name}")
            
            location = weather_data.get('location', {})
            current = weather_data.get('current_weather', {})
            yearly = weather_data.get('yearly_analysis', {})
            insights = weather_data.get('agricultural_insights', {})
            
            # Build comprehensive prompt
            prompt = self._build_prompt(location_name, weather_data, crop_type, soil_moisture)
            
            # Get AI analysis
            ai_analysis = await call_navigator_text(prompt)
            
            # Build report
            report = {
                "location_name": location_name,
                "location_coordinates": f"{location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}",
                "country": location.get('country', 'Unknown'),
                "timezone": location.get('timezone', 'Unknown'),
                "crop_type": crop_type,
                "analysis_date": datetime.now().isoformat(),
                
                # Current Conditions
                "current_weather": {
                    "temperature_fahrenheit": current.get('temperature_fahrenheit', 'N/A'),
                    "humidity": current.get('humidity_percent', 'N/A'),
                    "wind_speed": current.get('wind_speed_mph', 'N/A'),
                    "description": current.get('description', 'N/A')
                },
                
                # Yearly Climate
                "yearly_climate": {
                    "average_temperature": yearly.get('yearly_avg_temp_fahrenheit', 'N/A'),
                    "max_temperature": yearly.get('max_temp_fahrenheit', 'N/A'),
                    "min_temperature": yearly.get('min_temp_fahrenheit', 'N/A'),
                    "total_precipitation_inches": yearly.get('total_precipitation_inches', 'N/A'),
                    "rainy_days": yearly.get('wet_days', 'N/A'),
                    "climate_type": insights.get('climate_classification', 'Unknown')
                },
                
                # Crop Suitability
                "crop_suitability": {
                    "crop": crop_type,
                    "suitable": crop_type in insights.get('suitable_crops', []),
                    "suitable_crops": insights.get('suitable_crops', []),
                    "irrigation_needs": insights.get('irrigation_needs', 'N/A'),
                    "disease_risks": insights.get('disease_risks', {}),
                },
                
                # AI Analysis
                "executive_summary": ai_analysis,
                "recommendations": self._extract_recommendations(ai_analysis),
                "next_steps": self._get_next_steps(crop_type, insights)
            }
            
            logger.info(f"✅ Report generated for {location_name}")
            return report
        
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            raise
    
    def _build_prompt(self, location_name: str, weather_data: Dict[str, Any], crop_type: str, soil_moisture: float) -> str:
        """Build comprehensive analysis prompt"""
        
        location = weather_data.get('location', {})
        current = weather_data.get('current_weather', {})
        yearly = weather_data.get('yearly_analysis', {})
        insights = weather_data.get('agricultural_insights', {})
        
        return f"""
        LOCATION-BASED CROP SUITABILITY ANALYSIS
        ========================================
        
        LOCATION: {location_name}
        Country: {location.get('country', 'Unknown')}
        Coordinates: {location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}
        
        CURRENT WEATHER CONDITIONS:
        Temperature: {current.get('temperature_fahrenheit', 'N/A')}°F
        Humidity: {current.get('humidity_percent', 'N/A')}%
        Wind: {current.get('wind_speed_mph', 'N/A')} mph
        Conditions: {current.get('description', 'N/A')}
        Soil Moisture: {soil_moisture}%
        
        YEARLY CLIMATE ANALYSIS (LAST 365 DAYS):
        Average Temperature: {yearly.get('yearly_avg_temp_fahrenheit', 'N/A')}°F
        Maximum Temperature: {yearly.get('max_temp_fahrenheit', 'N/A')}°F
        Minimum Temperature: {yearly.get('min_temp_fahrenheit', 'N/A')}°F
        Total Annual Precipitation: {yearly.get('total_precipitation_inches', 'N/A')} inches
        Rainy Days per Year: {yearly.get('wet_days', 'N/A')} days
        Climate Classification: {insights.get('climate_classification', 'Unknown')}
        
        CROP: {crop_type}
        
        ANALYSIS REQUIRED:
        1. Is {crop_type} SUITABLE for {location_name}?
        2. How does climate match crop requirements?
        3. What are disease risks?
        4. Irrigation requirements?
        5. Best management practices?
        6. Expected yield potential?
        
        Provide SPECIFIC recommendations based on ACTUAL climate data for {location_name}.
        """
    
    def _extract_recommendations(self, analysis: str) -> list:
        """Extract recommendations from analysis"""
        recommendations = []
        lines = analysis.split('\n')
        for line in lines:
            if any(word in line.lower() for word in ['recommend', 'should', 'apply', 'use', 'irrigate', 'fertilize']):
                if line.strip() and len(line.strip()) > 15:
                    clean = line.strip().lstrip('*-•0123456789.')
                    if clean:
                        recommendations.append(clean)
        return recommendations[:10] if recommendations else ["Monitor local weather regularly"]
    
    def _get_next_steps(self, crop_type: str, insights: Dict) -> list:
        """Get next steps"""
        steps = [
            f"Assess field readiness for {crop_type} cultivation",
            "Monitor weather forecasts regularly",
            f"Review disease risks: {insights.get('disease_risks', {}).get('fungal', 'N/A')}",
            f"Plan irrigation based on: {insights.get('irrigation_needs', 'N/A')}",
            "Schedule soil testing before planting",
            "Prepare equipment for seasonal requirements"
        ]
        return steps

report_agent_location = ReportAgentLocation()