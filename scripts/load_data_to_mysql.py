
import pandas as pd
import mysql.connector
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Cleaned data folder
DATA_DIR = BASE_DIR / "data" / "cleaned"

# MySQL database connection
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Deepak1524",
    database="campuspulse",
    port=3306
)

cursor = connection.cursor()

print("Connected to CampusPulse database!")


def load_csv_to_mysql(file_name, table_name):

    file_path = DATA_DIR / file_name

    # Read CSV file
    df = pd.read_csv(file_path)

    # Convert date into MySQL date format
    df["date"] = pd.to_datetime(
        df["date"]
    ).dt.strftime("%Y-%m-%d")

    # Remove existing records before reloading
    cursor.execute(f"DELETE FROM {table_name}")

    # Prepare SQL placeholders
    columns = list(df.columns)
    placeholders = ", ".join(["%s"] * len(columns))
    column_names = ", ".join(columns)

    query = f"""
        INSERT INTO {table_name} ({column_names})
        VALUES ({placeholders})
    """

    # Convert DataFrame rows into tuples
    records = [
        tuple(None if pd.isna(value) else value for value in row)
        for row in df.itertuples(index=False, name=None)
    ]

    # Insert records
    cursor.executemany(query, records)

    connection.commit()

    print(
        f"{len(records)} records inserted into {table_name}"
    )


try:

    load_csv_to_mysql(
        "electricity_usage.csv",
        "electricity_usage"
    )

    load_csv_to_mysql(
        "water_usage.csv",
        "water_usage"
    )

    load_csv_to_mysql(
        "food_waste.csv",
        "food_waste"
    )

    print("\nAll datasets loaded successfully!")

except Exception as error:

    connection.rollback()
    print("Error:", error)

finally:

    cursor.close()
    connection.close()
    print("Database connection closed.")
