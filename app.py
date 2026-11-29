
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

from services.air_quality import (
    get_coordinates,
    get_air_quality,
    get_aqi_status
)
from services.gemini_assistant import generate_ai_response


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="SwachhVayu AI",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F5F8FC;
    color: #172B3A;
}

/* Headings */
h1, h2, h3, h4, h5, h6 {
    color: #123B46 !important;
    font-weight: 750 !important;
}

/* General text */
p, li, label {
    color: #263B4A;
}

.subtitle {
    color: #526778 !important;
    font-size: 16px;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 20px;
    border: 1px solid #DCE6EE;
    border-radius: 14px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #526778 !important;
}

[data-testid="stMetricValue"] {
    color: #123B46 !important;
    font-weight: 800 !important;
}

/* Captions */
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: #526778 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #EAF3F7;
}

/* Dropdowns, select boxes and multiselects */
[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #B8C9D5 !important;
}

[data-baseweb="select"] *,
[data-baseweb="select"] input {
    color: #172B3A !important;
    -webkit-text-fill-color: #172B3A !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"],
[data-baseweb="menu"] ul {
    background-color: #FFFFFF !important;
}

[data-baseweb="menu"] li,
[data-baseweb="menu"] [role="option"] {
    background-color: #FFFFFF !important;
    color: #172B3A !important;
}

[data-baseweb="menu"] li:hover,
[data-baseweb="menu"] [role="option"]:hover {
    background-color: #EAF3F7 !important;
}

/* Text inputs and text areas */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    color: #172B3A !important;
    -webkit-text-fill-color: #172B3A !important;
    border: 1px solid #B8C9D5 !important;
    border-radius: 8px !important;
}

/* Input placeholders */
input::placeholder,
textarea::placeholder {
    color: #718096 !important;
    -webkit-text-fill-color: #718096 !important;
}

/* Radio buttons and checkboxes */
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label {
    color: #263B4A !important;
}

/* Tabs */
button[data-baseweb="tab"] {
    color: #365565 !important;
    font-weight: 600;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #087F68 !important;
}

/* Buttons */
.stButton button {
    border-radius: 10px;
    font-weight: 600;
}

/* Chat input */
[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #172B3A !important;
    -webkit-text-fill-color: #172B3A !important;
}

/* Slider labels */
[data-testid="stSlider"] {
    color: #263B4A !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "air_data" not in st.session_state:
    st.session_state.air_data = None

if "location" not in st.session_state:
    st.session_state.location = None

if "daily_plan" not in st.session_state:
    st.session_state.daily_plan = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ---------------- SIDEBAR ----------------

st.sidebar.markdown("# 🌿 SwachhVayu AI")
st.sidebar.caption("Your intelligent clean-air companion")

st.sidebar.divider()

city = st.sidebar.text_input(
    "Enter your city",
    value="Prayagraj"
)

st.sidebar.markdown("### 👨‍👩‍👧 Household Profile")

members = st.sidebar.multiselect(
    "Who lives in your household?",
    ["Adults", "Children", "Senior citizens", "Infants"],
    default=["Adults", "Children"]
)

transport = st.sidebar.selectbox(
    "Primary transport",
    ["Petrol car", "Diesel car", "Electric vehicle",
     "Two-wheeler", "Public transport", "Walking/Cycling"]
)

outdoor_activity = st.sidebar.selectbox(
    "Outdoor activity level",
    ["Low", "Moderate", "High"]
)

air_purifier = st.sidebar.selectbox(
    "Do you have an air purifier?",
    ["Yes", "No"]
)

family = {
    "members": members,
    "transport": transport,
    "outdoor_activity": outdoor_activity,
    "air_purifier": air_purifier
}

st.sidebar.divider()

refresh = st.sidebar.button(
    "🔄 Refresh air quality",
    use_container_width=True
)

if refresh:
    st.session_state.air_data = None
    st.session_state.location = None
    st.session_state.daily_plan = None
    st.session_state.chat_history = []


# ---------------- FETCH AIR QUALITY ----------------

if st.session_state.air_data is None:

    with st.spinner(f"Fetching air quality for {city}..."):

        try:
            location = get_coordinates(city)

            air = get_air_quality(
                location["latitude"],
                location["longitude"]
            )

            st.session_state.location = location
            st.session_state.air_data = air

        except Exception as error:
            st.error(f"Unable to fetch air quality: {error}")
            st.info("Check your internet connection or try another city.")
            st.stop()


air = st.session_state.air_data
location = st.session_state.location

aqi = air.get("aqi")
status, status_color = get_aqi_status(aqi) if aqi is not None else (
    "Unavailable", "gray"
)


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">🌿 SwachhVayu AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Understand your air. Protect your family. Build a cleaner future.</div>',
    unsafe_allow_html=True
)

st.write("")

st.caption(
    f"📍 {location['name']}, {location.get('country', '')} "
    f"| Last updated: {air.get('time', 'Unavailable')}"
)

st.divider()


# ---------------- AIR QUALITY OVERVIEW ----------------

st.markdown("### 🌍 Live Air Quality Overview")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "US AQI",
        aqi if aqi is not None else "N/A",
        help="US Air Quality Index, not the Indian CPCB AQI scale."
    )

