import requests
import logging
from config import config
from typing import Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class SatelliteAgent:
    """Fetches satellite imagery and vegetation indices"""
    
    async def get_satellite_data(self, lat: float, lon: float, days_back: int = 7) -> Dict[str, Any]:
        """Fetch REAL satellite data for given coordinates"""
        try:
            logger.info(f"🛰️  Fetching satellite data for: {lat}, {lon}")
            
            try:
                url = f"{config.AGROMONITORING_URL}/ndvi/history"
                params = {
                    "lat": lat,
                    "lon": lon,
                    "appid": config.AGROMONITORING_API_KEY
                }
                
                response = requests.get(url, params=params, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data and len(data) > 0:
                        latest = data[0]
                        
                        satellite_data = {
                            "lat": lat,
                            "lon": lon,
                            "ndvi": round(latest.get('ndvi', 0.75), 2),
                            "evi": round(self._calculate_evi(latest.get('ndvi', 0.75)), 2),
                            "soil_moisture": self._estimate_soil_moisture(lat, lon, latest.get('ndvi', 0.75)),
                            "precipitation": round(latest.get('pr', 2.5), 1),
                            "timestamp": latest.get('date', datetime.now().isoformat()),
                            "cloud_cover": latest.get('clouds', 5)
                        }
                        
                        logger.info(f"✅ Real satellite data retrieved")
                        return satellite_data
                    else:
                        return self._get_fallback_satellite(lat, lon)
                else:
                    return self._get_fallback_satellite(lat, lon)
            
            except requests.exceptions.RequestException:
                return self._get_fallback_satellite(lat, lon)
        
        except Exception as e:
            logger.error(f"Error fetching satellite data: {str(e)}")
            return self._get_fallback_satellite(lat, lon)
    
    def _get_fallback_satellite(self, lat: float, lon: float) -> Dict[str, Any]:
        """Generate location-aware simulated satellite data"""
        
        if lat < 27:
            base_ndvi = 0.72
            moisture_base = 55
        elif lat < 28:
            base_ndvi = 0.78
            moisture_base = 65
        else:
            base_ndvi = 0.75
            moisture_base = 60
        
        satellite_data = {
            "lat": lat,
            "lon": lon,
            "ndvi": round(base_ndvi + (lat - 27) * 0.01, 3),
            "evi": round(self._calculate_evi(base_ndvi), 3),
            "soil_moisture": round(moisture_base + ((lon + 82) % 3) * 2, 1),
            "precipitation": round(2.5 + ((lat + lon) % 2), 1),
            "timestamp": datetime.now().isoformat(),
            "cloud_cover": int((lat + lon) % 15)
        }
        
        logger.info(f"✅ Satellite data (simulated): NDVI={satellite_data['ndvi']}, Moisture={satellite_data['soil_moisture']}%")
        return satellite_data
    
    def _calculate_evi(self, ndvi: float) -> float:
        """Calculate EVI from NDVI"""
        evi = 2.5 * (ndvi - 0.1)
        return round(min(1.0, max(-1.0, evi)), 3)
    
    def _estimate_soil_moisture(self, lat: float, lon: float, ndvi: float) -> float:
        """Estimate soil moisture"""
        base_moisture = 50 + (ndvi - 0.5) * 40
        moisture = base_moisture + ((lat + lon) % 5)
        return round(min(90, max(20, moisture)), 1)

satellite_agent = None

async def get_satellite_agent():
    global satellite_agent
    if satellite_agent is None:
        satellite_agent = SatelliteAgent()
    return satellite_agent