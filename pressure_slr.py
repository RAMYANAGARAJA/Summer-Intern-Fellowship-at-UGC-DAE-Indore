# Simple Linear Regression Model with Time as X and Pressure as Y

# Importing libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta

# Load dataset from user-provided file path
file_path = input("Enter the file path (e.g., C:/.../pressuredata.txt): ")

# Read the dataset
# Assuming the data file has one column of pressure values
try:
    dataset = pd.read_csv(file_path, header=None)  # No header in txt
    dataset = dataset.dropna()
except Exception as e:
    print(f"Error reading the file: {e}")
    exit()

# Generate X values as time (in seconds) from start
X = np.array([i for i in range(len(dataset))]).reshape(-1, 1)  # 0,1,2,...
y = dataset.iloc[:, 0].values  # First column as pressure

# Split into training and test sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train the Linear Regression model
regressor = LinearRegression()
regressor.fit(X_train, y_train)

# Predict on test set
y_pred = regressor.predict(X_test)

# Visualize training set
plt.scatter(X_train, y_train, color='red', label='Actual')
plt.plot(X_train, regressor.predict(X_train), color='blue', label='Predicted')
plt.title('Pressure vs Time (TRAINING SET)')
plt.xlabel('Time (seconds from start)')
plt.ylabel('Pressure')
plt.legend()
plt.show()

# Visualize test set
plt.scatter(X_test, y_test, color='red', label='Actual')
plt.plot(X_train, regressor.predict(X_train), color='blue', label='Regression Line')
plt.title('Pressure vs Time (TEST SET)')
plt.xlabel('Time (seconds from start)')
plt.ylabel('Pressure')
plt.legend()
plt.show()

# Predict the pressure for the next second (i.e., after all previous readings)
next_time_index = len(X)
predicted_pressure = regressor.predict([[next_time_index]])[0]
print(f"\nPredicted pressure at time index {next_time_index} (next second): {predicted_pressure:.2f}")

# Suitability check with actual pressure input
try:
    actual_pressure = float(input("Enter the actual pressure reading: "))
    difference = abs(actual_pressure - predicted_pressure)
    tolerance = 0.10  # 10%

    if difference <= tolerance * predicted_pressure:
        print("The input is SUITABLE to the regression line.")
    else:
        print(" The input is NOT suitable to the regression line.")
except ValueError:
    print("Invalid input. Please enter a numeric pressure value.")
