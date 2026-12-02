# Pennywise AI — Smart Expense Tracker

A creative personal-finance web app built with Python, Streamlit, SQLite, Plotly and scikit-learn. It goes beyond recording expenses by adding machine-learning-powered spending analysis.

## Features
- Add income and expense transactions
- Import transactions from CSV
- Interactive monthly overview and category charts
- Category-wise monthly budgets and overspending alerts
- SQLite storage for local runs
- **Isolation Forest** to flag unusual transactions
- **K-Means clustering** to group months by spending behaviour
- **Linear Regression** to estimate next-month spending when at least three months of history are available
- Plain-language spending observations

## Tech stack
Python · Streamlit · Pandas · NumPy · SQLite · Plotly · Scikit-learn

## Run locally (Windows)
1. Install Python 3.10 or newer.
2. Download or clone this repository.
3. Open Command Prompt inside the project folder.
4. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start the website:

   ```bash
   python -m streamlit run app.py
   ```

6. Open the local address shown in the terminal (usually `http://localhost:8501`).

## CSV import format
Required columns: `date`, `description`, `category`, `type`, `amount`  
Optional column: `payment_method`

Use `Expense` or `Income` for the `type` column. Dates should be parseable by Pandas.

## Machine learning notes
- Isolation Forest uses log transaction amount and date features to identify outliers. An anomaly is only a review prompt, not a fraud verdict.
- K-Means clusters monthly spending profiles using total spend, transaction count and average transaction size.
- Linear Regression fits a simple trend to monthly expense totals and extrapolates one month ahead. It requires at least three distinct months.

These are educational portfolio implementations. Results depend on the quantity and quality of transaction history and are not financial advice.

## Data and privacy
No real bank connection is used. Transactions entered while running locally are stored in `data/smartspend.db`. Do not upload a database containing personal financial information to a public repository. The `.gitignore` excludes local database files.

## Resume description (use after running and understanding the project)
**Pennywise AI — ML-Powered Expense Tracker | Python, Streamlit, SQLite, Scikit-learn**
- Built an interactive expense-tracking web app with transaction management, CSV import, category budgets and spending visualisations.
- Applied Isolation Forest for unusual-transaction detection and K-Means to segment monthly spending patterns.
- Used Linear Regression to estimate upcoming monthly expenses from historical spending data.
