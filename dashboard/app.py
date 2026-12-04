
import os
from pathlib import Path

import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CampusPulse",
    page_icon="🏫",
    layout="wide"
)


# ==========================================
# 2. PROFESSIONAL DASHBOARD DESIGN
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F5F7FB;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Dashboard headings */
h1 {
    color: #14213D;
    font-weight: 800;
}

h2, h3 {
    color: #203354;
    font-weight: 700;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #14213D;
}

section[data-testid="stSidebar"] * {
    color: white;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E5EAF2;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

/* Data tables */
div[data-testid="stDataFrame"] {
    border-radius: 10px;
}

/* Download buttons */
.stDownloadButton button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 18px;
    font-weight: 600;
}

.stDownloadButton button:hover {
    background-color: #1D4ED8;
    color: white;
}

/* Expanders */
.streamlit-expanderHeader {
    font-weight: 600;
}

/* Divider */
hr {
    border-color: #DCE3ED;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

ANALYTICS_DIR = BASE_DIR / "analytics"

REPORT_DIR = BASE_DIR / "reports"

ANOMALY_FILE = ANALYTICS_DIR / "electricity_anomalies.csv"

RECOMMENDATION_FILE = REPORT_DIR / "recommendations.csv"


# ==========================================
# 4. DASHBOARD HEADER
# ==========================================

st.title("🏫 CampusPulse")

st.markdown(
    "**SMART CAMPUS INTELLIGENCE SYSTEM**"
)

st.caption(
    "Data-driven monitoring | Resource analytics | "
    "AI-powered insights"
)


# ==========================================
# 5. DATA SOURCE CONFIGURATION
# ==========================================

# Local development can use MySQL.
# Cloud deployment can use the CSV files committed to GitHub.
# Set CAMPUSPULSE_DATA_SOURCE=mysql or csv to override the automatic choice.

def get_setting(name, default=None):
    value = os.getenv(name)

    if value:
        return value

    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


DB_PASSWORD = get_setting("CAMPUSPULSE_DB_PASSWORD")
DATA_SOURCE = get_setting(
    "CAMPUSPULSE_DATA_SOURCE",
    "mysql" if DB_PASSWORD else "csv"
).lower()

CSV_DATA_DIR = BASE_DIR / "data" / "cleaned"

ELECTRICITY_CSV = CSV_DATA_DIR / "electricity_usage.csv"
WATER_CSV = CSV_DATA_DIR / "water_usage.csv"
FOOD_CSV = CSV_DATA_DIR / "food_waste.csv"


# ==========================================
# 6. LOAD DATA
# ==========================================

def get_connection():

    password = get_setting("CAMPUSPULSE_DB_PASSWORD")

    if not password:
        raise ValueError(
            "MySQL password is not configured. "
            "Set CAMPUSPULSE_DB_PASSWORD or use CSV data mode."
        )

    return mysql.connector.connect(
        host=get_setting("CAMPUSPULSE_DB_HOST", "localhost"),
        user=get_setting("CAMPUSPULSE_DB_USER", "root"),
        password=password,
        database=get_setting("CAMPUSPULSE_DB_NAME", "campuspulse"),
        port=int(get_setting("CAMPUSPULSE_DB_PORT", 3306))
    )


@st.cache_data(ttl=60)
def load_csv_data():

    required_files = [
        ELECTRICITY_CSV,
        WATER_CSV,
        FOOD_CSV
    ]

    missing_files = [
        str(file_path.relative_to(BASE_DIR))
        for file_path in required_files
        if not file_path.exists()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Required cleaned CSV files are missing: "
            + ", ".join(missing_files)
        )

    electricity = pd.read_csv(ELECTRICITY_CSV)
    water = pd.read_csv(WATER_CSV)
    food = pd.read_csv(FOOD_CSV)

    return electricity, water, food


@st.cache_data(ttl=60)
def load_mysql_data():

    connection = get_connection()

    try:
        electricity = pd.read_sql(
            "SELECT * FROM electricity_usage",
            connection
        )

        water = pd.read_sql(
            "SELECT * FROM water_usage",
            connection
        )

        food = pd.read_sql(
            "SELECT * FROM food_waste",
            connection
        )

    finally:
        connection.close()

    return electricity, water, food


@st.cache_data(ttl=60)
def load_data():

    if DATA_SOURCE == "mysql":
        return load_mysql_data()

    if DATA_SOURCE == "csv":
        return load_csv_data()

    raise ValueError(
        "Invalid CAMPUSPULSE_DATA_SOURCE. Choose 'mysql' or 'csv'."
    )


def prepare_dates(electricity, water, food):

    for dataframe in (electricity, water, food):
        if "date" not in dataframe.columns:
            raise ValueError(
                "A dataset is missing the required 'date' column."
            )

        dataframe["date"] = pd.to_datetime(
            dataframe["date"],
            errors="coerce"
        )

        dataframe.dropna(subset=["date"], inplace=True)

    return electricity, water, food


# ==========================================
# 7. MAIN DASHBOARD
# ==========================================

try:

    electricity, water, food = load_data()
    electricity, water, food = prepare_dates(
        electricity, water, food
    )

    if electricity.empty or water.empty or food.empty:
        st.warning(
            "One or more datasets contain no valid records. "
            "Check the selected data source and CSV/database contents."
        )
        st.stop()

    source_label = "MySQL database" if DATA_SOURCE == "mysql" else "CSV files"
    st.sidebar.success(f"Data source: {source_label}")


    # ======================================
    # 8. DATE FILTER
    # ======================================

    st.sidebar.header("📊 Dashboard Filters")

    st.sidebar.caption(
        "Select a date range to analyze campus resources."
    )

    min_date = min(
        electricity["date"].min(),
        water["date"].min(),
        food["date"].min()
    ).date()

    max_date = max(
        electricity["date"].max(),
        water["date"].max(),
        food["date"].max()
    ).date()

    selected_dates = st.sidebar.date_input(
        "Select date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

    else:

        start_date, end_date = min_date, max_date


    # Filter electricity
    electricity = electricity[
        electricity["date"].dt.date.between(
            start_date, end_date
        )
    ]

    # Filter water
    water = water[
        water["date"].dt.date.between(
            start_date, end_date
        )
    ]

    # Filter food
    food = food[
        food["date"].dt.date.between(
            start_date, end_date
        )
    ]

    if electricity.empty or water.empty or food.empty:
        st.warning(
            "No records were found for the selected date range. "
            "Choose a wider date range."
        )
        st.stop()


    # ======================================
    # 9. CAMPUS OVERVIEW
    # ======================================

    total_electricity = electricity[
        "electricity_kwh"
    ].sum()

    total_water = water[
        "water_litres"
    ].sum()

    total_food_waste = food[
        "food_waste_kg"
    ].sum()

    total_food_prepared = food[
        "food_prepared_kg"
    ].sum()

    waste_percentage = (
        total_food_waste / total_food_prepared * 100
        if total_food_prepared > 0 else 0
    )

    st.divider()

    st.header("📊 Campus Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "⚡ Electricity Usage",
        f"{total_electricity:,.2f} kWh"
    )

    col2.metric(
        "💧 Water Usage",
        f"{total_water:,.2f} L"
    )

    col3.metric(
        "🍱 Food Waste",
        f"{total_food_waste:,.2f} kg"
    )

    col4.metric(
        "📉 Food Waste Rate",
        f"{waste_percentage:.2f}%"
    )


    # ======================================
    # 10. ELECTRICITY ANALYTICS
    # ======================================

    st.divider()

    st.header("⚡ Electricity Analytics")

    electricity_daily = electricity.groupby(
        "date", as_index=False
    )["electricity_kwh"].sum()

    fig1 = px.line(
        electricity_daily,
        x="date",
        y="electricity_kwh",
        title="Daily Electricity Consumption",
        markers=True,
        template="plotly_white"
    )

    fig1.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#203354"
    )

    st.plotly_chart(
        fig1,
        width="stretch"
    )


    # ======================================
    # 11. WATER ANALYTICS
    # ======================================

    st.divider()

    st.header("💧 Water Analytics")

    water_daily = water.groupby(
        "date", as_index=False
    )["water_litres"].sum()

    fig2 = px.bar(
        water_daily,
        x="date",
        y="water_litres",
        title="Daily Water Consumption",
        template="plotly_white"
    )

    fig2.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#203354"
    )

    st.plotly_chart(
        fig2,
        width="stretch"
    )


    # ======================================
    # 12. FOOD WASTE ANALYTICS
    # ======================================

    st.divider()

    st.header("🍱 Food Waste Analytics")

    food_daily = food.groupby(
        "date", as_index=False
    )["food_waste_kg"].sum()

    fig3 = px.area(
        food_daily,
        x="date",
        y="food_waste_kg",
        title="Daily Food Waste",
        template="plotly_white"
    )

    fig3.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#203354"
    )

    st.plotly_chart(
        fig3,
        width="stretch"
    )


    # ======================================
    # 13. BUILDING-WISE COMPARISON
    # ======================================

    st.divider()

    st.header("🏢 Building-wise Electricity Usage")

    location_data = electricity.groupby(
        "location_name", as_index=False
    )["electricity_kwh"].sum()

    fig4 = px.bar(
        location_data,
        x="location_name",
        y="electricity_kwh",
        title="Electricity Consumption by Location",
        color="electricity_kwh",
        template="plotly_white"
    )

    fig4.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#203354"
    )

    st.plotly_chart(
        fig4,
        width="stretch"
    )


    # ======================================
    # 14. AI ANOMALY DETECTION
    # ======================================

    st.divider()

    st.header("🤖 AI Electricity Anomaly Detection")

    if ANOMALY_FILE.exists():

        anomaly_data = pd.read_csv(
            ANOMALY_FILE
        )

        anomaly_data["date"] = pd.to_datetime(
            anomaly_data["date"]
        )

        anomaly_data = anomaly_data[
            anomaly_data["date"].dt.date.between(
                start_date, end_date
            )
        ]

        unusual_data = anomaly_data[
            anomaly_data["anomaly_status"] == "Anomaly"
        ]

        normal_count = (
            len(anomaly_data) - len(unusual_data)
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Readings",
            len(anomaly_data)
        )

        col2.metric(
            "Normal Readings",
            normal_count
        )

        col3.metric(
            "Unusual Readings",
            len(unusual_data)
        )

        st.subheader(
            "Unusual Electricity Consumption"
        )

        if not unusual_data.empty:

            st.dataframe(
                unusual_data[
                    [
                        "location_name",
                        "date",
                        "electricity_kwh",
                        "anomaly_status"
                    ]
                ],
                width="stretch"
            )

            anomaly_chart = px.scatter(
                anomaly_data,
                x="date",
                y="electricity_kwh",
                color="anomaly_status",
                hover_data=["location_name"],
                title="Normal vs Unusual Electricity Readings",
                template="plotly_white"
            )

            anomaly_chart.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                font_color="#203354"
            )

            st.plotly_chart(
                anomaly_chart,
                width="stretch"
            )

            st.warning(
                "Unusual electricity readings detected. "
                "Please investigate these locations."
            )

        else:

            st.success(
                "No unusual readings found in this date range."
            )

        st.caption(
            "Anomaly detection identifies unusual readings, "
            "not confirmed electricity faults."
        )

    else:

        st.info(
            "AI report not found. Run "
            "python analytics/anomaly_detection.py"
        )


    # ======================================
    # 15. SMART RECOMMENDATIONS
    # ======================================

    st.divider()

    st.header("💡 Smart Campus Recommendations")

    if RECOMMENDATION_FILE.exists():

        recommendation_data = pd.read_csv(
            RECOMMENDATION_FILE
        )

        high_priority = recommendation_data[
            recommendation_data["priority"] == "High"
        ]

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Recommendations",
            len(recommendation_data)
        )

        col2.metric(
            "High Priority",
            len(high_priority)
        )

        st.subheader("Recommended Actions")

        for index, row in recommendation_data.iterrows():

            with st.expander(
                f"{row['resource']} - {row['location']} "
                f"({row['priority']} Priority)"
            ):

                st.write(
                    "**Observed Value:**",
                    row["observed_value"]
                )

                st.write(
                    "**Suggested Action:**",
                    row["recommendation"]
                )

        st.subheader("Complete Recommendation Report")

        st.dataframe(
            recommendation_data,
            width="stretch"
        )

    else:

        st.info(
            "Recommendation report not found. Run "
            "python analytics/recommendation_engine.py"
        )


    # ======================================
    # 16. REPORTS AND EXPORT CENTER
    # ======================================

    st.divider()

    st.header("📥 Reports and Export Center")

    st.write(
        "Download campus resource reports "
        "for the selected date range."
    )

    # Electricity report
    report_col1, report_col2 = st.columns(2)

    with report_col1:

        st.subheader("⚡ Electricity Report")

        electricity_csv = electricity.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Electricity CSV",
            data=electricity_csv,
            file_name="campus_electricity_report.csv",
            mime="text/csv",
            key="download_electricity"
        )

    # Water report
    with report_col2:

        st.subheader("💧 Water Report")

        water_csv = water.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Water CSV",
            data=water_csv,
            file_name="campus_water_report.csv",
            mime="text/csv",
            key="download_water"
        )

    # Food waste report
    report_col3, report_col4 = st.columns(2)

    with report_col3:

        st.subheader("🍱 Food Waste Report")

        food_csv = food.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Food Waste CSV",
            data=food_csv,
            file_name="campus_food_waste_report.csv",
            mime="text/csv",
            key="download_food"
        )

    # AI anomaly report
    with report_col4:

        st.subheader("🤖 AI Anomaly Report")

        if ANOMALY_FILE.exists():

            anomaly_report = pd.read_csv(
                ANOMALY_FILE
            )

            anomaly_report["date"] = pd.to_datetime(
                anomaly_report["date"]
            )

            anomaly_report = anomaly_report[
                anomaly_report["date"].dt.date.between(
                    start_date, end_date
                )
            ]

            anomaly_csv = anomaly_report.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download AI Anomaly CSV",
                data=anomaly_csv,
                file_name="campus_ai_anomaly_report.csv",
                mime="text/csv",
                key="download_anomaly"
            )

        else:

            st.info(
                "Generate the AI anomaly report first."
            )

    # Recommendation report
    st.subheader("💡 Recommendation Report")

    if RECOMMENDATION_FILE.exists():

        recommendation_report = pd.read_csv(
            RECOMMENDATION_FILE
        )

        recommendation_csv = recommendation_report.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Recommendations CSV",
            data=recommendation_csv,
            file_name="campus_recommendations.csv",
            mime="text/csv",
            key="download_recommendations"
        )

    else:

        st.info(
            "Generate the recommendation report first."
        )


    # ======================================
    # 17. SUCCESS MESSAGE
    # ======================================

    st.divider()

    st.success(
        "CampusPulse dashboard loaded successfully!"
    )


# ==========================================
# 18. ERROR HANDLING
# ==========================================

except Exception as error:

    st.error(
        f"Unable to load dashboard: {error}"
    )

    st.info(
        "For local MySQL mode, check the MySQL Server, database "
        "credentials and tables. For cloud CSV mode, confirm that "
        "the three cleaned CSV files exist in data/cleaned/."
    )
