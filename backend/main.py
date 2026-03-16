from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging
import os
import sys
from dotenv import load_dotenv
from typing import Optional

sys.path.insert(0, os.path.dirname(__file__))

from agents.orchestrator_location import orchestrator_location

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Agriculture Monitoring", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalysisRequest(BaseModel):
    location_name: str  # LOCATION NAME - NOT COORDINATES!
    crop_type: str
    manager_email: str
    soil_moisture: Optional[float] = 65.0
    send_email: bool = True

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "AI Agriculture Monitoring"}

@app.post("/analyze_field")
async def analyze_field(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """
    Analyze field by LOCATION NAME
    - Gets weather for location
    - Analyzes yearly climate
    - Checks crop suitability
    - Sends email report
    """
    try:
        logger.info(f"\n{'='*70}")
        logger.info(f"📍 ANALYSIS REQUEST: {request.location_name}")
        logger.info(f"{'='*70}\n")
        
        # Run full analysis with location name
        result = await orchestrator_location.run_analysis(
            location_name=request.location_name,
            crop_type=request.crop_type,
            soil_moisture=request.soil_moisture,
            manager_email=request.manager_email
        )
        
        # Send email if requested
        if request.send_email:
            background_tasks.add_task(
                orchestrator_location.send_report_email,
                result,
                request.manager_email,
                request.crop_type
            )
        
        return {
            "status": "success",
            "message": "Analysis completed",
            "analysis_id": result['analysis_id'],
            "report": result['report'],
            "weather_data": result['weather_data'],
            "crop_type": request.crop_type,
            "report_preview": {
                "location": result['report'].get('location_name', 'Unknown'),
                "temperature": result['weather_data']['current_weather'].get('temperature_fahrenheit', 'N/A'),
                "crop_suitable": request.crop_type in result['weather_data']['agricultural_insights'].get('suitable_crops', [])
            }
        }
    
    except ValueError as e:
        logger.error(f"❌ Location Error: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)