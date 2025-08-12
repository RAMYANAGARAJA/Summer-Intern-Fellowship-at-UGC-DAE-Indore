import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time

# --- Page Setup ---
st.set_page_config(layout="wide")
st.title(" Real-Time Sensor Dashboard (Using Dataset)")

# --- Load Dataset ---
df_data = pd.read_csv("distancereport.csv", header=None, names=["Distance", "Pressure", "Temperature"])

# --- Plot Containers ---
col1, col2, col3 = st.columns(3)
status_box = st.container()

# --- Data Lists for Plotting ---
timestamps = []
distance_vals = []
pressure_vals = []
temperature_vals = []

# --- Sliders/Controls ---
st.sidebar.title("Controls")
refresh_rate = st.sidebar.slider("Refresh Interval (seconds)", 0.5, 5.0, 1.0)

# --- Streamlit placeholders ---
placeholder1 = col1.empty()
placeholder2 = col2.empty()
placeholder3 = col3.empty()
status_placeholder = status_box.empty()

# --- Simulate Real-Time Loop ---
for index, row in df_data.iterrows():
    dist = row['Distance']
    press = row['Pressure']
    temp = row['Temperature']

    current_time = time.strftime("%H:%M:%S")
    timestamps.append(current_time)
    distance_vals.append(dist)
    pressure_vals.append(press)
    temperature_vals.append(temp)

    # Keep last 20 values
    if len(timestamps) > 20:
        timestamps = timestamps[-20:]
        distance_vals = distance_vals[-20:]
        pressure_vals = pressure_vals[-20:]
        temperature_vals = temperature_vals[-20:]

    # Distance Plot
    fig1, ax1 = plt.subplots()
    ax1.plot(timestamps, distance_vals, color='blue', marker='o')
    ax1.set_title("Distance Over Time")
    ax1.set_ylabel("Distance (cm)")
    ax1.set_xticks([])
    placeholder1.pyplot(fig1)

    # Pressure Plot
    fig2, ax2 = plt.subplots()
    ax2.plot(timestamps, pressure_vals, color='green', marker='o')
    ax2.set_title("Pressure Over Time")
    ax2.set_ylabel("Pressure (kPa)")
    ax2.set_xticks([])
    placeholder2.pyplot(fig2)

    # Temperature Plot
    fig3, ax3 = plt.subplots()
    ax3.plot(timestamps, temperature_vals, color='red', marker='o')
    ax3.set_title("Temperature Over Time")
    ax3.set_ylabel("Temperature (°C)")
    ax3.set_xticks([])
    placeholder3.pyplot(fig3)

    # Status
    if temp > 25.2 or press > 101.8:
        status = "High Reading Detected!"
    else:
        status = "All Systems Normal"
    status_placeholder.info(f"**System Status:** {status}")

    time.sleep(refresh_rate)
