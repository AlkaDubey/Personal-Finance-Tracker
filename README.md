# 💰 Personal Finance Tracker

**Theme:** Lifestyle / Data Awareness  
**Problem:** Students often struggle to keep track of their daily expenses and savings.  
**Goal:** Build a simple Python + Excel-based finance tracker that helps visualize spending patterns, track savings, and generate summaries.

---

## 🧠 Project Overview

The **Personal Finance Tracker** reads an Excel sheet of daily expenses, analyzes the data using **Pandas** and **NumPy**, and generates a monthly financial summary along with visual insights such as category trends and savings percentage.

### 🎯 Features
- Read daily expense data from an Excel file  
- Categorize and summarize expenses using **Pandas**  
- Calculate averages, monthly deviations, and savings goals using **NumPy**  
- Generate a **monthly financial summary** Excel output  
- Visualize spending with a **pie chart**  
- Display top 3 spending categories and savings percentage  

---

## 🧩 Tech Stack

| Tool / Library | Purpose |
|----------------|----------|
| **Python** | Core programming language |
| **Pandas** | Data analysis and grouping |
| **NumPy** | Statistical calculations |
| **Matplotlib** | Pie chart visualization |
| **Excel (.xlsx)** | Data input and output |

---

## 📂 Data Input Format

The project expects an Excel file named `expenses.xlsx` with the following structure:

| Date       | Category   | Amount |
|-------------|-------------|--------|
| 2025-11-01  | Food        | 150    |
| 2025-11-01  | Transport   | 60     |
| 2025-11-02  | Shopping    | 500    |

---

## ⚙️ How It Works

1. **Read Data:** Import expenses from Excel using Pandas  
2. **Analyze:** Calculate total and category-wise expenses  
3. **Compute:** Use NumPy to find averages, deviations, and savings  
4. **Visualize:** Create a pie chart of spending patterns  
5. **Export:** Save a new Excel file `financial_summary.xlsx` with summarized results  

---

## 🖥️ Code Example

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Step 1: Read data
data = pd.read_excel("expenses.xlsx")

# Step 2: Summarize
category_sum = data.groupby("Category")["Amount"].sum()
total_expense = data["Amount"].sum()

# Step 3: Compute savings
income = 10000  # Example monthly income
savings = income - total_expense
savings_percent = (savings / income) * 100

# Step 4: Visualize
category_sum.plot(kind='pie', autopct='%1.1f%%')
plt.title("Spending by Category")
plt.show()

# Step 5: Export summary
summary = pd.DataFrame({
    'Total Expense': [total_expense],
    'Savings': [savings],
    'Savings %': [savings_percent]
})

with pd.ExcelWriter('financial_summary.xlsx') as writer:
    category_sum.to_excel(writer, sheet_name='Category Summary')
    summary.to_excel(writer, sheet_name='Monthly Summary')
