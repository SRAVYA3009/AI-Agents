import logging
import asyncio
import uuid
import sys
import os
from typing import Dict, Any

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.weather_agent_enhanced import enhanced_weather_agent
from agents.report_agent_location import report_agent_location
from agents.email_agent import email_agent

logger = logging.getLogger(__name__)

class OrchestratorLocation:
    """Orchestrator for location-based analysis"""
    
    def __init__(self):
        self.analysis_history = {}
    
    async def run_analysis(self,
                          location_name: str,
                          crop_type: str,
                          soil_moisture: float,
                          manager_email: str) -> Dict[str, Any]:
        """Run complete analysis by location name"""
        try:
            analysis_id = str(uuid.uuid4())
            
            logger.info(f"\n{'='*70}")
            logger.info(f"🚀 STARTING ANALYSIS: {analysis_id}")
            logger.info(f"📍 Location: {location_name}")
            logger.info(f"🌾 Crop: {crop_type}")
            logger.info(f"{'='*70}\n")
            
            # Step 1: Get COMPLETE weather analysis (current + yearly)
            logger.info("1️⃣  Analyzing weather for location...")
            weather_data = await enhanced_weather_agent.analyze_location_weather(location_name)
            logger.info(f"✅ Weather analysis complete")
            
            # Step 2: Generate location-specific report
            logger.info("2️⃣  Generating location-specific report...")
            report = await report_agent_location.generate_report(
                location_name=location_name,
                weather_data=weather_data,
                crop_type=crop_type,
                soil_moisture=soil_moisture
            )
            logger.info(f"✅ Report generated")
            
            result = {
                "analysis_id": analysis_id,
                "location_name": location_name,
                "crop_type": crop_type,
                "weather_data": weather_data,
                "report": report,
                "timestamp": __import__('datetime').datetime.now().isoformat()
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

orchestrator_location = OrchestratorLocation()