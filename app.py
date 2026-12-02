import sqlite3
from pathlib import Path
from datetime import date, datetime
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from src.database import init_db, add_transaction, get_transactions, delete_transaction, set_budget, get_budgets
from src.insights import detect_anomalies, cluster_spending, forecast_monthly_spend, build_insights

st.set_page_config(page_title="Pennywise AI | Smart Money", page_icon="💸", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.block-container {padding-top:1.5rem; padding-bottom:3rem; max-width:1400px;}
.hero {padding:26px 30px;border-radius:22px;background:linear-gradient(115deg,#132b35,#205b55 65%,#357b69);color:#f5fbf8;margin-bottom:18px;}
.hero h1 {font-family:Manrope,sans-serif;font-size:2.1rem;font-weight:800;margin:0;}
.hero p {color:#d2e9e1;margin:.45rem 0 0 0;font-size:1rem;}
.metric-card {background:#f3f7f5;border:1px solid #e1ebe6;padding:16px 18px;border-radius:16px;min-height:100px;}
.metric-label {color:#64756e;font-size:.82rem;font-weight:600;}
.metric-value {color:#173c35;font-family:Manrope,sans-serif;font-size:1.65rem;font-weight:800;margin-top:5px;}
.small-note {color:#718078;font-size:.82rem;}
div[data-testid="stMetric"] {background:#f3f7f5;border:1px solid #e1ebe6;padding:14px 16px;border-radius:15px;}
div[data-testid="stMetricLabel"] p {color:#64756e!important;}
div[data-testid="stMetricValue"] {color:#173c35;}
section[data-testid="stSidebar"] {background:#f5f8f6;}
.stButton>button {border-radius:10px;font-weight:600;}
</style>
""", unsafe_allow_html=True)

DB_PATH = Path("data/smartspend.db")
init_db(DB_PATH)

def money(x):
    return f"₹{x:,.0f}"

st.sidebar.markdown("## 💸 Pennywise AI")
st.sidebar.caption("Your money, made more mindful.")
page = st.sidebar.radio("Workspace", ["Overview", "Transactions", "Budgets", "AI Insights", "About the project"])
st.sidebar.markdown("---")
st.sidebar.caption("🔒 Your transactions stay in your local SQLite database when running locally.")

df = get_transactions(DB_PATH)
if not df.empty:
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    expenses = df[df["type"] == "Expense"].copy()
    income = df[df["type"] == "Income"].copy()
else:
    expenses = pd.DataFrame()
    income = pd.DataFrame()

if page == "Overview":
    st.markdown('<div class="hero"><h1>Spend smarter. Feel more in control.</h1><p>A personal finance workspace with machine-learning insights — not just another expense list.</p></div>', unsafe_allow_html=True)
    today = date.today()
    month_key = today.strftime("%Y-%m")
    month_exp = expenses[expenses["month"] == month_key] if not expenses.empty else expenses
    month_inc = income[income["month"] == month_key] if not income.empty else income
    total_exp = float(month_exp["amount"].sum()) if not month_exp.empty else 0
    total_inc = float(month_inc["amount"].sum()) if not month_inc.empty else 0
    net = total_inc - total_exp
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("This month's spending", money(total_exp))
    c2.metric("This month's income", money(total_inc))
    c3.metric("Available balance*", money(net))
    c4.metric("Transactions logged", f"{len(df):,}")
    st.caption("*Income minus expenses recorded in the current month; not a bank balance.")
    left,right = st.columns([1.4,1])
    with left:
        st.subheader("Spending over time")
        if not expenses.empty:
            monthly = expenses.groupby("month",as_index=False)["amount"].sum().sort_values("month")
            fig=px.area(monthly,x="month",y="amount",markers=True,labels={"month":"Month","amount":"Expense (₹)"})
            fig.update_traces(line_color="#24735f",fillcolor="rgba(36,115,95,.13)")
            fig.update_layout(height=310,margin=dict(l=5,r=5,t=15,b=5),plot_bgcolor="white",paper_bgcolor="white")
            st.plotly_chart(fig,use_container_width=True)
        else:
            st.info("Add a few transactions to see your spending trend.")
    with right:
        st.subheader("Where your money goes")
        if not expenses.empty:
            cat=expenses.groupby("category",as_index=False)["amount"].sum().sort_values("amount",ascending=False)
            fig=px.pie(cat,names="category",values="amount",hole=.62)
            fig.update_layout(height=310,margin=dict(l=5,r=5,t=15,b=5),showlegend=True)
            st.plotly_chart(fig,use_container_width=True)
        else:
            st.info("Your category breakdown will appear here.")
    st.subheader("Recent activity")
    if not df.empty:
        show=df.sort_values("date",ascending=False).head(6)[["date","description","category","type","amount"]].copy()
        show["date"]=show["date"].dt.strftime("%d %b %Y")
        show["amount"]=show["amount"].map(money)
        st.dataframe(show,use_container_width=True,hide_index=True)
    else:
        st.warning("Your workspace is empty. Open Transactions to add your first entry.")

elif page == "Transactions":
    st.title("Transactions")
    st.caption("Log income and expenses, or import a CSV file.")
    tab1,tab2=st.tabs(["＋ Add a transaction","⇧ Import CSV"])
    with tab1:
        with st.form("add_tx",clear_on_submit=True):
            a,b,c=st.columns(3)
            tx_date=a.date_input("Date",value=date.today())
            tx_type=b.selectbox("Type",["Expense","Income"])
            amount=c.number_input("Amount (₹)",min_value=1.0,value=250.0,step=50.0)
            description=st.text_input("Description",placeholder="e.g. Grocery shopping")
            d,e=st.columns(2)
            category=d.selectbox("Category",["Food","Transport","Shopping","Bills","Health","Education","Entertainment","Rent","Travel","Salary","Freelance","Other"])
            payment=e.selectbox("Payment method",["UPI","Cash","Card","Bank transfer","Other"])
            submitted=st.form_submit_button("Save transaction",use_container_width=True)
            if submitted:
                if not description.strip():
                    st.error("Please enter a short description.")
                else:
                    add_transaction(DB_PATH,tx_date.isoformat(),description.strip(),category,tx_type,float(amount),payment)
                    st.success("Transaction saved.")
                    st.rerun()
    with tab2:
        st.markdown("Upload a CSV with columns: `date, description, category, type, amount` (optional: `payment_method`).")
        uploaded=st.file_uploader("Choose CSV",type=["csv"])
        if uploaded:
            try:
                incoming=pd.read_csv(uploaded)
                required={"date","description","category","type","amount"}
                if not required.issubset(set(incoming.columns.str.lower())):
                    st.error("CSV is missing one or more required columns.")
                else:
                    incoming.columns=incoming.columns.str.lower()
                    st.dataframe(incoming.head(8),use_container_width=True)
                    if st.button("Import these rows"):
                        count=0
                        for _,r in incoming.iterrows():
                            typ=str(r["type"]).title()
                            if typ not in ["Expense","Income"]: continue
                            add_transaction(DB_PATH,str(pd.to_datetime(r["date"]).date()),str(r["description"]),str(r["category"]),typ,float(r["amount"]),str(r.get("payment_method","Other")))
                            count+=1
                        st.success(f"Imported {count} transactions.")
                        st.rerun()
            except Exception as ex:
                st.error(f"Could not read this CSV: {ex}")
    st.divider()
    st.subheader("All transactions")
    if not df.empty:
        f1,f2=st.columns(2)
        chosen_type=f1.selectbox("Filter type",["All","Expense","Income"])
        search=f2.text_input("Search description or category")
        view=df.copy()
        if chosen_type!="All": view=view[view["type"]==chosen_type]
        if search: view=view[view["description"].str.contains(search,case=False,na=False)|view["category"].str.contains(search,case=False,na=False)]
        view=view.sort_values("date",ascending=False)
        st.dataframe(view[["id","date","description","category","type","amount","payment_method"]],use_container_width=True,hide_index=True)
        with st.expander("Delete a transaction"):
            txid=st.number_input("Transaction ID",min_value=1,step=1)
            if st.button("Delete selected ID"):
                delete_transaction(DB_PATH,int(txid))
                st.success("Deleted if that ID existed.")
                st.rerun()
    else:
        st.info("No transactions yet.")

elif page == "Budgets":
    st.title("Monthly budgets")
    st.caption("Set category limits and track your actual spending against them.")
    with st.form("budget_form"):
        a,b=st.columns(2)
        cat=a.selectbox("Category",["Food","Transport","Shopping","Bills","Health","Education","Entertainment","Rent","Travel","Other"])
        limit=b.number_input("Monthly limit (₹)",min_value=1.0,value=3000.0,step=250.0)
        save=st.form_submit_button("Save budget")
        if save:
            set_budget(DB_PATH,cat,float(limit))
            st.success("Budget saved.")
            st.rerun()
    budgets=get_budgets(DB_PATH)
    if budgets:
        current=expenses[expenses["month"]==date.today().strftime("%Y-%m")] if not expenses.empty else expenses
        for item in budgets:
            spent=float(current[current["category"]==item["category"]]["amount"].sum()) if not current.empty else 0
            ratio=min(spent/item["monthly_limit"],1.0)
            st.markdown(f"**{item['category']}** — {money(spent)} of {money(item['monthly_limit'])}")
            st.progress(ratio)
            if spent>item["monthly_limit"]:
                st.warning(f"{item['category']} is over its monthly limit by {money(spent-item['monthly_limit'])}.")
    else:
        st.info("No budgets yet. Create your first category budget above.")

elif page == "AI Insights":
    st.title("AI spending insights")
    st.caption("Machine-learning features run on the transactions you provide. Use a reasonable history for more reliable patterns.")
    if len(expenses)<8:
        st.info("Add at least 8 expense transactions to enable anomaly detection and spending-pattern clustering. A longer history gives more meaningful results.")
    else:
        anomalies=detect_anomalies(expenses)
        flagged=anomalies[anomalies["is_anomaly"]]
        st.subheader("Unusual spending detector")
        st.write("Isolation Forest looks for transactions that differ from your usual spending pattern. A flag is a prompt to review — not proof of fraud or a mistake.")
        if flagged.empty:
            st.success("No unusual transactions were flagged in the current dataset.")
        else:
            st.warning(f"{len(flagged)} transaction(s) look unusual compared with the rest of your history.")
            st.dataframe(flagged[["date","description","category","amount","anomaly_score"]].sort_values("anomaly_score"),use_container_width=True,hide_index=True)
        st.divider()
        st.subheader("Spending behaviour clusters")
        clustered,summary=cluster_spending(expenses)
        if not summary.empty:
            st.write("K-Means groups months with similar spending profiles. Cluster names are descriptive labels generated from the group averages.")
            st.dataframe(summary,use_container_width=True,hide_index=True)
            fig=px.scatter(clustered,x="total_spend",y="transaction_count",color="cluster",size="average_transaction",hover_data=["month"],labels={"total_spend":"Monthly spend (₹)","transaction_count":"Number of expenses"})
            st.plotly_chart(fig,use_container_width=True)
        st.divider()
        st.subheader("Next-month spending estimate")
        prediction=forecast_monthly_spend(expenses)
        if prediction is None:
            st.info("Add at least 3 different months of expense history to estimate next month's spending.")
        else:
            st.metric("Estimated next-month expenses",money(prediction))
            st.caption("A simple Linear Regression trend estimate. It is an educational estimate, not financial advice.")
        st.divider()
        st.subheader("Plain-language observations")
        for insight in build_insights(expenses):
            st.markdown(f"- {insight}")

elif page == "About the project":
    st.title("About Pennywise AI")
    st.markdown("""
**Pennywise AI** is a portfolio project that combines expense tracking, visual analytics and introductory machine learning.

**Core technologies**
- Python, Pandas and SQLite for data handling and storage
- Streamlit for the interactive web application
- Plotly for visual analytics
- Scikit-learn for Isolation Forest, K-Means and Linear Regression

**Machine-learning methods**
- **Isolation Forest:** flags transactions that look unusual relative to the supplied history.
- **K-Means:** groups months with similar spending profiles.
- **Linear Regression:** estimates next month's spending from historical monthly totals.

**Data note:** Any starter/sample records are synthetic demonstration data. The models are educational, and their outputs should not be treated as financial advice or fraud determinations.
""")
