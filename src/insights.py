import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression

def detect_anomalies(expenses):
    data=expenses.copy()
    data["date"]=pd.to_datetime(data["date"])
    data["day_of_week"]=data["date"].dt.dayofweek
    data["day_of_month"]=data["date"].dt.day
    data["log_amount"]=np.log1p(data["amount"].clip(lower=0))
    features=data[["log_amount","day_of_week","day_of_month"]].fillna(0)
    model=IsolationForest(contamination="auto",random_state=42,n_estimators=150)
    data["is_anomaly"]=model.fit_predict(features)==-1
    data["anomaly_score"]=model.decision_function(features)
    return data

def _monthly_profiles(expenses):
    data=expenses.copy()
    data["date"]=pd.to_datetime(data["date"])
    data["month"]=data["date"].dt.to_period("M").astype(str)
    monthly=data.groupby("month").agg(
        total_spend=("amount","sum"),
        transaction_count=("amount","count"),
        average_transaction=("amount","mean")
    ).reset_index()
    return monthly

def cluster_spending(expenses):
    monthly=_monthly_profiles(expenses)
    if len(monthly)<3:
        return pd.DataFrame(),pd.DataFrame()
    features=monthly[["total_spend","transaction_count","average_transaction"]]
    scaled=StandardScaler().fit_transform(features)
    k=min(3,len(monthly))
    labels=KMeans(n_clusters=k,random_state=42,n_init=10).fit_predict(scaled)
    monthly["cluster_id"]=labels
    means=monthly.groupby("cluster_id")["total_spend"].mean().sort_values()
    names={}
    labels_order=list(means.index)
    for i,label in enumerate(labels_order):
        names[label]=["Lower-spend months","Mid-spend months","Higher-spend months"][min(i,2)]
    monthly["cluster"]=monthly["cluster_id"].map(names)
    summary=monthly.groupby("cluster").agg(
        months=("month","count"),
        average_monthly_spend=("total_spend","mean"),
        average_transactions=("transaction_count","mean")
    ).reset_index()
    summary["average_monthly_spend"]=summary["average_monthly_spend"].round(2)
    summary["average_transactions"]=summary["average_transactions"].round(1)
    return monthly,summary

def forecast_monthly_spend(expenses):
    monthly=_monthly_profiles(expenses).sort_values("month")
    if len(monthly)<3:
        return None
    x=np.arange(len(monthly)).reshape(-1,1)
    y=monthly["total_spend"].values
    model=LinearRegression().fit(x,y)
    estimate=float(model.predict(np.array([[len(monthly)]]))[0])
    return max(0,estimate)

def build_insights(expenses):
    data=expenses.copy()
    if data.empty: return ["Add expense transactions to generate observations."]
    total=data["amount"].sum()
    bycat=data.groupby("category")["amount"].sum().sort_values(ascending=False)
    topcat=bycat.index[0]
    share=bycat.iloc[0]/total*100 if total else 0
    avg=data["amount"].mean()
    result=[f"**{topcat}** is your largest recorded spending category, accounting for **{share:.1f}%** of expenses.",
            f"Your average recorded expense is **₹{avg:,.0f}**."]
    if len(data)>=2:
        largest=data.loc[data["amount"].idxmax()]
        result.append(f"Your largest single expense is **₹{largest['amount']:,.0f}** for *{largest['description']}*.")
    return result
