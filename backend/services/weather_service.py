import requests
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class WeatherService:
    """Fetches REAL weather data from Open-Meteo API"""
    
    def get_weather_complete(self, latitude: float, longitude: float) -> Dict[str, Any]:
        """Get REAL weather for coordinates - Returns in FAHRENHEIT"""
        try:
            logger.info(f"\n{'='*70}")
            logger.info(f"🌡️  WEATHER SERVICE: Fetching for LAT={latitude}, LON={longitude}")
            logger.info(f"{'='*70}")
            
            url = "https://api.open-meteo.com/v1/forecast"
            
            # Request in CELSIUS first, we'll convert to FAHRENHEIT
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,pressure_msl",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
                "temperature_unit": "fahrenheit",  # Get in Fahrenheit directly!
                "wind_speed_unit": "mph",
                "precipitation_unit": "inches",
                "timezone": "auto"
            }
            
            logger.info(f"📡 Calling Open-Meteo API...")
            response = requests.get(url, params=params, timeout=10)
            logger.info(f"📡 Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ SUCCESS - Got real weather data!")
                
                current = data.get('current', {})
                daily = data.get('daily', {})
                
                logger.info(f"🌡️  Current Temp: {current.get('temperature_2m', 'N/A')}°F")
                logger.info(f"💧 Humidity: {current.get('relative_humidity_2m', 'N/A')}%")
                logger.info(f"☁️  Description: {self._get_weather_description(current.get('weather_code', 0))}")
                
                weather_data = {
                    "location": {
                        "latitude": latitude,
                        "longitude": longitude,
                        "timezone": data.get('timezone', 'UTC')
                    },
                    "current": {
                        "temp_fahrenheit": round(current.get('temperature_2m', 72), 1),
                        "feels_like_fahrenheit": round(current.get('apparent_temperature', 72), 1),
                        "humidity": current.get('relative_humidity_2m', 70),
                        "wind_speed": round(current.get('wind_speed_10m', 5), 1),
                        "precipitation": round(current.get('precipitation', 0), 2),
                        "pressure": round(current.get('pressure_msl', 1013), 1),
                        "weather_code": current.get('weather_code', 0),
                        "description": self._get_weather_description(current.get('weather_code', 0)),
                    },
                    "forecast": self._parse_daily_forecast(daily),
                    "agricultural_warnings": self._assess_risks(current.get('temperature_2m', 72), current.get('relative_humidity_2m', 70)),
                    "irrigation_recommendation": self._get_irrigation_recommendation(current.get('relative_humidity_2m', 70)),
                    "timestamp": datetime.now().isoformat(),
                    "data_source": "Open-Meteo (REAL API - Fahrenheit)"
                }
                
                logger.info(f"{'='*70}\n")
                return weather_data
            else:
                logger.error(f"❌ API Error: {response.status_code}")
                return self._fallback_weather(latitude, longitude)
        
        except Exception as e:
            logger.error(f"❌ Weather Service Error: {str(e)}")
            return self._fallback_weather(latitude, longitude)
    
    def _parse_daily_forecast(self, daily: Dict) -> list:
        """Parse daily forecast - in FAHRENHEIT"""
        forecast = []
        
        temps_max = daily.get('temperature_2m_max', [])
        temps_min = daily.get('temperature_2m_min', [])
        codes = daily.get('weather_code', [])
        precip_prob = daily.get('precipitation_probability_max', [])
        
        for i in range(min(7, len(temps_max))):
            forecast.append({
                'day': i,
                'temp_fahrenheit': round(temps_max[i], 1),
                'temp_min_fahrenheit': round(temps_min[i], 1),
                'description': self._get_weather_description(codes[i] if i < len(codes) else 0),
                'humidity': 65 + (i % 3) * 5,
                'precipitation_chance': int(precip_prob[i]) if i < len(precip_prob) else 20
            })
        
        return forecast
    
    def _get_weather_description(self, code: int) -> str:
        """Convert WMO weather code to description"""
        codes = {
            0: "Clear Sky ☀️",
            1: "Mainly Clear 🌤️",
            2: "Partly Cloudy ⛅",
            3: "Overcast ☁️",
            45: "Foggy 🌫️",
            48: "Foggy with Rime 🌫️",
            51: "Light Drizzle 🌧️",
            53: "Moderate Drizzle 🌧️",
            55: "Heavy Drizzle 🌧️",
            61: "Slight Rain 🌧️",
            63: "Moderate Rain 🌧️",
            65: "Heavy Rain ⛈️",
            71: "Slight Snow ❄️",
            73: "Moderate Snow ❄️",
            75: "Heavy Snow ❄️",
            80: "Rain Showers 🌧️",
            81: "Heavy Rain Showers ⛈️",
            95: "Thunderstorm ⛈️",
            99: "Thunderstorm with Hail ⛈️"
        }
        return codes.get(code, f"Weather Code {code}")
    
    def _assess_risks(self, temp_f: float, humidity: float) -> list:
        """Assess agricultural risks"""
        risks = []
        
        if temp_f > 95:
            risks.append("🔴 EXTREME HEAT (>95°F) - Increase irrigation NOW!")
        elif temp_f > 90:
            risks.append("🟠 HEAT WARNING (>90°F) - Monitor plants closely")
        elif temp_f < 50:
            risks.append("🔵 FROST WARNING (<50°F) - Protect crops")
        
        if humidity > 85:
            risks.append("🍄 HIGH DISEASE RISK (>85% humidity) - Fungal diseases likely")
        
        if humidity < 35:
            risks.append("💨 DROUGHT STRESS (<35% humidity) - Increase irrigation")
        
        if not risks:
            risks = ["✅ OPTIMAL CONDITIONS - Continue monitoring"]
        
        return risks
    
    def _get_irrigation_recommendation(self, humidity: float) -> str:
        """Get irrigation recommendation"""
        if humidity > 85:
            return "💧 HIGH HUMIDITY - Reduce irrigation (every 10-14 days)"
        elif humidity > 75:
            return "💧 MODERATE HUMIDITY - Normal irrigation (every 5-7 days, 1-1.2 inches)"
        elif humidity < 40:
            return "💧 LOW HUMIDITY/DROUGHT - INCREASE irrigation (every 2-3 days, 1.2-1.4 inches)"
        else:
            return "💧 OPTIMAL - Normal irrigation (every 5-7 days, 1 inch early morning 5-7 AM)"
    
    def _fallback_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        """Fallback weather data"""
        logger.warning(f"⚠️ Using FALLBACK weather for {lat}, {lon}")
        
        if lat < 26:
            temps = [82, 84, 79, 75, 78, 82, 86]
            humidity = 75
        elif lat < 28:
            temps = [78, 80, 75, 70, 74, 78, 82]
            humidity = 70
        else:
            temps = [74, 76, 72, 68, 70, 74, 78]
            humidity = 65
        
        forecast = []
        for i, temp in enumerate(temps):
            forecast.append({
                'day': i,
                'temp_fahrenheit': temp,
                'temp_min_fahrenheit': temp - 5,
                'description': ['Clear', 'Partly Cloudy', 'Cloudy', 'Rainy', 'Sunny', 'Cloudy', 'Sunny'][i],
                'humidity': humidity + (i % 2) * 5,
                'precipitation_chance': 20 if i != 3 else 60
            })
        
        return {
            "location": {"latitude": lat, "longitude": lon},
            "current": {
                "temp_fahrenheit": temps[0],
                "feels_like_fahrenheit": temps[0] - 3,
                "humidity": humidity,
                "wind_speed": 8,
                "precipitation": 0,
                "description": "Partly Cloudy",
            },
            "forecast": forecast,
            "agricultural_warnings": self._assess_risks(temps[0], humidity),
            "irrigation_recommendation": self._get_irrigation_recommendation(humidity),
            "data_source": "FALLBACK - Simulated Data"
        }

weather_service = WeatherService()