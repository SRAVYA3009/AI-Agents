import logging
import sys
import os
from typing import Dict, Any
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.navigator_api import call_navigator_text

logger = logging.getLogger(__name__)

class ReportAgent:
    """Generates comprehensive crop analysis reports"""
    
    async def generate_report(self,
                             field_data: Dict[str, Any],
                             satellite_data: Dict[str, Any],
                             health_analysis: Dict[str, Any],
                             weather_data: Dict[str, Any],
                             crop_type: str) -> Dict[str, Any]:
        """Generate comprehensive report WITH WEATHER AND MOISTURE"""
        try:
            logger.info(f"📋 Generating report for {field_data['field_name']}")
            
            prompt = self._build_report_prompt(
                field_data, satellite_data, health_analysis, weather_data, crop_type
            )
            
            detailed_report = await call_navigator_text(prompt)
            
            # Build comprehensive report
            report = {
                "field_name": field_data['field_name'],
                "field_id": field_data.get('field_id', 'Unknown'),
                "crop_type": crop_type,
                "analysis_date": datetime.now().isoformat(),
                "location": f"({field_data['latitude']}, {field_data['longitude']})",
                "executive_summary": self._extract_summary(detailed_report),
                "detailed_analysis": detailed_report,
                "key_metrics": {
                    "ndvi": satellite_data['ndvi'],
                    "evi": satellite_data['evi'],
                    "health_score": health_analysis['health_score'],
                    "risk_level": health_analysis['risk_level'],
                    "soil_moisture": satellite_data['soil_moisture']
                },
                "weather_summary": {
                    "temperature_fahrenheit": weather_data.get('current', {}).get('temp_fahrenheit', 'N/A'),
                    "humidity": weather_data.get('current', {}).get('humidity', 'N/A'),
                    "wind_speed": weather_data.get('current', {}).get('wind_speed', 'N/A'),
                    "conditions": weather_data.get('current', {}).get('description', 'N/A'),
                    "feels_like_fahrenheit": weather_data.get('current', {}).get('feels_like_fahrenheit', 'N/A')
                },
                "recommendations": health_analysis['recommendations'],
                "next_steps": self._generate_next_steps(health_analysis),
                "weather_forecast": weather_data.get('forecast', [])[:3],
                "data_source": weather_data.get('data_source', 'Unknown')
            }
            
            logger.info(f"✅ Report generated successfully")
            return report
        
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            raise
    
    def _build_report_prompt(self, field_data, satellite_data, health_analysis, weather_data, crop_type) -> str:
        """Build comprehensive report prompt"""
        current = weather_data.get('current', {})
        
        return f"""
        COMPREHENSIVE CROP ANALYSIS REPORT
        ==================================
        
        FIELD: {field_data['field_name']} ({crop_type})
        LOCATION: {field_data['latitude']}, {field_data['longitude']}
        
        REAL-TIME DATA:
        
        SATELLITE:
        - NDVI: {satellite_data['ndvi']:.2f}
        - EVI: {satellite_data['evi']:.2f}
        - Soil Moisture: {satellite_data['soil_moisture']}%
        
        WEATHER (REAL DATA):
        - Temperature: {current.get('temp_fahrenheit', 'N/A')}°F
        - Humidity: {current.get('humidity', 'N/A')}%
        - Wind: {current.get('wind_speed', 'N/A')} mph
        - Conditions: {current.get('description', 'N/A')}
        
        HEALTH ANALYSIS:
        - Health Score: {health_analysis['health_score']}/100
        - Risk Level: {health_analysis['risk_level']}
        
        Provide specific recommendations for {crop_type} based on ACTUAL conditions.
        """
    
    def _extract_summary(self, report: str) -> str:
        """Extract summary"""
        lines = report.split('\n')
        return ' '.join([line.strip() for line in lines[:5] if line.strip()])
    
    def _generate_next_steps(self, health_analysis: Dict[str, Any]) -> list:
        """Generate next steps"""
        return [
            "Monitor weather forecast regularly",
            "Scout field for pest activity",
            "Check soil moisture levels",
            "Prepare equipment for next growth stage"
        ]

report_agent = ReportAgent()