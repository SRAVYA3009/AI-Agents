#!/usr/bin/env python3
"""
Test REAL weather fetching with different coordinates
"""

import asyncio
import sys
sys.path.insert(0, 'backend')

from agents.weather_agent import weather_agent

async def test_locations():
    """Test weather fetching for different Florida locations"""
    
    test_locations = [
        (25.7617, -80.1918, "Miami (South Florida)"),
        (28.5383, -81.3792, "Orlando (Central Florida)"),
        (27.9506, -82.4572, "Tampa (West Florida)"),
        (30.3322, -81.6557, "Jacksonville (North Florida)"),
        (29.7554, -82.1447, "Gainesville (North-Central Florida)"),
    ]
    
    for lat, lon, name in test_locations:
        print(f"\n{'='*70}")
        print(f"🌍 TESTING WEATHER FOR: {name}")
        print(f"   Latitude: {lat}, Longitude: {lon}")
        print(f"{'='*70}")
        
        weather = await weather_agent.get_weather(lat, lon)
        
        print(f"\n📊 CURRENT WEATHER CONDITIONS:")
        print(f"   🌡️  Temperature: {weather['current']['temp']}°C (feels like {weather['current']['feels_like']}°C)")
        print(f"   💧 Humidity: {weather['current']['humidity']}%")
        print(f"   💨 Wind Speed: {weather['current']['wind_speed']} km/h")
        print(f"   🔽 Pressure: {weather['current']['pressure']} mb")
        print(f"   ☁️  Conditions: {weather['current']['description']}")
        print(f"   🌧️  Precipitation: {weather['current']['precipitation']}mm")
        
        print(f"\n📅 7-DAY FORECAST:")
        for day in weather['forecast'][:3]:
            print(f"   Day {day['day']+1}: {day['description']}")
            print(f"      High: {day['temp']}°C, Low: {day['temp_min']}°C")
            print(f"      Humidity: {day['humidity']}%, Rain: {day['precipitation_chance']}%")
        
        print(f"\n⚠️  AGRICULTURAL ALERTS:")
        for warning in weather['agricultural_warnings']:
            print(f"   {warning}")
        
        print(f"\n💧 IRRIGATION RECOMMENDATION:")
        print(f"   {weather['irrigation_recommendation']}")
        
        print(f"\n📡 Data Source: {weather['data_source']}")
        print(f"{'='*70}")

if __name__ == "__main__":
    print("\n🌾 AI CROP MONITORING - REAL WEATHER TEST\n")
    asyncio.run(test_locations())