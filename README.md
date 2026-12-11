# 📊 Sales Data Analysis Application

A professional, full-featured Sales Data Analysis web application built with
**Python, Pandas, NumPy, Plotly, and Streamlit**. Upload sales CSV files, clean
and preprocess the data, analyze performance, visualize insights, and export
reports — all from a modern SaaS-style dashboard.

> **Week 2 Internship Project** — ready for demonstration, portfolio use, and
> GitHub submission.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-red?logo=streamlit)](https://streamlit.io)
[![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458?logo=pandas)](https://pandas.pydata.org)
[![Plotly](https://img.shields.io/badge/Plotly-5.0%2B-3e4f92?logo=plotly)](https://plotly.com)
[![Tests](https://img.shields.io/badge/pytest-24%20passing-green)](https://pytest.org)

---

## 📑 Table of Contents

- [Project Objective](#project-objective)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Application Modules](#application-modules)
- [Project Folder Structure](#project-folder-structure)
- [Installation Instructions](#installation-instructions)
- [How to Run the Application](#how-to-run-the-application)
- [Dataset Information](#dataset-information)
- [Example Outputs](#example-outputs)
- [Running Tests](#running-tests)
- [Future Enhancements](#future-enhancements)
- [GitHub Submission](#github-submission)
- [License](#license)

---

## 🎯 Project Objective

Analyze real-world sales datasets and generate meaningful business insights. The
application lets users upload sales CSV files, combine multiple files, clean and
preprocess data, analyze monthly trends, identify top-selling products, evaluate
city-wise performance, generate interactive charts, produce automatic business
insights, and export cleaned datasets and reports.

All analytics are computed from the actual uploaded data — **no hardcoded or
placeholder statistics**.

---

## ✨ Key Features

| Module | Features |
|--------|----------|
| **Dashboard Overview** | KPI cards (revenue, orders, AOV, products, customers, best city), monthly revenue trend, top products, city distribution, recent records |
| **Upload Sales Dataset** | Single and multi-CSV upload, auto column-name mapping (Date→Order Date, Revenue→Sales, Qty→Quantity, etc.), preview, validation, success/error messages, sample CSV download |
| **Data Cleaning** | Missing-value detection, duplicate removal, missing-value strategies (drop/fill), datetime and numeric conversion, whitespace trimming, before/after statistics, original data never modified |
| **Sales Analysis** | Monthly revenue + best/worst month, top-10 products, best/lowest product, city revenue & orders, order KPIs, month-over-month growth |
| **Data Visualization** | Interactive Plotly charts: monthly line chart, product bar chart, city bar chart, category pie chart, sales distribution histogram, quantity vs revenue scatter |
| **Business Insights** | Auto-generated insights from actual results (growth/decline, top performers, low-sales quartile products) |
| **Export & Reports** | Download cleaned CSV, monthly/product/city report CSVs, PDF analysis report (reportlab) |
| **Settings** | Dark theme (default) / light theme toggle, dataset info, reset analysis, clear data with confirmation, application info |

---

## 🛠 Technology Stack

- **Python 3** — backend language
- **Pandas / NumPy** — data processing and analysis
- **Streamlit** — web frontend framework
- **Plotly** — interactive visualizations
- **Matplotlib** — charts in the analysis notebook
- **ReportLab** — PDF report generation (optional)
- **pytest** — automated unit testing
- **Git & GitHub** — version control

---

## 🧱 Application Modules

Backend logic is organized into reusable modules under `modules/`:

- `data_loader.py` — CSV loading, column alias mapping, validation, multi-file combining
- `data_cleaner.py` — cleaning pipeline, missing values, duplicates, type conversion
- `sales_analysis.py` — monthly, product, city, and order analyses + KPIs
- `visualizations.py` — Plotly charts
- `business_insights.py` — data-driven insights
- `report_generator.py` — CSV/PDF report generation

---

## 📁 Project Folder Structure

```
sales-analysis/
│
├── app.py                      # Streamlit frontend (all 8 pages)
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .gitignore                  # Git ignore rules
│
├── data/
│   └── sample_sales.csv        # Bundled synthetic sample dataset (35 records)
│
├── modules/                    # Backend logic
│   ├── __init__.py
│   ├── data_loader.py
│   ├── data_cleaner.py
│   ├── sales_analysis.py
│   ├── visualizations.py
│   ├── business_insights.py
│   └── report_generator.py
│
├── assets/
│   └── style.css               # Custom premium dashboard styles
│
├── notebooks/
│   └── sales_analysis.ipynb    # Google Colab-compatible analysis notebook
│
└── tests/
    ├── test_data_loader.py
    ├── test_data_cleaner.py
    └── test_sales_analysis.py  # 24 unit tests, all passing
```

---

## 🚀 Installation Instructions

### Prerequisites

- Python 3.8 or higher
- `pip` package manager

### Step 1: Download the project

```bash
# If cloned from GitHub
git clone https://github.com/YOUR_USERNAME/sales-analysis.git
cd sales-analysis
```

### Step 2: Create a virtual environment (recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶ How to Run the Application

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

### Using the app

1. **Dashboard Overview** — view live KPI cards and charts (requires data).
2. **Upload Sales Dataset** — upload one or more CSVs, or load the bundled sample data.
3. **Data Cleaning** — inspect missing values/duplicates, choose cleaning options, run the pipeline, review the before/after report.
4. **Sales Analysis** — KPIs, monthly summary, top products, city performance, recent records.
5. **Data Visualization** — six interactive Plotly charts.
6. **Business Insights** — automatic insights computed from your data.
7. **Export & Reports** — download cleaned CSV, monthly/product/city reports, PDF report.
8. **Settings** — theme, dataset info, reset/clear with confirmation.

---

## 📊 Dataset Information

### Sample dataset (`data/sample_sales.csv`)

- 35 synthetic sales records (January – December 2024)
- Columns: Order ID, Order Date, Product, Quantity, Price, Sales, City, Customer ID, Category
- Products across Electronics, Furniture, and Stationery categories in 4 cities
- Clearly marked as synthetic; intended for testing and demonstration

The application also works with your own datasets. Required columns:
`Order Date`, `Product`, `Quantity`, `Sales`, `City`.
Common variations are auto-detected (`Date`, `Revenue`, `Qty`, `Location`, etc.).

### Robustness

The app does not crash on empty, corrupted, or unexpectedly-columned files — user-friendly
error messages are shown instead of tracebacks.

---

## 📈 Example Outputs

After loading the sample data, the dashboard computes (values from the actual data):

- **Total Revenue:** $3,789.50
- **Total Orders:** 35
- **Average Order Value:** $108.27
- **Top Product:** Monitor ($1,194.00)
- **Top City:** New York

Charts render monthly revenue, top-10 products, city distribution, category mix, sales distribution, and quantity-vs-revenue scatter — all interactive with tooltips.

---

## 🧪 Running Tests

Automated unit tests are included under `tests/`:

```bash
pytest tests/ -v
```

**Result:** 24 tests passing — covering data loading, column normalization, cleaning
pipeline, missing values, duplicates, type conversion, and all sales analyses
(including empty-dataframe safety).

---

## 🔮 Future Enhancements

- Excel (.xlsx) file upload support
- Scheduled email reports
- Date-range and product/city filters
- User authentication and multi-tenant workspaces
- Predictive sales forecasting
- Deploy to Streamlit Community Cloud

---

## 🚀 GitHub Submission

```bash
cd sales-analysis
git init
git add .
git commit -m "Initial commit: Sales Data Analysis application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/sales-analysis.git
git push -u origin main
```

### Streamlit Cloud deployment

1. Push the repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, select your repository, branch `main`, main file path `app.py`.
4. Click **Deploy**.

---

## 👤 Author Information

**Name:** Thirumurugan B  
**GitHub:** https://github.com/thirumurugan-1911  
**LinkedIn:** https://www.linkedin.com/in/thirumurugan-b-302800380                                                                                          
**Email:** thiru191127@gmail.com  

---


## 📄 License

This project is open-source and available for educational and internship submission purposes.

---

**Built with ❤️ using Python, Pandas, Plotly, and Streamlit**
