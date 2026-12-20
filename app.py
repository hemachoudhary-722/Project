import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Banking & Financial Trends", page_icon="🏦", layout="wide")

st.markdown("""
<style>
.stApp {background:#f5f7fb;}
[data-testid="stMetric"] {background:white;border:1px solid #e3e8f0;padding:15px;border-radius:12px;}
[data-testid="stSidebar"] {background:#edf2f8;}
h1,h2,h3 {color:#183153;}
</style>
""", unsafe_allow_html=True)

st.title("🏦 Banking & Financial Trends Dashboard")
st.caption("Explore transaction activity, cash flow, customer behaviour, branch performance and loan trends.")

def read_data(upload):
    if upload.name.lower().endswith(".csv"):
        return pd.read_csv(upload)
    return pd.read_excel(upload)

def standardize(df):
    df = df.copy()
    aliases = {
        "transaction id":"Transaction_ID", "transaction_id":"Transaction_ID",
        "transaction date":"Date", "date":"Date",
        "customer id":"Customer_ID", "customer_id":"Customer_ID",
        "account id":"Account_ID", "account_id":"Account_ID",
        "account type":"Account_Type", "account_type":"Account_Type",
        "transaction type":"Transaction_Type", "transaction_type":"Transaction_Type",
        "direction":"Direction", "credit/debit":"Direction",
        "amount":"Amount", "balance":"Balance", "branch":"Branch",
        "channel":"Channel", "status":"Status",
        "loan id":"Loan_ID", "loan_id":"Loan_ID", "loan type":"Loan_Type",
        "loan_type":"Loan_Type", "loan amount":"Loan_Amount",
        "loan_amount":"Loan_Amount", "outstanding balance":"Outstanding_Balance",
        "outstanding_balance":"Outstanding_Balance", "interest rate":"Interest_Rate",
        "interest_rate":"Interest_Rate", "loan status":"Loan_Status",
        "loan_status":"Loan_Status", "disbursement date":"Disbursement_Date"
    }
    return df.rename(columns={c: aliases.get(str(c).strip().lower(), c) for c in df.columns})

def money(x):
    return f"₹{x:,.2f}"

def prepare_transactions(df):
    df = standardize(df)
    missing = [c for c in ["Date", "Amount"] if c not in df.columns]
    if missing:
        raise ValueError("Transactions file must include Date and Amount. See README for the full suggested format.")
    defaults = {
        "Transaction_ID":[f"TXN-{i+1:05d}" for i in range(len(df))],
        "Customer_ID":"Unknown", "Account_ID":"Unknown", "Branch":"Not specified",
        "Account_Type":"Not specified", "Transaction_Type":"Unspecified",
        "Direction":"Credit", "Balance":0, "Channel":"Not specified", "Status":"Successful"
    }
    for col, value in defaults.items():
        if col not in df.columns:
            df[col] = value
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").abs()
    df["Balance"] = pd.to_numeric(df["Balance"], errors="coerce")
    df = df.dropna(subset=["Date", "Amount"]).copy()
    df["Direction"] = df["Direction"].astype(str).str.strip().str.title().replace({
        "Deposit":"Credit", "Inflow":"Credit", "Withdrawal":"Debit", "Outflow":"Debit"
    })
    df["Status"] = df["Status"].astype(str).str.strip().str.title().replace({
        "Success":"Successful", "Completed":"Successful", "Complete":"Successful", "Fail":"Failed"
    })
    df.loc[~df["Direction"].isin(["Credit","Debit"]), "Direction"] = "Credit"
    return df

