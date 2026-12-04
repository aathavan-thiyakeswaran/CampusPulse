
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "cleaned"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

recommendations = []


# ======================================
# 1. ELECTRICITY ANALYSIS
# ======================================

electricity = pd.read_csv(
    DATA_DIR / "electricity_usage.csv"
)

location_electricity = electricity.groupby(
    "location_name"
)["electricity_kwh"].mean()

average_electricity = location_electricity.mean()

for location, usage in location_electricity.items():

    if usage > average_electricity * 1.15:

        recommendations.append({
            "resource": "Electricity",
            "location": location,
            "observed_value": round(usage, 2),
            "recommendation":
                "Review AC usage, switch off unused lights "
                "and inspect electrical equipment.",
            "priority": "High"
        })


# ======================================
# 2. WATER ANALYSIS
# ======================================

water = pd.read_csv(
    DATA_DIR / "water_usage.csv"
)

location_water = water.groupby(
    "location_name"
)["water_litres"].mean()

average_water = location_water.mean()

for location, usage in location_water.items():

    if usage > average_water * 1.15:

        recommendations.append({
            "resource": "Water",
            "location": location,
            "observed_value": round(usage, 2),
            "recommendation":
                "Inspect taps and pipelines for leakage "
                "and monitor daily water usage.",
            "priority": "High"
        })


# ======================================
# 3. FOOD WASTE ANALYSIS
# ======================================

food = pd.read_csv(
    DATA_DIR / "food_waste.csv"
)

total_prepared = food["food_prepared_kg"].sum()

total_waste = food["food_waste_kg"].sum()

waste_percentage = (
    total_waste / total_prepared * 100
    if total_prepared > 0 else 0
)

if waste_percentage > 10:

    recommendations.append({
        "resource": "Food Waste",
        "location": "Canteen",
        "observed_value": round(waste_percentage, 2),
        "recommendation":
            "Improve meal demand forecasting, adjust food "
            "preparation quantities and monitor leftover food.",
        "priority": "High"
    })

else:

    recommendations.append({
        "resource": "Food Waste",
        "location": "Canteen",
        "observed_value": round(waste_percentage, 2),
        "recommendation":
            "Continue monitoring food preparation and leftovers.",
        "priority": "Normal"
    })


# ======================================
# 4. GENERATE RECOMMENDATION REPORT
# ======================================

report_df = pd.DataFrame(recommendations)

output_file = REPORT_DIR / "recommendations.csv"

report_df.to_csv(output_file, index=False)


# ======================================
# 5. DISPLAY RESULTS
# ======================================

print("=" * 60)

print("CAMPUSPULSE SMART RECOMMENDATION ENGINE")

print("=" * 60)

print("\nTotal recommendations:", len(report_df))

print("\nGenerated Recommendations:\n")

print(report_df.to_string(index=False))

print("\nRecommendation report saved successfully!")

print("Location:", output_file)
