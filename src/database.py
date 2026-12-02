import sqlite3
from pathlib import Path

def connect(path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    return sqlite3.connect(path)

def init_db(path):
    with connect(path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL, description TEXT NOT NULL, category TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('Expense','Income')),
            amount REAL NOT NULL CHECK(amount > 0), payment_method TEXT DEFAULT 'Other'
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS budgets(
            category TEXT PRIMARY KEY, monthly_limit REAL NOT NULL
        )""")

def add_transaction(path,tx_date,description,category,tx_type,amount,payment_method):
    with connect(path) as con:
        con.execute("INSERT INTO transactions(date,description,category,type,amount,payment_method) VALUES(?,?,?,?,?,?)",
                    (tx_date,description,category,tx_type,amount,payment_method))

def get_transactions(path):
    import pandas as pd
    with connect(path) as con:
        return pd.read_sql_query("SELECT * FROM transactions",con)

def delete_transaction(path,txid):
    with connect(path) as con:
        con.execute("DELETE FROM transactions WHERE id=?",(txid,))

def set_budget(path,category,limit_amount):
    with connect(path) as con:
        con.execute("INSERT INTO budgets(category,monthly_limit) VALUES(?,?) ON CONFLICT(category) DO UPDATE SET monthly_limit=excluded.monthly_limit",
                    (category,limit_amount))

def get_budgets(path):
    with connect(path) as con:
        rows=con.execute("SELECT category,monthly_limit FROM budgets ORDER BY category").fetchall()
    return [{"category":r[0],"monthly_limit":r[1]} for r in rows]