def prepare_loans(df):
    df = standardize(df)
    if "Loan_Amount" not in df.columns:
        raise ValueError("Loan file must contain Loan_Amount.")
    defaults = {
        "Loan_ID":[f"LOAN-{i+1:04d}" for i in range(len(df))],
        "Customer_ID":"Unknown", "Loan_Type":"Not specified",
        "Outstanding_Balance":0, "Interest_Rate":0, "Loan_Status":"Not specified",
        "Disbursement_Date":pd.NaT
    }
    for col, value in defaults.items():
        if col not in df.columns:
            df[col] = value
    for col in ["Loan_Amount","Outstanding_Balance","Interest_Rate"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["Disbursement_Date"] = pd.to_datetime(df["Disbursement_Date"], errors="coerce")
    return df.dropna(subset=["Loan_Amount"])

with st.sidebar:
    st.header("📂 Data uploads")
    txn_file = st.file_uploader("Transactions (CSV / Excel)", type=["csv","xlsx","xls"])
    loan_file = st.file_uploader("Optional loan portfolio (CSV / Excel)", type=["csv","xlsx","xls"])
    st.caption("Use anonymised IDs. Never upload PINs, passwords, CVVs or full card numbers.")

try:
    if txn_file:
        raw = read_data(txn_file)
        source = txn_file.name
    else:
        sample = Path(__file__).with_name("sample_banking_transactions.csv")
        if not sample.exists():
            st.info("Upload a banking transactions file in the sidebar to begin.")
            st.stop()
        raw = pd.read_csv(sample)
        source = "sample_banking_transactions.csv (illustrative sample)"
    data = prepare_transactions(raw)
except Exception as e:
    st.error(f"Could not load transactions: {e}")
    st.stop()

if data.empty:
    st.warning("No valid transaction records were found.")
    st.stop()

with st.sidebar:
    st.divider()
    st.header("🔎 Filters")
    dmin, dmax = data.Date.min().date(), data.Date.max().date()
    date_filter = st.date_input("Date range", value=(dmin,dmax), min_value=dmin, max_value=dmax)
    if isinstance(date_filter, (tuple,list)) and len(date_filter)==2:
        start, end = date_filter
    else:
        start = end = date_filter
    branch_options = sorted(data.Branch.fillna("Not specified").astype(str).unique())
    channel_options = sorted(data.Channel.fillna("Not specified").astype(str).unique())
    status_options = sorted(data.Status.fillna("Not specified").astype(str).unique())
    branches = st.multiselect("Branches", branch_options, default=branch_options)
    channels = st.multiselect("Channels", channel_options, default=channel_options)
    statuses = st.multiselect("Statuses", status_options, default=status_options)

view = data[
    data.Date.dt.date.between(start,end)
    & data.Branch.astype(str).isin(branches)
    & data.Channel.astype(str).isin(channels)
    & data.Status.astype(str).isin(statuses)
].copy()
if view.empty:
    st.warning("No records match the selected filters.")
    st.stop()

successful = view[view.Status.str.lower().isin(["successful","success","completed"])]
credit = successful.loc[successful.Direction=="Credit","Amount"].sum()
debit = successful.loc[successful.Direction=="Debit","Amount"].sum()
net = credit-debit
success_rate = view.Status.str.lower().isin(["successful","success","completed"]).mean()*100
avg_txn = successful.Amount.mean() if not successful.empty else 0

st.subheader("Financial overview")
k = st.columns(5)
k[0].metric("Total credits", money(credit))
k[1].metric("Total debits", money(debit))
k[2].metric("Net cash flow", money(net))
k[3].metric("Transactions", f"{len(view):,}")
k[4].metric("Success rate", f"{success_rate:.1f}%")
st.caption(f"Source: {source} · Credit/debit totals include successful transactions only.")

overview, transactions, customers, loans, explorer = st.tabs([
    "📊 Overview","💳 Transactions","👥 Customers & branches","🏠 Loans","🗂️ Data explorer"
])

with overview:
    monthly = successful.copy()
    monthly["Month"] = monthly.Date.dt.to_period("M").dt.to_timestamp()
    flow = monthly.groupby(["Month","Direction"],as_index=False).Amount.sum()
    if not flow.empty:
        st.plotly_chart(px.line(flow,x="Month",y="Amount",color="Direction",markers=True,
            title="Monthly credit and debit trends",labels={"Amount":"Value (₹)"}),use_container_width=True)
    a,b = st.columns(2)
    with a:
        tx_type = successful.groupby("Transaction_Type",as_index=False).Amount.sum()
        st.plotly_chart(px.pie(tx_type,names="Transaction_Type",values="Amount",hole=.48,
            title="Transaction value by type"),use_container_width=True)
    with b:
        channel = view.groupby("Channel",as_index=False).size().rename(columns={"size":"Count"})
        st.plotly_chart(px.bar(channel,x="Channel",y="Count",text_auto=True,
            title="Transactions by channel"),use_container_width=True)

with transactions:
    a,b = st.columns(2)
    with a:
        direction = successful.groupby("Direction",as_index=False).Amount.sum()
        st.plotly_chart(px.bar(direction,x="Direction",y="Amount",color="Direction",
            title="Credit vs debit value",labels={"Amount":"Value (₹)"}),use_container_width=True)
    with b:
        status = view.groupby("Status",as_index=False).size().rename(columns={"size":"Count"})
        st.plotly_chart(px.pie(status,names="Status",values="Count",hole=.45,
            title="Transaction status"),use_container_width=True)
    st.metric("Average successful transaction",money(avg_txn))
    daily = successful.groupby(successful.Date.dt.date,as_index=False).Amount.sum()
    daily.columns=["Date","Transaction value"]
    st.plotly_chart(px.area(daily,x="Date",y="Transaction value",
        title="Daily successful transaction value"),use_container_width=True)

with customers:
    a,b = st.columns(2)
    a.metric("Unique customers",f"{view.Customer_ID.nunique():,}")
    b.metric("Unique accounts",f"{view.Account_ID.nunique():,}")
    branch = successful.groupby("Branch",as_index=False).agg(
        Transaction_Value=("Amount","sum"), Transaction_Count=("Transaction_ID","count")
    ).sort_values("Transaction_Value",ascending=False)
    st.plotly_chart(px.bar(branch,x="Branch",y="Transaction_Value",
        title="Successful transaction value by branch",
        labels={"Transaction_Value":"Value (₹)"}),use_container_width=True)
    mix = view.groupby("Account_Type",as_index=False).size().rename(columns={"size":"Transactions"})
    st.plotly_chart(px.pie(mix,names="Account_Type",values="Transactions",hole=.45,
        title="Activity by account type"),use_container_width=True)
    st.dataframe(branch,use_container_width=True,hide_index=True)

with loans:
    if loan_file is None:
        st.info("Upload an optional loan portfolio file in the sidebar to view loan analytics.")
        st.markdown("Required loan field: `Loan_Amount`. Recommended fields: Loan_ID, Customer_ID, Loan_Type, Outstanding_Balance, Interest_Rate, Loan_Status and Disbursement_Date.")
    else:
        try:
            loan_data = prepare_loans(read_data(loan_file))
            a,b,c = st.columns(3)
            a.metric("Total loan amount",money(loan_data.Loan_Amount.sum()))
            b.metric("Outstanding balance",money(loan_data.Outstanding_Balance.sum()))
            c.metric("Loan accounts",f"{len(loan_data):,}")
            a,b = st.columns(2)
            with a:
                lt = loan_data.groupby("Loan_Type",as_index=False).Loan_Amount.sum()
                st.plotly_chart(px.bar(lt,x="Loan_Type",y="Loan_Amount",title="Loan amount by type"),use_container_width=True)
            with b:
                ls = loan_data.groupby("Loan_Status",as_index=False).size().rename(columns={"size":"Loans"})
                st.plotly_chart(px.pie(ls,names="Loan_Status",values="Loans",hole=.45,title="Loan status distribution"),use_container_width=True)
            st.metric("Average interest rate",f"{loan_data.Interest_Rate.mean():.2f}%")
            st.dataframe(loan_data,use_container_width=True,hide_index=True)
        except Exception as e:
            st.error(f"Could not load loan data: {e}")

with explorer:
    st.dataframe(view.sort_values("Date",ascending=False),use_container_width=True,hide_index=True)
    st.download_button("⬇️ Download filtered transactions as CSV",
        data=view.to_csv(index=False).encode("utf-8"),
        file_name="filtered_banking_transactions.csv",mime="text/csv")

st.divider()
st.caption("Educational analytics project. Use anonymised data and validate definitions before making financial or operational decisions.")
