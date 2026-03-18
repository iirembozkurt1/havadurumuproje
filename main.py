import streamlit as st

import requests

import sqlite3

st.set_page_config(page_title="Hava Durumu", page_icon="⛅️")

st.markdown("<h1 style='text-align: center; color:#4A90E2;'>⛅️Hava Durumu Uygulaması<h1>",unsafe_allow_html=True)
st.caption("Gerçek Zamanlı Hava Durumu Verisi Open-Meteo API")

conn=sqlite3.connect("weather.db")
cursor=conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT,
    temperature REAL,
    wind REAL
)
""")
conn.commit()
city=st.text_input("📍Şehir adı gir:", placeholder="Örn:İstanbul")

def get_coordinates(city):
    url=("https://geocoding-api.open-meteo.com/v1/search")
    params={
        "name":city,
        "count":1,
        "language":"tr",
        "format":"json"
    }

    response=requests.get(url, params=params)
    data=response.json()

    if "results" in data:
        return data["results"][0]
    return None

def get_weather(lat,lon):
    url="https://api.open-meteo.com/v1/forecast"
    params={
        "latitude":lat,
        "longitude":lon,
        "current_weather":True,
        "timezone": "auto"
    }
    response=requests.get(url,params=params)
    return response.json()

def get_song(temp):
    if temp>=25:
        return"🔥 Yaz Modu: Calvin Harris- Summer"
    elif temp>=15:
        return" ⛅️ Hafif Hava: Tame Impala - The Less I Know The Better"
    else:
        return "❄️ Soğuk vibe: Billie Eilish- Ocean Eyes"


if st.button("Getir"):
    if city=="":
        st.warning("Şehir Gir")
    else:
        location=get_coordinates(city)
        if location is None:
            st.error("Şehir Bulunamadı")
        else:
            lat=location["latitude"]
            lon=location["longitude"]
            name=location["name"]
            country=location.get("country","")

            weather=get_weather(lat,lon)

            temp=weather["current_weather"]["temperature"]
            wind=weather["current_weather"]["windspeed"]
            song=get_song(temp)

            cursor.execute("INSERT INTO history (city,temperature,wind) VALUES (?,?,?)",
                           (f"{name},{country}",temp,wind)
                           )
            conn.commit()

        st.markdown(f"""
        <div style=background-color:#f0f2f6;padding:20px;border-radius:10px;">
            <h3>{name}, {country}</h3>
            <p>🌡️ <b>Sıcaklık:</b>{temp} °C</p>
            <p>💨 <b>Rüzgar:</b>{wind} km/s</p>
            <p>🎧 <b>Önerilen Şarkı:</b>{song}</p>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")
st.subheader("Geçmiş Sorgular")

cursor.execute("SELECT city, temperature, wind FROM history ORDER BY id DESC")
rows=cursor.fetchall()

if len(rows)==0:
    st.write("Henüz veri yok")
else:
    for row in rows:
        st.markdown(f"""
-📍**{row[0]}** 🌡️{row[1]} ℃ 💨{row[2]} km/s
""")
st.markdown("---")