# aqi_openaq.py
import requests
from fastapi import APIRouter, HTTPException

router = APIRouter()

@router.get("/aqi")
def get_aqi(city: str = "Hyderabad"):
    url = f"https://api.openaq.org/v2/latest?city={city}&country=IN"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if not data['results']:
            raise HTTPException(status_code=404, detail="No AQI data found for this city.")

        measurements = data['results'][0]['measurements']
        pollutants = {
            item['parameter']: {
                "value": item['value'],
                "unit": item['unit'],
                "lastUpdated": item['lastUpdated']
            }
            for item in measurements
        }

        return {
            "city": city,
            "location": data['results'][0]['location'],
            "pollutants": pollutants
        }

    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Error fetching AQI data: {str(e)}")
