
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def generate_ai_response(question, air_data, family, city):

    # Load API configuration
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

    # Streamlit Cloud secrets fallback
    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("GEMINI_API_KEY")
            model = st.secrets.get("GEMINI_MODEL", model)
        except Exception:
            pass

    if not api_key:
        raise ValueError(
            "Gemini API key missing. Configure GEMINI_API_KEY in .env or Streamlit Secrets."
        )

    # AI prompt
    prompt = f"""
You are SwachhVayu AI, an intelligent urban air quality assistant.

LOCATION: {city}
AIR QUALITY DATA: {air_data}
FAMILY PROFILE: {family}

USER QUESTION:
{question}

Create a practical, personalized clean-air plan.

Include:
1. Current air-quality explanation.
2. Morning, afternoon and evening recommendations.
3. Indoor air-quality improvements.
4. Advice for children and elderly people, if relevant.
5. Sustainable transport alternatives.
6. Explain why each recommendation matters.

Use affordable and realistic suggestions.
Never invent air-quality readings.
Do not diagnose medical conditions.
Clearly distinguish estimated/modelled data from official monitoring station readings.
Do not recommend outdoor exercise during hazardous air quality.
Do not claim that indoor plants replace air filtration.
"""

    print("1. Initializing Gemini client...", flush=True)

    client = genai.Client(api_key=api_key)

    print(f"2. Sending request to {model}...", flush=True)

    # Retry Gemini request three times
    for attempt in range(1, 4):

        try:
            print(f"Gemini attempt {attempt}/3...", flush=True)

            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    http_options=types.HttpOptions(
                        timeout=30000
                    ),
                    max_output_tokens=1500,
                    temperature=0.7
                )
            )

            if response.text:
                print("3. Gemini response received.", flush=True)
                return response.text

            raise ValueError("Gemini returned an empty response.")

        except Exception as error:

            print(
                f"Gemini attempt {attempt} failed: {repr(error)}",
                flush=True
            )

            if attempt < 3:
                wait_time = attempt * 5

                print(
                    f"Retrying in {wait_time} seconds...",
                    flush=True
                )

                time.sleep(wait_time)

    # Local fallback if Gemini is unavailable
    print("Gemini unavailable. Using local fallback.", flush=True)

    aqi = air_data.get("aqi")
    pm25 = air_data.get("pm25")

    if aqi is None:
        air_status = "Current AQI is unavailable."
        outdoor_advice = (
            "Check local air-quality advisories before outdoor activities."
        )

    elif aqi <= 50:
        air_status = "Air quality is Good."
        outdoor_advice = (
            "Normal outdoor activities are generally reasonable."
        )

    elif aqi <= 100:
        air_status = "Air quality is Moderate."
        outdoor_advice = (
            "Sensitive individuals should monitor symptoms and local advisories."
        )

    elif aqi <= 150:
        air_status = "Air quality is Unhealthy for Sensitive Groups."
        outdoor_advice = (
            "Children and sensitive individuals should reduce prolonged outdoor exertion."
        )

    elif aqi <= 200:
        air_status = "Air quality is Unhealthy."
        outdoor_advice = (
            "Reduce outdoor exertion and consider moving activities indoors."
        )

    elif aqi <= 300:
        air_status = "Air quality is Very Unhealthy."
        outdoor_advice = (
            "Avoid outdoor exercise and minimize unnecessary outdoor exposure."
        )

    else:
        air_status = "Air quality is Hazardous."
        outdoor_advice = (
            "Stay indoors where possible, use effective particle filtration, "
            "and follow official health advisories."
        )

    return f"""
# SwachhVayu AI — Clean Air Guidance

**Location:** {city}

**Current air quality:** {air_status}

**US AQI:** {aqi if aqi is not None else "Unavailable"}

**PM2.5:** {pm25 if pm25 is not None else "Unavailable"}

*Note: These readings may be model-based estimates and are not necessarily official monitoring-station measurements.*

## Your clean-air action plan

### Morning
- Check the latest air-quality reading before planning outdoor activities.
- Avoid outdoor exercise when pollution levels are unhealthy.
- Keep windows closed during periods of high outdoor pollution.

### Afternoon
- {outdoor_advice}
- Prefer public transport or shared rides where practical.
- Avoid unnecessary vehicle idling.

### Evening
- Check local air-quality updates before opening windows.
- Keep indoor spaces free from tobacco smoke, incense and unnecessary combustion.
- Use a properly sized HEPA air purifier if available.

## Indoor air improvements
- Reduce dust by damp mopping and wet wiping surfaces.
- Improve ventilation when outdoor air quality is better.
- Consider a correctly sized HEPA purifier for particle removal.
- Remember that HEPA filters do not remove every gaseous pollutant.

## Family precautions
- Pay particular attention to children and older adults.
- Reduce prolonged outdoor exertion during unhealthy conditions.
- Follow local health advisories and seek medical advice for concerning symptoms.

## Sustainable choices
- Combine errands into fewer journeys.
- Use public transport or carpool where practical.
- Avoid unnecessary vehicle idling.

## Important
This is a locally generated backup response because the Gemini service is temporarily unavailable.

Your question:
{question}

Family profile:
{family}

For a more personalized AI-generated answer, try again when the Gemini service is available.
"""
