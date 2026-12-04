# 🏫 CampusPulse – Smart Campus Intelligence System

CampusPulse is a data-driven smart campus monitoring application designed to analyze electricity consumption, water usage, and canteen food waste.

It uses Python, MySQL, Streamlit, and machine learning to transform campus resource data into meaningful insights and recommendations.

## 🚀 Live Application

https://campuspulse-aathavan.streamlit.app/

## ✨ Key Features

- **Electricity Analytics:** Monitor electricity consumption and compare usage across campus locations.
- **Water Analytics:** Analyze daily water consumption.
- **Food Waste Analytics:** Track food preparation, serving, and waste.
- **AI Anomaly Detection:** Identify unusual electricity consumption patterns.
- **Smart Recommendations:** Generate suggestions based on resource usage.
- **Interactive Dashboard:** Explore data using charts and date filters.
- **Report Generation:** Download CSV reports for further analysis.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing |
| NumPy | Numerical operations |
| MySQL | Database management |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| Scikit-learn | Anomaly detection |
| Git & GitHub | Version control |

## 📁 Project Structure

```text
CampusPulse/
│
├── analytics/
│   ├── anomaly_detection.py
│   └── recommendation_engine.py
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── cleaned/
│
├── database/
│
├── reports/
│
├── scripts/
│   ├── generate_dataset.py
│   ├── clean_data.py
│   ├── data_quality_report.py
│   └── load_data_to_mysql.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/aathavan-thiyakeswaran/CampusPulse.git
```

### 2. Open the project folder

```bash
cd CampusPulse
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment (Windows)

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the dashboard

```bash
streamlit run dashboard/app.py
```

## 📊 Project Modules

1. Data Generation
2. Data Cleaning and Quality Validation
3. MySQL Data Storage
4. Interactive Resource Analytics
5. AI-Based Anomaly Detection
6. Smart Recommendation Engine
7. CSV Report Generation

## 🎯 Project Objective

The objective of CampusPulse is to demonstrate how data analytics and machine learning can support better campus resource monitoring, identify unusual consumption patterns, and encourage sustainable resource management.

## 👨‍💻 Developer

**Aathavan Thiyakeswaran**

GitHub: https://github.com/aathavan-thiyakeswaran

## 📌 Project Status

Developed as a student project. Uses simulated campus resource datasets.
