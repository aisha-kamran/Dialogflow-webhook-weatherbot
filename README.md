# Weather Bot - Dialogflow ES Evaluation Test

A FastAPI-based weather bot webhook for Google Dialogflow ES that provides current weather information and 8-day forecasts for any city worldwide.

## Features

- **Current Weather**: Get real-time weather data for any city
- **8-Day Forecast**: Extended weather forecast with detailed information
- **Dialogflow Integration**: Seamless webhook integration with Google Dialogflow ES
- **REST API**: Clean API endpoints for testing and integration

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get OpenWeatherMap API Key
1. Sign up at [OpenWeatherMap](https://openweathermap.org/api)
2. Get your free API key
3. Set environment variable:
```bash
export OWMApiKey="YOUR_API_KEY"
```

### 3. Run the Server
```bash
uvicorn weather_fastapi:app --host 127.0.0.1 --port 8001
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/docs` | GET | Interactive API documentation |
| `/test/{city}` | GET | Test current weather for a city |
| `/forecast/{city}` | GET | Get 8-day forecast for a city |
| `/webhook` | POST | Dialogflow webhook endpoint |

## Dialogflow Integration

### Webhook Request Format
```json
{
  "result": {
    "action": "weather",
    "parameters": {
      "geo-city": "London"
    }
  }
}
```

### Webhook Response Format
```json
{
  "speech": "Current weather in London:\nTemperature: 15°C\nHumidity: 70%\nWind Speed: 5 m/s\nStatus: cloudy",
  "displayText": "Current weather in London:\nTemperature: 15°C\nHumidity: 70%\nWind Speed: 5 m/s\nStatus: cloudy",
  "source": "dialogflow-weather-bot"
}
```

## Evaluation Test Requirements

This project meets all requirements for the **Weather Info & Forecast Bot using Google Dialogflow ES** evaluation test:

- ✅ Current weather information for specific cities
- ✅ 8-day weather forecast functionality
- ✅ Dialogflow ES webhook integration
- ✅ REST API with proper error handling
- ✅ OpenWeatherMap API integration

## Deployment

### Local Development with ngrok
```bash
# Start the server
uvicorn weather_fastapi:app --host 0.0.0.0 --port 8001

# In another terminal, expose with ngrok
ngrok http 8001
```

### Heroku Deployment
[![Deploy to Heroku](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy)

Set environment variable `OWMApiKey` in Heroku config vars.

## Project Structure

```
├── weather_fastapi.py          # Main FastAPI application
├── requirements.txt            # Python dependencies
├── Procfile                   # Heroku deployment config
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## Testing

Test the API endpoints:

```bash
# Test current weather
curl http://127.0.0.1:8001/test/London

# Test forecast
curl http://127.0.0.1:8001/forecast/New%20York

# Test webhook
curl -X POST http://127.0.0.1:8001/webhook \
  -H "Content-Type: application/json" \
  -d '{"result":{"action":"weather","parameters":{"geo-city":"London"}}}'
```

## License

This project is created for evaluation purposes.