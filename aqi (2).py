from fastapi import APIRouter, Query
import requests

router = APIRouter()

# --- AQI calculation using CPCB PM2.5 breakpoints ---
def calculate_aqi_pm25(pm25):
    try:
        pm25 = float(pm25)
        if pm25 <= 30:
            return 50 * pm25 / 30
        elif pm25 <= 60:
            return 50 + (50 * (pm25 - 30) / 30)
        elif pm25 <= 90:
            return 100 + (100 * (pm25 - 60) / 30)
        elif pm25 <= 120:
            return 200 + (100 * (pm25 - 90) / 30)
        elif pm25 <= 250:
            return 300 + (100 * (pm25 - 120) / 130)
        else:
            return 400 + (100 * (pm25 - 250) / 250)
    except:
        return None

# --- Regression model to estimate PM2.5 from AOD, humidity, wind ---
def estimate_pm25_from_aod_weather(aod, humidity, wind):
    try:
        pm25 = 12 + (aod * 120) + (humidity * 0.15) - (wind * 0.5)
        return max(pm25, 0)
    except:
        return None

# --- Pollutant data from OpenAQ v3 ---
def get_openaq_v3_pollutants(lat: float, lon: float):
    url = "https://api.openaq.org/v3/latest"
    params = {
        "coordinates": f"{lat},{lon}",
        "radius": 25000,
        "limit": 10,
        "parameters[]": ["pm25", "pm10"]
    }

    try:
        res = requests.get(url, params=params, timeout=10)
        data = res.json()

        pollutants = {}
        for location in data.get("results", []):
            for measurement in location.get("measurements", []):
                param = measurement.get("parameter")
                value = measurement.get("value")
                pollutants[param] = value

        return pollutants or {"error": "No pollutant data found nearby."}
    except Exception as e:
        return {"error": str(e)}

# --- FastAPI endpoint ---
@router.get("/aqi")
def get_aqi(
    lat: float = Query(...),
    lon: float = Query(...),
    wind: float = 10.0,
    humidity: float = 60.0,
    aod: float = 0.2
):
    data = get_openaq_v3_pollutants(lat, lon)

    if "error" in data:
        # Use regression fallback
        estimated_pm25 = estimate_pm25_from_aod_weather(aod, humidity, wind)
        aqi_value = calculate_aqi_pm25(estimated_pm25)

        return {
            "status": "Simulated (Regression)",
            "aqi": round(aqi_value, 1) if aqi_value is not None else None,
            "pm25": round(estimated_pm25, 2) if estimated_pm25 is not None else None,
            "pm10": None,
            "source": "Estimated from AOD + Weather"
        }

    # Use real OpenAQ values
    pm25 = data.get("pm25")
    aqi_value = calculate_aqi_pm25(pm25) if pm25 is not None else None

    return {
        "status": "Success",
        "aqi": round(aqi_value, 1) if aqi_value is not None else None,
        "pm25": pm25,
        "pm10": data.get("pm10"),
        "source": "OpenAQ v3"
    }
