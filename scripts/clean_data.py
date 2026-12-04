
import pandas as pd
from pathlib import Path

# Define project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CLEAN_DIR = DATA_DIR / "cleaned"

CLEAN_DIR.mkdir(parents=True, exist_ok=True)


def clean_dataset(file_name, date_column, numeric_columns,
                  required_columns):

    print("\n" + "=" * 50)
    print("Processing:", file_name)
    print("=" * 50)

    file_path = DATA_DIR / file_name

    # Read original CSV file
    df = pd.read_csv(file_path)

    print("Original records:", len(df))

    # Remove duplicate records
    duplicates = df.duplicated().sum()
    df = df.drop_duplicates()

    print("Duplicate records removed:", duplicates)

    # Remove extra spaces from text columns
    for column in df.select_dtypes(include=["object", "str"]).columns:
        df[column] = df[column].str.strip()

    # Convert date column into proper date format
    df[date_column] = pd.to_datetime(
        df[date_column], errors="coerce"
    )

    # Convert numerical columns into numeric format
    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

        # Negative consumption is invalid
        df.loc[df[column] < 0, column] = float("nan")

    # Remove records missing important information
    before = len(df)
    df = df.dropna(subset=required_columns)

    print("Records removed due to missing required values:",
          before - len(df))

    # Fill missing numerical values with median
    for column in numeric_columns:
        if df[column].isna().any():
            median_value = df[column].median()
            df[column] = df[column].fillna(median_value)

    # Save cleaned dataset
    output_file = CLEAN_DIR / file_name
    df.to_csv(output_file, index=False)

    print("Final records:", len(df))
    print("Remaining missing values:", df.isna().sum().sum())
    print("Saved to:", output_file)

    return df


# Clean electricity data
electricity = clean_dataset(
    "electricity_usage.csv",
    "date",
    ["electricity_kwh"],
    ["location_id", "location_name", "category", "date"]
)

# Clean water data
water = clean_dataset(
    "water_usage.csv",
    "date",
    ["water_litres"],
    ["location_id", "location_name", "category", "date"]
)

# Clean food waste data
food = clean_dataset(
    "food_waste.csv",
    "date",
    ["food_prepared_kg", "food_served_kg", "food_waste_kg"],
    ["date"]
)

print("\n" + "=" * 50)
print("CAMPUSPULSE DATA CLEANING COMPLETED!")
print("=" * 50)

print("\nCleaned dataset summary:")
print("Electricity:", len(electricity))
print("Water:", len(water))
print("Food waste:", len(food))
