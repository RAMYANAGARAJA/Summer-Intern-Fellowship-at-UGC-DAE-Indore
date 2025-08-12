# Importing libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

# Load voltage data from CSV
file_path = input("Enter CSV file path: ")
try:
    data = pd.read_csv(file_path, header=None)
    data = data.dropna()
except Exception as e:
    print(f"Error reading file: {e}")
    exit()

voltages = data.iloc[:, 0].values

# Check if voltages are within 0–5V
if np.any((voltages < 0) | (voltages > 5)):
    print("Error: Voltage values must be in the 0–5V range.")
    exit()

# Map voltages to temperature in range 30°C to 90°C
temperatures = 30 + (voltages / 5.0) * 60  # linear mapping to 30–90°C

# Create time values
times = np.arange(len(temperatures)).reshape(-1, 1)

# Manually setting threshold index where temperature becomes constant
threshold_index = 10  

# Splitting dataset into two parts
X_linear = times[:threshold_index]
y_linear = temperatures[:threshold_index]

X_flat = times[threshold_index:]
y_flat = temperatures[threshold_index:]

# Linear regression on rising part
lin_reg = LinearRegression()
lin_reg.fit(X_linear, y_linear)
y_pred_linear = lin_reg.predict(X_linear)

# Flat segment: constant temperature (average of flat part)
flat_value = np.mean(y_flat)
y_pred_flat = np.full_like(X_flat, flat_value)

# Plotting
plt.scatter(times, temperatures, color='gray', label='Actual Data')
plt.plot(X_linear, y_pred_linear, color='blue', label='Linear Fit')
plt.plot(X_flat, y_pred_flat, color='green', label='Flat Line')
plt.xlabel("Time (seconds)")
plt.ylabel("Temperature (°C)")
plt.title("Temperature vs Time (Piecewise Regression)")
plt.legend()
plt.show()

# Predict temperature at the next time index (like future reading)
next_time_index = len(times)
if next_time_index < threshold_index:
    predicted_temperature = lin_reg.predict([[next_time_index]])[0]
else:
    predicted_temperature = flat_value

print(f"\nPredicted temperature at time index {next_time_index}: {predicted_temperature:.2f} °C")

# Suitability check for the actual temperature
try:
    actual_temperature = float(input("Enter the actual temperature reading: "))
    difference = abs(actual_temperature - predicted_temperature)
    tolerance = 0.10  # 10% tolerance

    if difference <= tolerance * predicted_temperature:
        print("The input is SUITABLE to the regression curve.")
    else:
        print("The input is NOT suitable to the regression curve.")
except ValueError:
    print("Invalid input. Please enter a numeric temperature value.")
