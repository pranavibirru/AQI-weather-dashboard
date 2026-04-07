import requests

def get_weather(lat, lon):
    url = f"http://api.weatherapi.com/v1/current.json"
    params = {
        "key": "f3fa0f7c12f940ad9a192945250607",
        "q": f"{lat},{lon}"
    }
    res = requests.get(url, params=params)
    return res.json()
