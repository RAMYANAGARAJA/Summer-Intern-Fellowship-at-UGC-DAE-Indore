# Polynomial Regression Model with Time as X and Distance as Y

# Importing libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression

file_path = input("Enter the file path (e.g., C:/.../distancedata.csv): ")

try:
    dataset = pd.read_csv(file_path, header=None)
    dataset = dataset.dropna()
except Exception as e:
    print(f"Error reading the file: {e}")
    exit()

# Input min and max limits for the distance
try:
    min_limit = float(input("Enter the minimum distance limit: "))
    max_limit = float(input("Enter the maximum distance limit: "))
except ValueError:
    print("Invalid input. Please enter numeric values for limits.")
    exit()

# X as time
X = np.array(range(len(dataset))).reshape(-1, 1)
y = dataset.iloc[:, 0].values

# Clip y values to stay within [min_limit, max_limit]
y = np.clip(y, min_limit, max_limit)

# Split dataset into training and test sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Choosing polynomial degree
degree = 3

# Transform features into polynomial features
poly = PolynomialFeatures(degree=degree)
X_poly_train = poly.fit_transform(X_train)
X_poly_test = poly.transform(X_test)

# Train the model
regressor = LinearRegression()
regressor.fit(X_poly_train, y_train)

# Predict on test set
y_pred = regressor.predict(X_poly_test)

# Visualize training set
plt.scatter(X_train, y_train, color='red', label='Actual')
plt.plot(sorted(X_train[:, 0]), 
         regressor.predict(poly.transform(np.array(sorted(X_train[:, 0])).reshape(-1, 1))), 
         color='blue', label=f'Polynomial (degree {degree})')
plt.title('Distance vs Time (TRAINING SET)')
plt.xlabel('Time (seconds from start)')
plt.ylabel('Distance')
plt.legend()
plt.show()

# Visualize test set
plt.scatter(X_test, y_test, color='red', label='Actual')
plt.plot(sorted(X_train[:, 0]), 
         regressor.predict(poly.transform(np.array(sorted(X_train[:, 0])).reshape(-1, 1))), 
         color='blue', label='Regression Curve')
plt.title('Distance vs Time (TEST SET)')
plt.xlabel('Time (seconds from start)')
plt.ylabel('Distance')
plt.legend()
plt.show()

# Predicting distance
next_time_index = len(X)
next_X_poly = poly.transform([[next_time_index]])
predicted_distance = regressor.predict(next_X_poly)[0]
print(f"\nPredicted distance at time index {next_time_index} (next second): {predicted_distance:.2f}")

# Compare to actual input
try:
    actual_distance = float(input("Enter the actual distance reading: "))
    difference = abs(actual_distance - predicted_distance)
    tolerance = 0.10  # 10% tolerance

    if difference <= tolerance * predicted_distance:
        print("The input is SUITABLE to the regression curve.")
    else:
        print("The input is NOT suitable to the regression curve.")
except ValueError:
    print("Invalid input. Please enter a numeric distance value.")
