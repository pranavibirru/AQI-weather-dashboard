from fastapi import APIRouter, Query
import requests

router = APIRouter()

@router.get("/info")
def get_all_info(lat: float = Query(...), lon: float = Query(...)):
    response = {
        "weather": {},
        "aqi": {},
        "aod": {}
    }

    try:
        weather_url = f"http://api.weatherapi.com/v1/current.json?key=f3fa0f7c12f940ad9a192945250607&q={lat},{lon}"
        res = requests.get(weather_url, timeout=10)
        weather_data = res.json()
        response["weather"] = weather_data
    except Exception as e:
        response["weather"] = {"error": str(e)}

    try:
        response["aod"] = {
            "location": {"lat": lat, "lon": lon},
            "aod_value": 0.32,
            "source": "Simulated NASA Giovanni"
        }
    except Exception as e:
        response["aod"] = {"error": str(e)}

    try:
        wind = response["weather"]["current"]["wind_kph"]
        humidity = response["weather"]["current"]["humidity"]
        aod_value = response["aod"]["aod_value"]

        aqi_url = f"http://127.0.0.1:8000/aqi?lat={lat}&lon={lon}&wind={wind}&humidity={humidity}&aod={aod_value}"
        aqi_res = requests.get(aqi_url, timeout=10)
        response["aqi"] = aqi_res.json()
    except Exception as e:
        response["aqi"] = {"status": "Unavailable", "error": str(e)}

    return response
