# Clinical Data Dashboard

A lightweight web application for visualizing clinical and medical device
performance metrics over time. The dashboard enables operators and engineers
to quickly assess system reliability, identify anomalies, and understand
operational trends from timestamped data.

---

## Why This Project

Clinical and hospital monitoring systems require extremely high availability.
Even small drops in uptime or spikes in errors can impact patient care.
This project demonstrates how backend services can ingest operational data,
process it, and surface meaningful insights through interactive visualizations.

---

## Features

- Upload CSV files containing clinical or device performance metrics
- Automatic detection of timestamp (time-series) columns
- Interactive visualizations using Plotly:
  - Uptime trends over time
  - Metric distributions
  - Correlation between performance metrics
- Data quality insights:
  - Missing value analysis
  - Summary statistics preview

---

## Example Metrics Visualized

| Metric | Description |
|------|------------|
| timestamp | When the metric was recorded |
| device_id | Unique identifier for each device |
| uptime_pct | Percentage of time the device was operational |
| error_count | Number of errors recorded |
| cpu_pct | CPU utilization percentage |
| mem_pct | Memory utilization percentage |
| site | Device location or hospital site |

---

## How to Interpret the Dashboard

- **Uptime Trend:**  
  A consistently high, flat line (~99–100%) indicates stable system health.  
  Drops or downward trends signal potential reliability issues.

- **Distributions:**  
  Highlight how often devices operate within acceptable ranges.

- **Correlations:**  
  Help identify relationships between system load (CPU, memory) and reliability.

---

## Tech Stack

- Python
- Flask
- pandas
- Plotly
- HTML / CSS

---

## Getting Started

```bash
git clone https://github.com/YOUR_USERNAME/clinical-dashboard.git
cd clinical-dashboard
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
python app.py

