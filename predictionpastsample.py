import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from streamlit_autorefresh import st_autorefresh

# Configure Streamlit
st.set_page_config(page_title="Time-Series Regression & Analysis", layout="wide")
st.title("Time-Series Regression & Slope Analysis Tool")

# File upload
uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

# Initialize session states
if "start_analysis" not in st.session_state:
    st.session_state.start_analysis = False

# Autorefresh every 5 seconds when analysis is active
if st.session_state.start_analysis:
    st_autorefresh(interval=5000, key="datarefresh")

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    # ✅ Strip whitespaces from all cell values
    df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)

    # Convert columns to appropriate types
    df.columns = ["time", "distance", "pressure"]
    df["time"] = pd.to_datetime(df["time"], errors="coerce")
    df["distance"] = pd.to_numeric(df["distance"], errors="coerce")
    df["pressure"] = pd.to_numeric(df["pressure"], errors="coerce")

    df.dropna(subset=["time"], inplace=True)
    df.sort_values("time", inplace=True)

    # Sidebar controls
    with st.sidebar:
        st.write("### Controls")
        if st.button("Start"):
            st.session_state.start_analysis = True
        if st.button("Stop"):
            st.session_state.start_analysis = False

    if st.session_state.start_analysis:
        # Plot 1: Time vs Distance with Slope Analysis
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(x=df["time"], y=df["distance"], mode="lines+markers", name="Distance"))

        slopes = []
        for i in range(1, len(df)):
            x1, y1 = df["time"].iloc[i - 1], df["distance"].iloc[i - 1]
            x2, y2 = df["time"].iloc[i], df["distance"].iloc[i]
            delta_t = (x2 - x1).total_seconds()
            if delta_t != 0:
                slope = (y2 - y1) / delta_t
                slopes.append(slope)
            else:
                slopes.append(0)

        if slopes:
            latest_slope = slopes[-1]
            if latest_slope > 0:
                st.success(f"Distance increasing: Slope = {latest_slope:.2f}")
            elif latest_slope < 0:
                st.error(f"Distance decreasing: Slope = {latest_slope:.2f}")
            else:
                st.info("Distance constant")

        fig1.update_layout(title="Time vs Distance", xaxis_title="Time", yaxis_title="Distance")
        st.plotly_chart(fig1, use_container_width=True)

        # Plot 2: Time vs Pressure with Slope Analysis
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=df["time"], y=df["pressure"], mode="lines+markers", name="Pressure"))

        slopes_p = []
        for i in range(1, len(df)):
            x1, y1 = df["time"].iloc[i - 1], df["pressure"].iloc[i - 1]
            x2, y2 = df["time"].iloc[i], df["pressure"].iloc[i]
            delta_t = (x2 - x1).total_seconds()
            if delta_t != 0:
                slope = (y2 - y1) / delta_t
                slopes_p.append(slope)
            else:
                slopes_p.append(0)

        if slopes_p:
            latest_slope_p = slopes_p[-1]
            if latest_slope_p > 0:
                st.success(f"Pressure increasing: Slope = {latest_slope_p:.2f}")
            elif latest_slope_p < 0:
                st.error(f"Pressure decreasing: Slope = {latest_slope_p:.2f}")
            else:
                st.info("Pressure constant")

        fig2.update_layout(title="Time vs Pressure", xaxis_title="Time", yaxis_title="Pressure")
        st.plotly_chart(fig2, use_container_width=True)

        # Regression Model for Pressure (Linear)
        st.subheader("Regression Analysis: Pressure")
        df["timestamp"] = df["time"].astype(np.int64) // 10**9
        X_pressure = df["timestamp"].values.reshape(-1, 1)
        y_pressure = df["pressure"].values

        model_pressure = LinearRegression()
        model_pressure.fit(X_pressure, y_pressure)

        y_pred_pressure = model_pressure.predict(X_pressure)
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(x=df["time"], y=y_pressure, mode="markers", name="Actual Pressure"))
        fig3.add_trace(go.Scatter(x=df["time"], y=y_pred_pressure, mode="lines", name="Predicted Pressure"))

        tolerance = 10
        upper_band = y_pred_pressure + tolerance
        lower_band = y_pred_pressure - tolerance

        fig3.add_trace(go.Scatter(x=df["time"], y=upper_band, mode="lines", name="Upper Tolerance Band",
                                  line=dict(dash="dash", color="green")))
        fig3.add_trace(go.Scatter(x=df["time"], y=lower_band, mode="lines", name="Lower Tolerance Band",
                                  line=dict(dash="dash", color="red")))

        fig3.update_layout(title="Linear Regression for Pressure", xaxis_title="Time", yaxis_title="Pressure")
        st.plotly_chart(fig3, use_container_width=True)

        # Polynomial Regression for Distance
        st.subheader("Regression Analysis: Distance")
        X_distance = df["timestamp"].values.reshape(-1, 1)
        y_distance = df["distance"].values

        poly = PolynomialFeatures(degree=3)
        X_poly = poly.fit_transform(X_distance)

        model_distance = LinearRegression()
        model_distance.fit(X_poly, y_distance)

        y_pred_distance = model_distance.predict(X_poly)

        fig4 = go.Figure()
        fig4.add_trace(go.Scatter(x=df["time"], y=y_distance, mode="markers", name="Actual Distance"))
        fig4.add_trace(go.Scatter(x=df["time"], y=y_pred_distance, mode="lines", name="Predicted Distance"))

        tolerance_d = 10
        upper_band_d = y_pred_distance + tolerance_d
        lower_band_d = y_pred_distance - tolerance_d

        fig4.add_trace(go.Scatter(x=df["time"], y=upper_band_d, mode="lines", name="Upper Tolerance Band",
                                  line=dict(dash="dash", color="green")))
        fig4.add_trace(go.Scatter(x=df["time"], y=lower_band_d, mode="lines", name="Lower Tolerance Band",
                                  line=dict(dash="dash", color="red")))

        fig4.update_layout(title="Polynomial Regression for Distance", xaxis_title="Time", yaxis_title="Distance")
        st.plotly_chart(fig4, use_container_width=True)
