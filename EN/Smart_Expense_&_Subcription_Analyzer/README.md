# Smart Expense & Subscription Analyzer (Python + Power BI)

An end-to-end personal finance data pipeline built with **Python (`pandas`)** and **Power BI Desktop**. The Python script cleans transaction dates and amounts, categorizes expenses, detects recurring subscriptions based on repeat merchant frequency and consistent pricing (within a `1.00` spread), and exports `powerbi_final_transactions.csv` for interactive reporting in Power BI.

## Dashboard Preview

![Power BI Expense & Subscription Dashboard](dashboard.png)

## Project Structure

* `final_power_bi.py` — Cleans raw transactions, assigns spending categories (`Subscription`, `Groceries`, `Income`, `Other`), flags recurring subscriptions (`is_recurring`), formats `year_month`, and exports `powerbi_final_transactions.csv`.
* `powerbi_final_transactions.csv` — Processed dataset exported by Python and loaded into Power BI.
* `subscriptions.pbix` — Interactive Power BI report featuring KPI cards, category & monthly charts, slicers, and a transaction detail table.
* `dashboard.png` — Screenshot of the completed Power BI report.

## How It Works

1. **Data Cleaning & Normalization:** Parses mixed date formats into proper dates, converts amounts to numeric values, separates expenses into a positive `spending` column, and generates `year_month` (`YYYY-MM`).
2. **Category Detection:** Classifies merchants into categories such as `Subscription`, `Groceries`, `Income`, or `Other`.
3. **Recurring Subscription Logic:** Groups spending transactions by `merchant` and flags charges as recurring (`is_recurring = True`) when a merchant appears at least twice with a price difference (`max - min`) of `<= 1.00`.
4. **Power BI Dashboard:** Visualizes `Total Spending` and `Recurring Spending` via KPI cards, compares spending by category and month, filters dynamically using `category` and `is_recurring` slicers, and lists individual transactions in a table.

## Key Measures (DAX)

* `Total Spending` — Calculates total spending across filtered transactions.
* `Recurring Spending` — Calculates spending filtered to recurring subscriptions (`is_recurring = True`).

## How to Run

1. Run the Python script to generate or update `powerbi_final_transactions.csv`:
   ```bash
   python final_power_bi.py