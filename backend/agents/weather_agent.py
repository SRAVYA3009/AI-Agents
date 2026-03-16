import logging
import sys
import os
from typing import Dict, Any

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.weather_service import weather_service

logger = logging.getLogger(__name__)

class WeatherAgent:
    """Weather Agent - fetches REAL weather"""
    
    async def get_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        """Get REAL weather for coordinates"""
        try:
            logger.info(f"\n🌤️  WEATHER AGENT: Fetching for LAT={lat}, LON={lon}")
            
            weather_data = weather_service.get_weather_complete(lat, lon)
            
            logger.info(f"✅ WEATHER AGENT: Got data - {weather_data['current']['description']}")
            logger.info(f"🌡️  Temp: {weather_data['current']['temp_fahrenheit']}°F")
            logger.info(f"💧 Humidity: {weather_data['current']['humidity']}%\n")
            
            return weather_data
        
        except Exception as e:
            logger.error(f"❌ Weather Agent Error: {str(e)}")
            return weather_service._fallback_weather(lat, lon)

weather_agent = WeatherAgent()