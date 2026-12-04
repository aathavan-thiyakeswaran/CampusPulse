
import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "cleaned" / "electricity_usage.csv"

OUTPUT_DIR = BASE_DIR / "analytics"
OUTPUT_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "electricity_anomalies.csv"

# Read cleaned electricity data
df = pd.read_csv(DATA_FILE)

# Convert date column
df["date"] = pd.to_datetime(df["date"])

# Create anomaly status column
df["anomaly_status"] = "Normal"

# Process each campus location separately
for location_id, group in df.groupby("location_id"):

    # Prepare electricity values
    values = group[["electricity_kwh"]]

    # Create ML model
    model = IsolationForest(
        contamination=0.08,
        random_state=42
    )

    # Train and predict
    predictions = model.fit_predict(values)

    # -1 means unusual, 1 means normal
    df.loc[group.index, "anomaly_status"] = [
        "Anomaly" if prediction == -1 else "Normal"
        for prediction in predictions
    ]

# Save results
df.to_csv(OUTPUT_FILE, index=False)

# Display results
anomalies = df[df["anomaly_status"] == "Anomaly"]

print("=" * 55)
print("CAMPUSPULSE - ELECTRICITY ANOMALY DETECTION")
print("=" * 55)

print("\nTotal records:", len(df))
print("Normal records:", len(df) - len(anomalies))
print("Anomalies detected:", len(anomalies))

print("\nDetected unusual electricity readings:")

print(
    anomalies[
        ["location_name", "date", "electricity_kwh"]
    ].to_string(index=False)
)

print("\nAnomaly report saved successfully!")
print("File location:", OUTPUT_FILE)
