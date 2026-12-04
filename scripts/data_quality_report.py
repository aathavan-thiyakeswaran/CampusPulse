
import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "cleaned"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

# Store report results
report = []


def check_dataset(file_name, dataset_name):

    file_path = DATA_DIR / file_name

    # Read cleaned dataset
    df = pd.read_csv(file_path)

    # Calculate data quality metrics
    total_records = len(df)
    missing_values = df.isna().sum().sum()
    duplicate_records = df.duplicated().sum()

    # Store common information
    result = {
        "dataset": dataset_name,
        "total_records": total_records,
        "missing_values": missing_values,
        "duplicate_records": duplicate_records,
        "quality_status": "Passed"
    }

    if missing_values > 0 or duplicate_records > 0:
        result["quality_status"] = "Needs Review"

    # Dataset-specific analysis
    if dataset_name == "Electricity":

        result["total_consumption"] = round(
            df["electricity_kwh"].sum(), 2
        )

        result["average_consumption"] = round(
            df["electricity_kwh"].mean(), 2
        )

        result["minimum_consumption"] = round(
            df["electricity_kwh"].min(), 2
        )

        result["maximum_consumption"] = round(
            df["electricity_kwh"].max(), 2
        )

    elif dataset_name == "Water":

        result["total_consumption"] = round(
            df["water_litres"].sum(), 2
        )

        result["average_consumption"] = round(
            df["water_litres"].mean(), 2
        )

        result["minimum_consumption"] = round(
            df["water_litres"].min(), 2
        )

        result["maximum_consumption"] = round(
            df["water_litres"].max(), 2
        )

    elif dataset_name == "Food Waste":

        total_prepared = df["food_prepared_kg"].sum()
        total_served = df["food_served_kg"].sum()
        total_waste = df["food_waste_kg"].sum()

        result["total_prepared_kg"] = round(
            total_prepared, 2
        )

        result["total_served_kg"] = round(
            total_served, 2
        )

        result["total_waste_kg"] = round(
            total_waste, 2
        )

        result["average_waste_kg"] = round(
            df["food_waste_kg"].mean(), 2
        )

        result["waste_percentage"] = round(
            (total_waste / total_prepared) * 100, 2
        )

    report.append(result)

    print("\nDataset:", dataset_name)
    print("Total records:", total_records)
    print("Missing values:", missing_values)
    print("Duplicate records:", duplicate_records)
    print("Quality status:", result["quality_status"])


# Check all three datasets
print("=" * 55)
print("CAMPUSPULSE DATA QUALITY REPORT")
print("=" * 55)

check_dataset(
    "electricity_usage.csv",
    "Electricity"
)

check_dataset(
    "water_usage.csv",
    "Water"
)

check_dataset(
    "food_waste.csv",
    "Food Waste"
)

# Convert report into a DataFrame
report_df = pd.DataFrame(report)

# Save report as CSV
output_file = REPORT_DIR / "data_quality_report.csv"

report_df.to_csv(output_file, index=False)

print("\n" + "=" * 55)
print("FINAL REPORT")
print("=" * 55)

print(report_df.to_string(index=False))

print("\nData Quality Report saved successfully!")
print("Location:", output_file)
