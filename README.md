# RxBasket 💊
**Two-Sided Indian Pharmacy Unit-Economics Simulator (Branded vs. Jan Aushadhi Generics)**

🔗 **Live App:** [rx-basket-abhinav.streamlit.app](https://rx-basket-abhinav.streamlit.app)

> ⚠️ **Medical Disclaimer:** This tool is strictly for educational and economic simulation purposes. **Always consult a registered doctor or licensed pharmacist before switching or substituting any prescribed medication.**

---

## 📌 Overview
**RxBasket** is an interactive healthcare unit-economics simulator built to analyze the real-world trade-off between **patient medication affordability** and **retail pharmacy sustainability** in India. 

Using a curated dataset of **362 commonly prescribed chronic and acute medicines**, the simulator models how switching a monthly prescription basket from top-selling commercial brands to **Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP)** generics impacts both sides of the pharmacy counter.

---

## ✨ Key Features
* **Patient Savings Simulator:** Select multiple medicines to build a custom monthly prescription basket and compare total monthly/annual expenditure between branded MRPs and Jan Aushadhi prices.
* **Retail Chemist Break-Even Analyzer:** Adjust illustrative retail margin sliders (defaulting to a ~20% retail benchmark) to observe per-basket rupee profit compression and calculate the exact **break-even customer volume multiplier** required for a standalone chemist to maintain daily gross profit.
* **Interactive Basket Modeling:** Dynamically adjust tablet/strip quantities and compare per-unit vs. monthly costs across therapeutic categories.

---

## 🧮 Core Economic Logic
While switching from a ₹210 branded strip to a ₹19 Jan Aushadhi strip reduces a patient's out-of-pocket cost by **~91%**, an illustrative 20% retail margin shrinks from **₹42.00 per strip** down to **₹3.80 per strip**—requiring roughly **11× the customer volume** for a standalone retail pharmacy to earn the same rupee gross profit. RxBasket quantifies this tension clearly for students, pharmacists, and healthcare analysts.

---

## 🛠️ Tech Stack
* **Language:** Python
* **Framework:** Streamlit
* **Data Processing:** Pandas
* **Deployment:** Streamlit Community Cloud & GitHub

---

## 🚀 Run Locally
```bash
git clone [https://github.com/abhinavbncp/rx_basket.git](https://github.com/abhinavbncp/rx_basket.git)
cd rx_basket
pip install -r requirements.txt
streamlit run app.py
