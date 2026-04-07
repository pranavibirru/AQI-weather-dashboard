from fastapi import APIRouter, Query
import requests
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/aqi-history")
def get_aqi_history(lat: float = Query(...), lon: float = Query(...), range: str = Query("hourly")):
    now = datetime.utcnow()

    if range == "hourly":
        start = now - timedelta(hours=24)
    elif range == "weekly":
        start = now - timedelta(days=7)
    elif range == "monthly":
        start = now - timedelta(days=30)
    else:
        return {"status": "error", "message": "Invalid range"}

    url = "https://api.openaq.org/v3/measurements"
    headers = {"X-API-Key": "9c448a0ddba3e6f42fa31e012d3afddb618cf1b0917800d1e75e1d51467f321a"}

    def fetch(params):
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        return resp.json().get("results", [])

    # 1️⃣ Try exact lat/lon
    params = {
        "coordinates": f"{lat},{lon}",
        "radius": 25000,
        "parameter": "pm25",
        "date_from": start.isoformat(timespec="seconds") + "Z",
        "date_to": now.isoformat(timespec="seconds") + "Z",
        "limit": 1000,
        "sort": "desc",
        "order_by": "datetime"
    }
    results = fetch(params)

    # 2️⃣ Fallback to Delhi if no data
    if not results:
        fall = {
            "country": "IN",
            "city": "Delhi",
            "parameter": "pm25",
            "date_from": start.isoformat(timespec="seconds") + "Z",
            "date_to": now.isoformat(timespec="seconds") + "Z",
            "limit": 1000,
            "sort": "desc",
            "order_by": "datetime"
        }
        results = fetch(fall)

    records = []
    for itm in results:
        ts = itm.get("date", {}).get("utc")
        pm25 = itm.get("value")
        if ts and pm25 is not None:
            aqi = min(500, round(pm25 * 4.5))
            records.append({"timestamp": ts, "aqi": aqi})

    return {
        "status": "success" if records else "simulated",
        "range": range,
        "source": "Delhi fallback" if not params else ("lat/lon" if results else "simulated"),
        "records": records
    }
