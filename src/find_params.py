import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# Load the dataset
try:
    df = pd.read_csv('../sales_data.csv')
    X = df['price'].values.reshape(-1, 1)
    y = df['demand'].values

    # Fit a linear regression model (Demand = Alpha - Beta * Price)
    model = LinearRegression()
    model.fit(X, y)

    alpha = model.intercept_
    beta = -model.coef_[0]

    print("-" * 30)
    print("SUGGESTED CONFIG PARAMETERS")
    print("-" * 30)
    print(f"ALPHA: int = {int(alpha)}")
    print(f"BETA: int = {int(beta)}")
    print(f"MAX_CAPACITY: int = {int(y.max() * 1.1)}") # Set capacity slightly above max demand
    print("-" * 30)

except FileNotFoundError:
    print("Error: 'sales_data.csv' not found. Please make sure the file is in the folder.")