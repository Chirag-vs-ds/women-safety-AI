import streamlit as st
from streamlit_geolocation import streamlit_geolocation
import folium
from streamlit_folium import st_folium
from folium.plugins import HeatMap
import pandas as pd
import datetime
from predict import predict_risk
import webbrowser
import urllib.parse

def send_whatsapp(lat, lon, risk):
    message = f"🚨 EMERGENCY ALERT 🚨\nRisk: {risk}\nLocation: https://maps.google.com/?q={lat},{lon}"
    
    encoded_msg = urllib.parse.quote(message)
    
    # Replace with your phone number (with country code)
    phone_number = "9691446931"
    
    url = f"https://wa.me/{phone_number}?text={encoded_msg}"
    
    webbrowser.open(url)

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(page_title="Women Safety AI", layout="centered")

st.title("🚨 Women Safety Risk Prediction System")
st.write("AI-based real-time safety alert system")

# ---------------------------
# SESSION STATE (FIX FLICKER)
# ---------------------------
if "result" not in st.session_state:
    st.session_state.result = None
    st.session_state.color = "green"
    st.session_state.score = 30

# ---------------------------
# GET LOCATION
# ---------------------------
location = streamlit_geolocation()

lat = 28.7041
lon = 77.1025

if location and location.get("latitude") and location.get("longitude"):
    lat = location["latitude"]
    lon = location["longitude"]
    st.success("📍 Location detected successfully")
else:
    st.warning("📍 GPS not detected. Using manual input")
    lat = st.number_input("Enter Latitude", value=lat)
    lon = st.number_input("Enter Longitude", value=lon)

# ---------------------------
# TIME WARNING
# ---------------------------
hour = datetime.datetime.now().hour
if hour >= 20 or hour <= 5:
    st.warning("🌙 Night time detected: Higher risk")

# ---------------------------
# BUTTON (NO RELOAD ISSUE)
# ---------------------------
if st.button("🔍 Check Safety"):

    result = predict_risk(lat, lon)
    st.session_state.result = result

    if "HIGH" in result:
        st.session_state.color = "red"
        st.session_state.score = 90
    elif "MEDIUM" in result:
        st.session_state.color = "orange"
        st.session_state.score = 60
    else:
        st.session_state.color = "green"
        st.session_state.score = 30

# ---------------------------
# SHOW RESULT (STABLE)
# ---------------------------
if st.session_state.result:

    st.subheader("🚦 Risk Level")

    if "HIGH" in st.session_state.result:
        st.error(st.session_state.result)
    elif "MEDIUM" in st.session_state.result:
        st.warning(st.session_state.result)
    else:
        st.success(st.session_state.result)

    st.progress(st.session_state.score)
    st.metric("Risk Score", f"{st.session_state.score}%")

# ---------------------------
# MAP (NO FLICKER)
# ---------------------------
st.subheader("🗺️ Location Map")

m = folium.Map(
    location=[lat, lon],
    zoom_start=12,
    control_scale=True,
    tiles="OpenStreetMap"
)

# Marker (fixed)
from folium import DivIcon

# 🔥 Dynamic color based on risk
color = st.session_state.color

# 🔥 Animated pulse marker
pulse_icon = f"""
<div style="position: relative; width: 20px; height: 20px;">
    
    <div style="
        position: absolute;
        width: 20px;
        height: 20px;
        background: {color};
        border-radius: 50%;
        animation: pulse 1.5s infinite;
    "></div>

    <div style="
        position: absolute;
        width: 10px;
        height: 10px;
        background: white;
        border-radius: 50%;
        top: 5px;
        left: 5px;
    "></div>
</div>

<style>
@keyframes pulse {{
    0% {{
        transform: scale(1);
        opacity: 1;
    }}
    70% {{
        transform: scale(2.5);
        opacity: 0;
    }}
    100% {{
        transform: scale(1);
        opacity: 0;
    }}
}}
</style>
"""

# 🔥 Add animated marker
folium.Marker(
    location=[lat, lon],
    icon=DivIcon(html=pulse_icon),
    tooltip=st.session_state.result if st.session_state.result else "Your Location"
).add_to(m)

# Heatmap (safe load)
try:
    df = pd.read_csv("data/model_data.csv")
    heat_data = df[['latitude','longitude','crime_rate']].values.tolist()
    HeatMap(heat_data).add_to(m)
    
except:
    pass

# Render map (stable)
st_folium(m, width=700, height=500, returned_objects=[])

# ---------------------------
# SOS BUTTON
# ---------------------------
st.markdown("## 🚨 Emergency Help")

if st.button("🚨 SOS"):

    st.error("Emergency Triggered!")
    
    send_whatsapp(lat, lon, st.session_state.result)

    st.success("📱 Opening WhatsApp with alert message...")

# ---------------------------
# FOOTER
# ---------------------------
st.markdown("---")
st.markdown("### 🔐 Stay Safe, Stay Smart")
st.caption("AI-based Women Safety System | Minor Project")