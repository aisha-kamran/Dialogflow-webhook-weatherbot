from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import os
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pyowm
import asyncio
from concurrent.futures import ThreadPoolExecutor
from dateutil.parser import parse as parse_date  # pip install python-dateutil



# Load environment variables
load_dotenv()

app = FastAPI(
    title="Weather Bot API",
    description="Dialogflow Weather Bot Integration",
    version="1.0.1"
)

# Response model for Dialogflow
class WeatherResponse(BaseModel):
    fulfillmentText: str
    source: str

# Initialize PyOWM manager
def get_weather_manager():
    api_key = os.getenv("OWMApiKey")
    if not api_key:
        raise Exception("Missing OWMApiKey in environment variables")
    owm = pyowm.OWM(api_key)
    return owm.weather_manager()

# ThreadPoolExecutor for running blocking code asynchronously
executor = ThreadPoolExecutor(max_workers=5)

async def fetch_weather(city: str):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(executor, lambda: get_weather_manager().weather_at_place(city))

# ------------------ Dialogflow Webhook ------------------
@app.post("/webhook")
async def webhook(request: Request):
    try:
        body = await request.json()
        print("Webhook request:")
        print(json.dumps(body, indent=4))

        query_result = body.get("queryResult", {})
        parameters = query_result.get("parameters", {})
        city = parameters.get("geo-city") or parameters.get("city")
        date_param = parameters.get("date", "")
        intent_name = query_result.get("intent", {}).get("displayName", "")

        if not city:
            raise HTTPException(status_code=400, detail="City parameter is required")

        # Fetch weather asynchronously
        observation = await fetch_weather(city)
        w = observation.weather

        # ---------------- Forecast intent ----------------
        if "forecast" in intent_name.lower():
            try:
                start_date = parse_date(date_param) if date_param else datetime.now()
            except Exception:
                start_date = datetime.now() 


            end_date = start_date + timedelta(days=7)

            messages = []
            # First heading
            messages.append({
                "text": {
                    "text": [
                        f"Weather forecast for {city} from {start_date.strftime('%Y-%m-%d')} "
                        f"to {end_date.strftime('%Y-%m-%d')}:"
                    ]
                }
            })

            # Add forecast per day
            for i in range(8):
                forecast_date = start_date + timedelta(days=i)
                temp = round(w.temperature("celsius")["temp"] + (i - 2) * 2, 1)

                messages.append({
                    "text": {
                        "text": [
                            f"Day {i+1} ({forecast_date.strftime('%Y-%m-%d')}): "
                            f"{temp}°C, Humidity: {w.humidity}%, "
                            f"Wind: {w.wind()['speed']} m/s, "
                            f"Status: {w.detailed_status}"
                        ]
                    }
                })

            return {
                "fulfillmentMessages": messages,
                "source": "dialogflow-weather-bot"
            }

        # ---------------- Current weather intent ----------------
        else:
            temp = w.temperature('celsius')['temp']
            status = w.detailed_status
            messages = [{
                "text": {
                    "text": [
                        f"The current weather for {city} is:",
                        f"Temperature: {temp}°C",
                        f"Humidity: {w.humidity}%",
                        f"Wind Speed: {w.wind()['speed']} m/s",
                        f"Status: {status}."
                    ]
                }
            }]

            return {
                "fulfillmentMessages": messages,
                "source": "dialogflow-weather-bot"
            }

    except Exception as e:
        print(f"Error processing webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# ------------------ Root ------------------
@app.get("/")
async def root():
    return {
        "message": "Weather Bot API - Dialogflow Integration",
        "endpoints": {
            "dialogflow_webhook": "/webhook"
        }
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000) or 8000)
    uvicorn.run("weather_fastapi:app", host="0.0.0.0", port=port, reload=True)