with c2:
    st.metric(
        "PM2.5",
        f"{air['pm25']} µg/m³" if air.get("pm25") is not None else "N/A"
    )

with c3:
    st.metric(
        "PM10",
        f"{air['pm10']} µg/m³" if air.get("pm10") is not None else "N/A"
    )

with c4:
    st.metric(
        "Ozone",
        f"{air['ozone']} µg/m³" if air.get("ozone") is not None else "N/A"
    )


if aqi is not None:
    if aqi <= 50:
        st.success(f"Air quality: {status}")
    elif aqi <= 100:
        st.warning(f"Air quality: {status}")
    else:
        st.error(f"Air quality: {status}")

st.caption(
    "Data source: Open-Meteo Air Quality API. "
    "These are model-based estimates and may not match official CPCB monitoring stations."
)

st.divider()


# ---------------- TABS ----------------

tab1, tab2, tab3, tab4 = st.tabs([
    "🏠 Daily Action Plan",
    "🤖 Ask SwachhVayu",
    "🌱 Eco Impact",
    "📊 Air Trends"
])


# ---------------- TAB 1: DAILY PLAN ----------------

with tab1:

    st.markdown("### Your Personalized Clean-Air Plan")

    st.write(
        "Generate practical recommendations using your location, "
        "current air quality and household profile."
    )

    if st.button("✨ Generate My Daily Plan", key="daily_plan_button"):

        with st.spinner("SwachhVayu AI is preparing your plan..."):

            try:
                st.session_state.daily_plan = generate_ai_response(
                    question="Create a complete personalized daily clean-air plan.",
                    air_data=air,
                    family=family,
                    city=city
                )

            except Exception as error:
                st.error(f"Unable to generate plan: {error}")

    if st.session_state.daily_plan:
        st.markdown(st.session_state.daily_plan)


# ---------------- TAB 2: AI CHAT ----------------

with tab2:

    st.markdown("### Ask Your Clean-Air Assistant")

    st.write(
        "Ask questions about pollution, family safety, indoor air quality "
        "and sustainable daily habits."
    )

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask SwachhVayu anything about air quality..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                answer = generate_ai_response(
                    question=question,
                    air_data=air,
                    family=family,
                    city=city
                )

                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })


# ---------------- TAB 3: ECO IMPACT ----------------

with tab3:

    st.markdown("### 🌱 Your Sustainable Impact Simulator")

    st.write(
        "Estimate the carbon emissions avoided by choosing "
        "shared or lower-emission transport."
    )

    distance = st.number_input(
        "Daily car travel distance (km)",
        min_value=0.0,
        max_value=500.0,
        value=20.0,
        step=1.0
    )

    days = st.slider(
        "Days per month",
        min_value=1,
        max_value=31,
        value=22
    )

    reduction = st.slider(
        "Percentage of car travel replaced",
        min_value=0,
        max_value=100,
        value=30
    )

    # Illustrative assumption, not a measured vehicle-specific value.
    emission_factor = 0.20

    avoided_km = distance * days * (reduction / 100)
    avoided_co2 = avoided_km * emission_factor

    e1, e2, e3 = st.columns(3)

    e1.metric("Travel replaced", f"{avoided_km:.1f} km/month")
    e2.metric("Estimated CO₂ avoided", f"{avoided_co2:.1f} kg/month")
    e3.metric("Yearly estimate", f"{avoided_co2 * 12:.1f} kg/year")

    st.info(
        "Illustrative estimate using 0.20 kg CO₂ per vehicle-km. "
        "Actual emissions depend on vehicle, fuel, occupancy and replacement transport. "
        "This does not calculate a reduction in PM2.5 or AQI."
    )

    st.markdown("#### Small actions, meaningful change")

    st.write("- Prefer public transport when practical.")
    st.write("- Share rides to reduce individual vehicle journeys.")
    st.write("- Combine errands into fewer trips.")
    st.write("- Avoid unnecessary engine idling.")


# ---------------- TAB 4: AIR TRENDS ----------------

with tab4:

    st.markdown("### 📊 Hourly Air Quality Trends")

    hourly = air.get("hourly", {})

    if hourly and hourly.get("time"):

        df = pd.DataFrame({
            "Time": pd.to_datetime(hourly["time"]),
            "US AQI": hourly.get("us_aqi", []),
            "PM2.5": hourly.get("pm2_5", [])
        })

        df = df.dropna(subset=["Time"])

        metric = st.selectbox(
            "Select pollutant/index",
            ["US AQI", "PM2.5"]
        )

        if metric in df.columns and df[metric].notna().any():

            fig = px.line(
                df,
                x="Time",
                y=metric,
                markers=True,
                title=f"Hourly {metric} Trend",
                template="plotly_white"
            )

            fig.update_layout(
                xaxis_title="Time",
                yaxis_title=metric,
                hovermode="x unified"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("Hourly data for this metric is unavailable.")

    else:
        st.info("Hourly air-quality data is currently unavailable.")


# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#64748b;padding:15px;">
        <b>SwachhVayu AI</b> — Breathe Better. Live Better. <br>
        AI-powered urban air quality awareness and sustainable living.
        <br><br>
        Built for Hack2Skill Virtual Prompts War 2026
    </div>
    """,
    unsafe_allow_html=True
)
