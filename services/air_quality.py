
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

# Retry temporary connection and server errors.
session = requests.Session()

retry_strategy = Retry(
    total=3,
    connect=3,
    read=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)


# Known coordinate fallback for Prayagraj.
CITY_FALLBACKS = {
    "prayagraj": {
        "name": "Prayagraj",
        "country": "India",
        "latitude": 25.4358,
        "longitude": 81.8463
    }
}


def get_coordinates(city):

    try:
        response = session.get(
            GEOCODING_URL,
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=(10, 45)
        )

        response.raise_for_status()
        results = response.json().get("results", [])

        if results:
            place = results[0]

            return {
                "name": place["name"],
                "country": place.get("country", ""),
                "latitude": place["latitude"],
                "longitude": place["longitude"]
            }

        raise ValueError(f"City '{city}' not found.")

    except requests.RequestException as error:

        fallback = CITY_FALLBACKS.get(city.strip().lower())

        if fallback:
            print("Using saved coordinates because geocoding is unavailable.")
            return fallback

        raise ConnectionError(
            f"Location service is unavailable: {error}"
        )


def get_air_quality(latitude, longitude):

    response = session.get(
        AIR_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "us_aqi,pm2_5,pm10,nitrogen_dioxide,ozone",
            "hourly": "us_aqi,pm2_5",
            "timezone": "auto",
            "forecast_days": 1
        },
        timeout=(10, 60)
    )

    response.raise_for_status()

    data = response.json()
    current = data.get("current", {})

    if current.get("us_aqi") is None:
        raise ValueError("Current AQI data is unavailable.")

    return {
        "aqi": current.get("us_aqi"),
        "pm25": current.get("pm2_5"),
        "pm10": current.get("pm10"),
        "no2": current.get("nitrogen_dioxide"),
        "ozone": current.get("ozone"),
        "time": current.get("time"),
        "hourly": data.get("hourly", {}),
        "units": data.get("current_units", {})
    }


def get_aqi_status(aqi):

    if aqi <= 50:
        return "Good", "green"
    elif aqi <= 100:
        return "Moderate", "yellow"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups", "orange"
    elif aqi <= 200:
        return "Unhealthy", "red"
    elif aqi <= 300:
        return "Very Unhealthy", "purple"

    return "Hazardous", "maroon"
