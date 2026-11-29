
from services.air_quality import (
    get_coordinates,
    get_air_quality,
    get_aqi_status
)

city = "Prayagraj"

try:
    location = get_coordinates(city)

    print("\nLOCATION:", location)

    air = get_air_quality(
        location["latitude"],
        location["longitude"]
    )

    print("\nLIVE AIR QUALITY DATA")
    print("----------------------")
    print("AQI:", air["aqi"])
    print("Status:", get_aqi_status(air["aqi"])[0])
    print("PM2.5:", air["pm25"])
    print("PM10:", air["pm10"])
    print("NO2:", air["no2"])
    print("Ozone:", air["ozone"])
    print("Updated:", air["time"])

except Exception as e:
    print("ERROR:", e)
