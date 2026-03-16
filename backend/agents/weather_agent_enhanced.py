import requests
import logging
import sys
import os
from typing import Dict, Any
from datetime import datetime, timedelta
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.location_service import location_service

logger = logging.getLogger(__name__)

class EnhancedWeatherAgent:
    """
    Complete Weather Analysis Agent
    - Gets location from name
    - Fetches current weather
    - Analyzes yearly weather patterns
    - Provides agricultural insights
    """
    
    def __init__(self):
        self.open_meteo_url = "https://api.open-meteo.com/v1/forecast"
        self.archive_url = "https://archive-api.open-meteo.com/v1/archive"
    
    async def analyze_location_weather(self, location_name: str) -> Dict[str, Any]:
        """
        Complete weather analysis for a location by name
        Returns: Current + Historical + Yearly analysis
        """
        try:
            logger.info(f"\n{'='*70}")
            logger.info(f"🌤️  ENHANCED WEATHER AGENT: Analyzing '{location_name}'")
            logger.info(f"{'='*70}")
            
            # Step 1: Get coordinates from location name
            logger.info(f"1️⃣  Converting location name to coordinates...")
            location_info = location_service.get_coordinates_from_name(location_name)
            
            if not location_info.get('found'):
                logger.error(f"❌ Location not found: {location_name}")
                raise ValueError(f"Location '{location_name}' not found")
            
            lat = location_info['latitude']
            lon = location_info['longitude']
            
            logger.info(f"✅ Location: {location_info['name']}")
            logger.info(f"📍 Coordinates: {lat}, {lon}")
            
            # Step 2: Get current weather
            logger.info(f"2️⃣  Fetching current weather...")
            current_weather = self._get_current_weather(lat, lon)
            
            # Step 3: Get 7-day forecast
            logger.info(f"3️⃣  Fetching 7-day forecast...")
            forecast = self._get_forecast(lat, lon)
            
            # Step 4: Get historical data for yearly analysis
            logger.info(f"4️⃣  Fetching historical data for yearly analysis...")
            yearly_analysis = self._get_yearly_analysis(lat, lon)
            
            # Step 5: Generate agricultural insights
            logger.info(f"5️⃣  Generating agricultural insights...")
            ag_insights = self._generate_agricultural_insights(
                current_weather,
                forecast,
                yearly_analysis,
                location_info
            )
            
            weather_report = {
                "location": location_info,
                "current_weather": current_weather,
                "forecast_7day": forecast,
                "yearly_analysis": yearly_analysis,
                "agricultural_insights": ag_insights,
                "timestamp": datetime.now().isoformat(),
                "data_source": "Open-Meteo API + Archive Data"
            }
            
            logger.info(f"\n{'='*70}")
            logger.info(f"✅ WEATHER ANALYSIS COMPLETE FOR {location_info['name'].upper()}")
            logger.info(f"🌡️  Current: {current_weather['temp_fahrenheit']}°F")
            logger.info(f"💧 Humidity: {current_weather['humidity']}%")
            logger.info(f"📊 Yearly Avg Temp: {yearly_analysis['yearly_avg_temp_fahrenheit']:.1f}°F")
            logger.info(f"{'='*70}\n")
            
            return weather_report
        
        except Exception as e:
            logger.error(f"❌ Weather Analysis Error: {str(e)}")
            raise
    
    def _get_current_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        """Get current weather in Fahrenheit"""
        try:
            params = {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,pressure_msl",
                "temperature_unit": "fahrenheit",
                "wind_speed_unit": "mph",
                "precipitation_unit": "inches"
            }
            
            response = requests.get(self.open_meteo_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                current = data.get('current', {})
                
                return {
                    "temperature_fahrenheit": round(current.get('temperature_2m', 72), 1),
                    "feels_like_fahrenheit": round(current.get('apparent_temperature', 72), 1),
                    "humidity_percent": current.get('relative_humidity_2m', 70),
                    "wind_speed_mph": round(current.get('wind_speed_10m', 5), 1),
                    "precipitation_inches": round(current.get('precipitation', 0), 2),
                    "pressure_mb": round(current.get('pressure_msl', 1013), 1),
                    "weather_code": current.get('weather_code', 0),
                    "description": self._get_weather_description(current.get('weather_code', 0))
                }
            else:
                raise Exception(f"API Error: {response.status_code}")
        
        except Exception as e:
            logger.error(f"Error getting current weather: {str(e)}")
            raise
    
    def _get_forecast(self, lat: float, lon: float) -> list:
        """Get 7-day forecast in Fahrenheit"""
        try:
            params = {
                "latitude": lat,
                "longitude": lon,
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max",
                "temperature_unit": "fahrenheit",
                "wind_speed_unit": "mph",
                "precipitation_unit": "inches"
            }
            
            response = requests.get(self.open_meteo_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                daily = data.get('daily', {})
                
                forecast = []
                for i in range(min(7, len(daily.get('time', [])))):
                    forecast.append({
                        'day': i + 1,
                        'date': daily['time'][i],
                        'high_fahrenheit': round(daily['temperature_2m_max'][i], 1),
                        'low_fahrenheit': round(daily['temperature_2m_min'][i], 1),
                        'description': self._get_weather_description(daily['weather_code'][i]),
                        'precipitation_inches': round(daily['precipitation_sum'][i], 2),
                        'precipitation_probability': daily['precipitation_probability_max'][i],
                        'wind_speed_mph': round(daily['wind_speed_10m_max'][i], 1)
                    })
                
                return forecast
            else:
                raise Exception(f"API Error: {response.status_code}")
        
        except Exception as e:
            logger.error(f"Error getting forecast: {str(e)}")
            raise
    
    def _get_yearly_analysis(self, lat: float, lon: float) -> Dict[str, Any]:
        """Get historical yearly data for analysis"""
        try:
            logger.info(f"📊 Fetching historical yearly data...")
            
            # Get data for past 365 days
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=365)
            
            params = {
                "latitude": lat,
                "longitude": lon,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,relative_humidity_2m_max",
                "temperature_unit": "fahrenheit",
                "precipitation_unit": "inches"
            }
            
            response = requests.get(self.archive_url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                daily = data.get('daily', {})
                
                temps_max = daily.get('temperature_2m_max', [])
                temps_min = daily.get('temperature_2m_min', [])
                precip = daily.get('precipitation_sum', [])
                humidity = daily.get('relative_humidity_2m_max', [])
                
                # Calculate statistics
                yearly_stats = {
                    'yearly_avg_temp_fahrenheit': round(sum(temps_max) / len(temps_max) if temps_max else 70, 1),
                    'max_temp_fahrenheit': round(max(temps_max) if temps_max else 100, 1),
                    'min_temp_fahrenheit': round(min(temps_min) if temps_min else 32, 1),
                    'total_precipitation_inches': round(sum(precip) if precip else 40, 2),
                    'avg_humidity_percent': round(sum(humidity) / len(humidity) if humidity else 60, 1),
                    'wet_days': len([p for p in precip if p > 0.01]) if precip else 120,
                    'data_points': len(temps_max),
                    'period': f"{start_date} to {end_date}"
                }
                
                logger.info(f"✅ Yearly stats calculated")
                return yearly_stats
            else:
                logger.warning(f"Historical API error: {response.status_code}, using defaults")
                return self._get_default_yearly_stats()
        
        except Exception as e:
            logger.error(f"Error getting yearly analysis: {str(e)}")
            return self._get_default_yearly_stats()
    
    def _generate_agricultural_insights(self, current: Dict, forecast: list, yearly: Dict, location: Dict) -> Dict[str, Any]:
        """Generate agricultural recommendations"""
        
        current_temp = current['temperature_fahrenheit']
        humidity = current['humidity_percent']
        yearly_avg = yearly['yearly_avg_temp_fahrenheit']
        total_precip = yearly['total_precipitation_inches']
        wet_days = yearly['wet_days']
        
        insights = {
            "climate_classification": self._classify_climate(yearly_avg, total_precip),
            "seasonal_pattern": self._analyze_seasonal_pattern(yearly_avg),
            "irrigation_needs": self._calculate_irrigation_needs(current_temp, humidity, yearly_avg, total_precip),
            "suitable_crops": self._recommend_crops(yearly_avg, total_precip, wet_days),
            "disease_risks": self._assess_disease_risks(humidity, current_temp),
            "alerts": self._generate_alerts(current_temp, humidity, forecast)
        }
        
        return insights
    
    def _classify_climate(self, avg_temp: float, annual_precip: float) -> str:
        """Classify climate type"""
        if avg_temp > 68 and annual_precip > 30:
            return "Tropical/Subtropical Humid"
        elif avg_temp > 68 and annual_precip < 20:
            return "Tropical/Subtropical Dry"
        elif avg_temp > 50 and avg_temp <= 68 and annual_precip > 20:
            return "Temperate Humid"
        elif avg_temp > 50 and avg_temp <= 68 and annual_precip < 20:
            return "Temperate Dry"
        else:
            return "Cold/Polar"
    
    def _analyze_seasonal_pattern(self, avg_temp: float) -> str:
        """Analyze seasonal pattern"""
        if avg_temp > 72:
            return "Year-round warm - Suitable for tropical crops, multiple harvests possible"
        elif avg_temp > 60:
            return "Mild winters - Good for cool and warm season crops"
        else:
            return "Cold winters - Limited to hardy crops and seasonal cultivation"
    
    def _calculate_irrigation_needs(self, current_temp: float, humidity: float, avg_temp: float, precip: float) -> str:
        """Calculate irrigation needs"""
        if humidity > 80:
            return "HIGH - Frequent heavy rainfall, minimal irrigation needed"
        elif precip < 20:
            return "CRITICAL - Low annual rainfall, regular irrigation essential"
        elif current_temp > 85 or avg_temp > 75:
            return "HIGH - Warm climate requires regular irrigation"
        else:
            return "MODERATE - Supplement natural rainfall as needed"
    
    def _recommend_crops(self, avg_temp: float, annual_precip: float, wet_days: int) -> list:
        """Recommend suitable crops"""
        crops = []
        
        if avg_temp > 70 and annual_precip > 30:
            crops.extend(["Corn", "Sugarcane", "Tomatoes", "Peppers", "Rice"])
        
        if avg_temp > 65 and annual_precip > 25:
            crops.extend(["Wheat", "Soybeans", "Cotton"])
        
        if avg_temp > 60 and annual_precip > 20:
            crops.extend(["Citrus", "Avocado", "Mango"])
        
        if wet_days > 150:
            crops.extend(["Blueberries", "Strawberries"])
        
        return list(set(crops)) if crops else ["Corn", "Wheat", "Soybeans"]
    
    def _assess_disease_risks(self, humidity: float, temp: float) -> Dict[str, str]:
        """Assess disease risks"""
        risks = {}
        
        if humidity > 80 and 60 < temp < 85:
            risks['fungal'] = "HIGH - Optimal conditions for fungal diseases"
        elif humidity > 75:
            risks['fungal'] = "MODERATE - Monitor for fungal issues"
        else:
            risks['fungal'] = "LOW"
        
        if temp > 85 and humidity > 70:
            risks['bacterial'] = "MODERATE - Bacterial diseases possible"
        else:
            risks['bacterial'] = "LOW"
        
        if humidity < 40:
            risks['pest'] = "LOW - Dry conditions reduce some pests"
        else:
            risks['pest'] = "MODERATE"
        
        return risks
    
    def _generate_alerts(self, temp: float, humidity: float, forecast: list) -> list:
        """Generate weather alerts"""
        alerts = []
        
        if temp > 95:
            alerts.append("🔴 EXTREME HEAT - Take irrigation precautions")
        elif temp > 90:
            alerts.append("🟠 HEAT WARNING - Monitor plants for stress")
        
        if temp < 32:
            alerts.append("🔵 FROST ALERT - Protect sensitive crops")
        
        if humidity > 85:
            alerts.append("🍄 HIGH DISEASE RISK - Monitor for fungal diseases")
        
        if forecast and forecast[0]['precipitation_probability'] > 80:
            alerts.append("💧 HEAVY RAIN EXPECTED - Check drainage systems")
        
        if not alerts:
            alerts.append("✅ No major alerts - Conditions favorable")
        
        return alerts
    
    def _get_weather_description(self, code: int) -> str:
        """Convert WMO weather code"""
        codes = {
            0: "Clear Sky ☀️",
            1: "Mainly Clear 🌤️",
            2: "Partly Cloudy ⛅",
            3: "Overcast ☁️",
            45: "Foggy 🌫️",
            51: "Light Drizzle 🌧️",
            61: "Slight Rain 🌧️",
            63: "Moderate Rain 🌧️",
            65: "Heavy Rain ⛈️",
            80: "Rain Showers 🌧️",
            95: "Thunderstorm ⛈️",
        }
        return codes.get(code, f"Weather {code}")

enhanced_weather_agent = EnhancedWeatherAgent()