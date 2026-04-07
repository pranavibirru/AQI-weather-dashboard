def get_aod(lat, lon):
    return {
        "location": {"lat": lat, "lon": lon},
        "aod_value": 0.32,
        "source": "Simulated NASA Giovanni"
    }
