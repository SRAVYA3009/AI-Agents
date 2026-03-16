import requests
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger(__name__)

class LocationService:
    """Converts location name to coordinates"""
    
    def __init__(self):
        self.geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
    
    def get_coordinates_from_name(self, location_name: str) -> Dict[str, Any]:
        """Get latitude and longitude from location name"""
        try:
            logger.info(f"🔍 Looking up coordinates for: {location_name}")
            
            params = {
                "name": location_name,
                "count": 1,
                "language": "en",
                "format": "json"
            }
            
            response = requests.get(self.geocoding_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('results') and len(data['results']) > 0:
                    result = data['results'][0]
                    
                    location_info = {
                        'latitude': result['latitude'],
                        'longitude': result['longitude'],
                        'name': result.get('name', location_name),
                        'admin1': result.get('admin1', ''),
                        'country': result.get('country', ''),
                        'timezone': result.get('timezone', 'UTC'),
                        'found': True
                    }
                    
                    logger.info(f"✅ Found: {location_info['name']}, {location_info['admin1']}")
                    logger.info(f"📍 Coordinates: {location_info['latitude']}, {location_info['longitude']}")
                    
                    return location_info
                else:
                    logger.warning(f"⚠️ Location '{location_name}' not found")
                    return {'found': False, 'error': 'Location not found'}
            else:
                logger.error(f"❌ Geocoding API error: {response.status_code}")
                return {'found': False, 'error': 'API error'}
        
        except Exception as e:
            logger.error(f"❌ Error in location lookup: {str(e)}")
            return {'found': False, 'error': str(e)}

location_service = LocationService()