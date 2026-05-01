import pandas as pd
from geopy.geocoders import Nominatim
from sklearn.ensemble import RandomForestClassifier
import joblib
import datetime

# Load dataset
df = pd.read_csv("data/cleaned_data.csv")

# Clean column names
df.columns = df.columns.str.strip().str.lower()
df['state'] = df['state'].str.strip().str.lower()

# Load trained model
model = joblib.load("model.pkl")

# Initialize geolocator
geolocator = Nominatim(user_agent="women_safety_app")

def get_state(lat, lon):
    try:
        location = geolocator.reverse(f"{lat}, {lon}", timeout=5)
        address = location.raw.get('address', {})
        return address.get('state', '').lower()
    except:
        return None

def predict_risk(lat, lon):

    # 🔥 Step 1: Get real state from location
    state = get_state(lat, lon)

    if not state:
        return "⚠️ Unable to detect location"

    # 🔥 Step 2: Get crime data
    row = df[df['state'] == state]

    if row.empty:
        return "⚠️ No data for this area"

    crime = row['crime_count'].values[0]

    # 🔥 Step 3: Prepare ML input
    now = datetime.datetime.now()
    hour = now.hour
    day = now.weekday()

    data = [[lat, lon, hour, day]]

    pred = model.predict(data)[0]

    # 🔥 Combine ML + crime logic
    if crime > 30000 or pred == 2:
        return "🚨 HIGH RISK AREA"
    elif crime > 10000 or pred == 1:
        return "⚠️ MEDIUM RISK"
    else:
        return "✅ SAFE AREA"