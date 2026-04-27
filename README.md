# GTA 6 × Take-Two Stock Analysis

## 📌 Project Overview
This project analyzes how major GTA 6 development events influenced the stock price of Take-Two Interactive (TTWO) between 2021 and 2025.

It is built as an interactive Streamlit application.

---

## 🎯 Objective
To explore the relationship between GTA 6 milestones and TTWO stock performance.

---

## 📊 Features
- Price trend visualization with event markers
- Event impact analysis (adjustable window)
- Volatility comparison
- Methodology explanation

---

## 🗂 Data Source
- CRSP Daily Stock File (WRDS)
- Fields:
  - DlyCalDt (Date)
  - DlyPrc (Close Price)

---

## ⚙️ How to Run

```bash
pip install streamlit pandas numpy plotly
streamlit run app.py
```

---

## 📁 Structure

project/
│
├── app.py
├── data/
│   └── TTWO.csv
├── README.md

---

## ⚠️ Limitations
- No market benchmark
- Event windows may include noise
- Correlation ≠ causation

---

## 📌 Demo
Run locally using:
streamlit run app.py
