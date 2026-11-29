
from services.air_quality import get_coordinates, get_air_quality
from services.gemini_assistant import generate_ai_response

city = "Prayagraj"

family = {
    "members": ["Adults", "Children"],
    "transport": "Petrol car",
    "outdoor_activity": "Moderate",
    "air_purifier": "No"
}

try:
    location = get_coordinates(city)

    air = get_air_quality(
        location["latitude"],
        location["longitude"]
    )

    print("Connecting to SwachhVayu AI...")

    answer = generate_ai_response(
        question="Create a personalized winter clean-air plan for my family.",
        air_data=air,
        family=family,
        city=city
    )

    print("\n" + "=" * 55)
    print("SWACHHVAYU AI RESPONSE")
    print("=" * 55)
    print(answer)

except Exception as e:
    print("ERROR:", e)
