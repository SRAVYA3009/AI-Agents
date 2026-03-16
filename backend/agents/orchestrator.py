import logging
import asyncio
import uuid
import sys
import os
from typing import Dict, Any
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.satellite_agent import SatelliteAgent
from agents.crop_health_agent import crop_health_agent
from agents.weather_agent import weather_agent
from agents.report_agent import report_agent
from agents.email_agent import email_agent

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """Orchestrates all agents"""
    
    def __init__(self):
        self.analysis_history = {}
        self.satellite_agent = SatelliteAgent()
    
    async def run_analysis(self, 
                          field_coords: Dict[str, Any],
                          crop_type: str,
                          soil_moisture: float,
                          manager_email: str) -> Dict[str, Any]:
        """Run all agents in sequence"""
        try:
            analysis_id = str(uuid.uuid4())
            logger.info(f"\n{'='*70}")
            logger.info(f"🚀 STARTING ANALYSIS: {analysis_id}")
            logger.info(f"📍 Location: {field_coords['latitude']}, {field_coords['longitude']}")
            logger.info(f"🌾 Crop: {crop_type}")
            logger.info(f"{'='*70}\n")
            
            lat = field_coords['latitude']
            lon = field_coords['longitude']
            
            # Step 1: Get satellite data
            logger.info("1️⃣  Getting satellite data...")
            satellite_data = await self.satellite_agent.get_satellite_data(lat, lon)
            logger.info(f"✅ Satellite - NDVI: {satellite_data['ndvi']}, Moisture: {satellite_data['soil_moisture']}%")
            
            # Step 2: Get weather data
            logger.info("2️⃣  Getting weather data...")
            weather_data = await weather_agent.get_weather(lat, lon)
            logger.info(f"✅ Weather - Temp: {weather_data['current']['temp_fahrenheit']}°F, Humidity: {weather_data['current']['humidity']}%")
            
            # Step 3: Analyze health
            logger.info("3️⃣  Analyzing crop health...")
            health_analysis = await crop_health_agent.analyze_health(
                satellite_data, 
                weather_data,
                crop_type,
                soil_moisture
            )
            logger.info(f"✅ Health - Score: {health_analysis['health_score']}, Risk: {health_analysis['risk_level']}")
            
            # Step 4: Generate report
            logger.info("4️⃣  Generating report...")
            report = await report_agent.generate_report(
                field_coords,
                satellite_data,
                health_analysis,
                weather_data,
                crop_type
            )
            logger.info(f"✅ Report generated")
            
            # Prepare result
            result = {
                "analysis_id": analysis_id,
                "field_coords": field_coords,
                "crop_type": crop_type,
                "satellite_data": satellite_data,
                "health_analysis": health_analysis,
                "weather_data": weather_data,
                "report": report,
                "report_preview": {
                    "field_name": report['field_name'],
                    "health_score": health_analysis['health_score'],
                    "risk_level": health_analysis['risk_level'],
                    "key_recommendations": health_analysis['recommendations'][:3]
                }
            }
            
            self.analysis_history[analysis_id] = result
            
            logger.info(f"\n{'='*70}")
            logger.info(f"✅ ANALYSIS COMPLETE: {analysis_id}")
            logger.info(f"{'='*70}\n")
            
            return result
        
        except Exception as e:
            logger.error(f"❌ ORCHESTRATION ERROR: {str(e)}")
            raise
    
    async def send_report_email(self, 
                               analysis_result: Dict[str, Any],
                               recipient_email: str,
                               crop_type: str):
        """Send report email"""
        try:
            await email_agent.send_report(
                recipient_email,
                analysis_result['report'],
                crop_type
            )
        except Exception as e:
            logger.error(f"Email error: {str(e)}")
    
    async def get_analysis(self, analysis_id: str) -> Dict[str, Any]:
        """Get previous analysis"""
        if analysis_id not in self.analysis_history:
            raise ValueError("Analysis not found")
        return self.analysis_history[analysis_id]

orchestrator = AgentOrchestrator()