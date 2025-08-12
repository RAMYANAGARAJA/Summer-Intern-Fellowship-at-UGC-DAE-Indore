import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import serial
import time
import os

# Page setup
st.set_page_config(page_title="Helium Balloon Dashboard", layout="wide")
st.title("Helium Balloon Inflation Monitor")

# Serial communication setup
def open_serial(port='COM3', baudrate=9600, timeout=2):
    try:
        ser = serial.Serial(port, baudrate, timeout=timeout)
        time.sleep(2)
        return ser
    except Exception as e:
        st.error(f"Failed to open serial port {port}: {e}")
        return None

def close_serial():
    if st.session_state.get("ser"):
        try:
            st.session_state.ser.close()
        except:
            pass
        st.session_state.ser = None

def read_serial_data():
    ser = st.session_state.ser
    if not ser or not ser.is_open:
        return None
    try:
        line = ser.readline().decode('utf-8').strip()
        if ',' in line:
            parts = line.split(',')
            if len(parts) == 2:
                try:
                    analog_distance = int(parts[0].strip())
                    analog_pressure = int(parts[1].strip())
                    return analog_distance, analog_pressure
                except ValueError:
                    return None
    except Exception as e:
        st.warning(f"Error reading serial data: {e}")
    return None

# Initialize session state
st.session_state.setdefault("arduino_data", [])
st.session_state.setdefault("ser", None)
st.session_state.setdefault("model_ready", False)

# === Hardcoded CSV Path (raw string to prevent unicode errors) ===
file_path = r"C:\Users\Admin\Desktop\code\Data2.csv"  

# Load and process CSV file
if not os.path.exists(file_path):
    st.error(f"Calibration file does not exist: {file_path}")
    st.stop()

try:
    df = pd.read_csv(file_path)
except Exception as e:
    st.error(f"Failed to read file: {e}")
    st.stop()

df.columns = df.columns.str.strip().str.capitalize()
df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)

if 'Status' in df.columns:
    df = df.drop(columns=['Status'])

if not {"Time", "Distance", "Pressure"}.issubset(df.columns):
    st.error("CSV must contain 'Time', 'Distance', and 'Pressure'.")
    st.stop()

df["Distance"] = pd.to_numeric(df["Distance"], errors="coerce")
df["Pressure"] = pd.to_numeric(df["Pressure"], errors="coerce")
df = df[df["Distance"] <= 300].reset_index(drop=True)
time_index = np.arange(len(df)).reshape(-1, 1)
poly = PolynomialFeatures(degree=2)
time_poly = poly.fit_transform(time_index)

dist_model = LinearRegression().fit(time_poly, df["Distance"])
pres_model = LinearRegression().fit(time_index, df["Pressure"])

pred_dist = dist_model.predict(time_poly)
pred_pres = pres_model.predict(time_index)

st.session_state.model_ready = True
st.session_state.df = df
st.session_state.poly = poly
st.session_state.dist_model = dist_model
st.session_state.pres_model = pres_model
st.session_state.pmin = df["Pressure"].min()
st.session_state.pmax = df["Pressure"].max()

st.success(f"Calibration file loaded successfully from: {file_path}")

# Live Monitoring
if st.session_state.model_ready:
    st.subheader("Start Live Monitoring")

    if st.button("Run"):
        st.session_state.ser = open_serial()
        if st.session_state.ser is None:
            st.stop()

        placeholder = st.empty()
        while True:
            reading = read_serial_data()
            if reading:
                analog_distance, analog_pressure = reading
                timestamp = len(st.session_state.arduino_data)
                st.session_state.arduino_data.append((timestamp, analog_distance, analog_pressure))

                df_live = pd.DataFrame(
                    st.session_state.arduino_data,
                    columns=["Time", "Distance", "Pressure"]
                )
                df_live["Pressure_actual"] = st.session_state.pmin + (
                    df_live["Pressure"] / 1023.0) * (st.session_state.pmax - st.session_state.pmin)

                time_idx = np.arange(len(df_live)).reshape(-1, 1)
                time_poly_live = st.session_state.poly.transform(time_idx)
                pred_dist = st.session_state.dist_model.predict(time_poly_live)
                pred_pres = st.session_state.pres_model.predict(time_idx)

                current_d = df_live["Distance"].iloc[-1]
                current_p = df_live["Pressure_actual"].iloc[-1]
                exp_d = pred_dist[-1]
                exp_p = pred_pres[-1]
                d_ok = exp_d * 0.80 <= current_d <= exp_d * 1.20
                p_ok = exp_p * 0.80 <= current_p <= exp_p * 1.20

                with placeholder.container():
                    st.markdown("### Real-time Monitoring Status")

                    col_stat1, col_stat2 = st.columns(2)
                    col_stat1.metric("Distance", f"{current_d:.2f}", f"Expected: {exp_d:.2f}")
                    col_stat2.metric("Pressure", f"{current_p:.2f}", f"Expected: {exp_p:.2f}")

                    col_val1, col_val2 = st.columns(2)
                    col_val1.success("Distance OK " if d_ok else "Distance Out")
                    col_val2.success("Pressure OK " if p_ok else "Pressure Out")

                    fig_dist = go.Figure()
                    fig_dist.add_trace(go.Scatter(x=df_live["Time"], y=pred_dist, name="Expected Distance", line=dict(color='lightblue')))
                    fig_dist.add_trace(go.Scatter(x=df_live["Time"], y=df_live["Distance"], name="Actual Distance", mode="markers", marker=dict(color="blue")))
                    fig_dist.update_layout(title="Live Distance Tracking", template="plotly_white")

                    fig_pres = go.Figure()
                    fig_pres.add_trace(go.Scatter(x=df_live["Time"], y=pred_pres, name="Expected Pressure", line=dict(color='orange')))
                    fig_pres.add_trace(go.Scatter(x=df_live["Time"], y=df_live["Pressure_actual"], name="Actual Pressure", mode="markers", marker=dict(color="red")))
                    fig_pres.update_layout(title="Live Pressure Tracking", template="plotly_white")

                    col_plot1, col_plot2 = st.columns(2)
                    col_plot1.plotly_chart(fig_dist, use_container_width=True)
                    col_plot2.plotly_chart(fig_pres, use_container_width=True)

            time.sleep(1)

# Cleanup on exit
def on_shutdown():
    close_serial()