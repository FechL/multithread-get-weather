import os
import requests
from dotenv import load_dotenv

# Pastikan load_dotenv() dan API Key sudah benar
load_dotenv()
API_KEY = os.getenv("API_KEY")

cities = ["Jakarta", "Bandung", "Surabaya"]
BASE_URL = "http://api.weatherapi.com/v1/current.json"

def get_weather(city):
    params = {
        "key": API_KEY,
        "q": city,
        "aqi": "yes"
    }
    response = requests.get(BASE_URL, params=params)
    return response.json()

for city in cities:
    print(f"\n===== {city.upper()} =====")

    try:
        data = get_weather(city)
        current = data["current"]
        air = current["air_quality"]
        
        # --- BAGIAN PENTING ---
        # Ini akan menunjukkan waktu asli data tersebut diambil
        print(f"Waktu Observasi: {current['last_updated']}") 
        # ----------------------

        print(f"Temperature: {current['temp_c']}°C")
        print(f"Humidity: {current['humidity']}%")
        print(f"PM2.5: {air['pm2_5']}")
        print(f"US-EPA Index: {air['us-epa-index']}")

    except Exception as e:
        print("Error:", e)