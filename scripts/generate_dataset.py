
import pandas as pd
import numpy as np
from pathlib import Path

# Make results reproducible
np.random.seed(42)

# Project data folder
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# Campus locations
locations = [
    ("C101", "Classroom 1", "Classroom"),
    ("C102", "Classroom 2", "Classroom"),
    ("C103", "Classroom 3", "Classroom"),
    ("C104", "Classroom 4", "Classroom"),
    ("C105", "Classroom 5", "Classroom"),
    ("C106", "Classroom 6", "Classroom"),
    ("C107", "Classroom 7", "Classroom"),
    ("C108", "Classroom 8", "Classroom"),
    ("C109", "Classroom 9", "Classroom"),
    ("C110", "Classroom 10", "Classroom"),
    ("L101", "Computer Lab 1", "Laboratory"),
    ("L102", "Computer Lab 2", "Laboratory"),
    ("B101", "Library", "Library"),
    ("F101", "Canteen", "Canteen"),
    ("A101", "Admin Block", "Administration")
]

# Generate 30 days of dates
dates = pd.date_range(
    end=pd.Timestamp.today().normalize(),
    periods=30
)

electricity_data = []
water_data = []

# Generate electricity and water records
for location_id, name, category in locations:

    for date in dates:

        weekend = date.weekday() >= 5

        # Electricity consumption in kWh
        electricity_base = {
            "Classroom": 25,
            "Laboratory": 65,
            "Library": 40,
            "Canteen": 35,
            "Administration": 30
        }

        electricity = np.random.normal(
            electricity_base[category],
            electricity_base[category] * 0.12
        )

        if weekend:
            electricity *= 0.35

        electricity_data.append({
            "location_id": location_id,
            "location_name": name,
            "category": category,
            "date": date,
            "electricity_kwh": round(max(electricity, 0), 2)
        })

        # Water consumption in litres
        water_base = {
            "Classroom": 180,
            "Laboratory": 250,
            "Library": 200,
            "Canteen": 900,
            "Administration": 300
        }

        water = np.random.normal(
            water_base[category],
            water_base[category] * 0.15
        )

        if weekend:
            water *= 0.4

        water_data.append({
            "location_id": location_id,
            "location_name": name,
            "category": category,
            "date": date,
            "water_litres": round(max(water, 0), 2)
        })

# Generate canteen food waste records
food_waste_data = []

for date in dates:

    prepared = np.random.normal(120, 12)
    served = prepared * np.random.uniform(0.75, 0.95)
    waste = prepared - served

    food_waste_data.append({
        "date": date,
        "food_prepared_kg": round(prepared, 2),
        "food_served_kg": round(served, 2),
        "food_waste_kg": round(waste, 2)
    })

# Convert data into DataFrames
electricity_df = pd.DataFrame(electricity_data)
water_df = pd.DataFrame(water_data)
food_df = pd.DataFrame(food_waste_data)

# Save datasets as CSV files
electricity_df.to_csv(
    DATA_DIR / "electricity_usage.csv",
    index=False
)

water_df.to_csv(
    DATA_DIR / "water_usage.csv",
    index=False
)

food_df.to_csv(
    DATA_DIR / "food_waste.csv",
    index=False
)

print("CampusPulse datasets generated successfully!")

print("\nElectricity records:", len(electricity_df))
print("Water records:", len(water_df))
print("Food waste records:", len(food_df))

print("\nElectricity Dataset Preview:")
print(electricity_df.head())

print("\nWater Dataset Preview:")
print(water_df.head())

print("\nFood Waste Dataset Preview:")
print(food_df.head())

print("\nFiles saved in:", DATA_DIR)
