import logging
import sys
import os
from typing import Dict, Any

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.navigator_api import call_navigator_text

logger = logging.getLogger(__name__)

class CropHealthAgent:
    """Analyzes crop health using satellite data and UF Navigator AI"""
    
    async def analyze_health(self, 
                            satellite_data: Dict[str, Any],
                            weather_data: Dict[str, Any],
                            crop_type: str,
                            soil_moisture: float) -> Dict[str, Any]:
        """Analyze crop health comprehensively"""
        try:
            logger.info(f"🌾 Analyzing health for {crop_type}")
            
            prompt = self._build_analysis_prompt(
                satellite_data, 
                weather_data, 
                crop_type, 
                soil_moisture
            )
            
            ai_response = await call_navigator_text(prompt)
            
            health_analysis = {
                "crop_type": crop_type,
                "health_score": self._calculate_health_score(satellite_data),
                "ndvi": satellite_data['ndvi'],
                "evi": satellite_data['evi'],
                "ai_analysis": ai_response,
                "recommendations": self._extract_recommendations(ai_response),
                "risk_level": self._assess_risk(satellite_data),
                "next_inspection": "7 days",
                "disease_risks": self._extract_disease_risks(ai_response),
                "nutrient_needs": self._extract_nutrients(ai_response)
            }
            
            logger.info(f"✅ Health analysis complete - Score: {health_analysis['health_score']}")
            return health_analysis
        
        except Exception as e:
            logger.error(f"Error analyzing crop health: {str(e)}")
            raise
    
    def _build_analysis_prompt(self, satellite_data, weather_data, crop_type, soil_moisture) -> str:
        """Build comprehensive analysis prompt"""
        current = weather_data.get('current', {})
        
        return f"""
        COMPREHENSIVE CROP ANALYSIS FOR {crop_type.upper()}
        ═════════════════════════════════════════════════
        
        SATELLITE DATA:
        - NDVI: {satellite_data['ndvi']:.2f}
        - EVI: {satellite_data['evi']:.2f}
        - Soil Moisture: {soil_moisture}%
        - Cloud Cover: {satellite_data.get('cloud_cover', 0)}%
        
        REAL WEATHER CONDITIONS:
        - Temperature: {current.get('temp_fahrenheit', 72)}°F
        - Humidity: {current.get('humidity', 70)}%
        - Wind Speed: {current.get('wind_speed', 5)} mph
        - Conditions: {current.get('description', 'Partly Cloudy')}
        
        ANALYSIS REQUIRED:
        1. Crop health status for {crop_type}
        2. Disease & pest risks
        3. Irrigation recommendations
        4. Nutrient requirements
        5. Expected yield projection
        6. Action items for next 7 days
        
        Provide specific recommendations.
        """
    
    def _calculate_health_score(self, satellite_data) -> float:
        """Calculate health score (0-100)"""
        ndvi = satellite_data['ndvi']
        health_score = max(0, min(100, (ndvi + 1) * 50))
        return round(health_score, 2)
    
    def _assess_risk(self, satellite_data) -> str:
        """Assess risk level"""
        ndvi = satellite_data['ndvi']
        if ndvi > 0.7:
            return "Low"
        elif ndvi > 0.5:
            return "Medium"
        else:
            return "High"
    
    def _extract_recommendations(self, ai_response: str) -> list:
        """Extract recommendations"""
        recommendations = []
        lines = ai_response.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['recommend', 'apply', 'maintain', 'irrigate', 'fertilize']):
                if line.strip() and len(line.strip()) > 15:
                    clean = line.strip().lstrip('*-•0123456789.')
                    if clean:
                        recommendations.append(clean)
        return recommendations[:8] if recommendations else ["Monitor field conditions", "Scout for pests weekly", "Check soil moisture"]
    
    def _extract_disease_risks(self, ai_response: str) -> list:
        """Extract disease risks"""
        risks = []
        lines = ai_response.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['disease', 'pest', 'fungal', 'mold']):
                if line.strip() and len(line.strip()) > 15:
                    risks.append(line.strip().lstrip('*-•'))
        return risks[:5] if risks else ["Monitor for common pests"]
    
    def _extract_nutrients(self, ai_response: str) -> list:
        """Extract nutrient requirements"""
        nutrients = []
        lines = ai_response.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['nitrogen', 'phosphorus', 'potassium', 'nutrient']):
                if line.strip() and len(line.strip()) > 15:
                    nutrients.append(line.strip().lstrip('*-•'))
        return nutrients[:5] if nutrients else ["Apply balanced fertilizer"]

crop_health_agent = CropHealthAgent()