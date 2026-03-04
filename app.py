import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(
    page_title="Customer Retention & Churn Dashboard",
    layout="wide"
)

st.title("📊 Customer Retention & Churn Analysis")
st.markdown("Interactive dashboard for SaaS customer churn and retention insights")

# -------------------------------
# Load Data
# -------------------------------
@st.cache_data
def load_data():
    return pd.read_excel("Telco_customer_churn.xlsx")

df = load_data()

# -------------------------------
# Sidebar Filters
# -------------------------------
st.sidebar.header("🔍 Filters")

contract_filter = st.sidebar.multiselect(
    "Select Contract Type",
    options=df['Contract'].unique(),
    default=df['Contract'].unique()
)

country_filter = st.sidebar.multiselect(
    "Select Country",
    options=df['Country'].unique(),
    default=df['Country'].unique()
)

filtered_df = df[
    (df['Contract'].isin(contract_filter)) &
    (df['Country'].isin(country_filter))
]

# -------------------------------
# KPI Section
# -------------------------------
total_customers = filtered_df['CustomerID'].nunique()
churn_rate = filtered_df['Churn Value'].mean() * 100
retention_rate = 100 - churn_rate
avg_tenure = filtered_df['Tenure Months'].mean()
avg_churn_score = filtered_df['Churn Score'].mean()

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Customers", f"{total_customers}")
col2.metric("Churn Rate", f"{churn_rate:.2f}%")
col3.metric("Retention Rate", f"{retention_rate:.2f}%")
col4.metric("Avg Tenure (Months)", f"{avg_tenure:.1f}")
col5.metric("Avg Churn Score", f"{avg_churn_score:.1f}")

st.markdown("---")

# -------------------------------
# Churn by Contract
# -------------------------------
st.subheader("📉 Churn Rate by Contract Type")

fig_contract = px.bar(
    filtered_df.groupby('Contract', as_index=False)['Churn Value'].mean(),
    x='Contract',
    y='Churn Value',
    labels={'Churn Value': 'Churn Rate'},
    title="Churn Rate by Contract Type"
)
st.plotly_chart(fig_contract, use_container_width=True)

# -------------------------------
# Tenure Group Analysis
# -------------------------------
filtered_df['Tenure Group'] = pd.cut(
    filtered_df['Tenure Months'],
    bins=[0, 12, 24, 48, 72],
    labels=['0–1 year', '1–2 years', '2–4 years', '4+ years']
)

st.subheader("⏳ Churn Rate by Tenure Group")

fig_tenure = px.bar(
    filtered_df.groupby('Tenure Group', as_index=False)['Churn Value'].mean(),
    x='Tenure Group',
    y='Churn Value',
    labels={'Churn Value': 'Churn Rate'},
    title="Churn Rate by Customer Tenure"
)
st.plotly_chart(fig_tenure, use_container_width=True)

# -------------------------------
# Churn Score Distribution
# -------------------------------
st.subheader("⚠️ Churn Score Distribution")

fig_score = px.histogram(
    filtered_df,
    x='Churn Score',
    nbins=20,
    title="Distribution of Churn Score"
)
st.plotly_chart(fig_score, use_container_width=True)

# -------------------------------
# Churn Score vs Churn Outcome
# -------------------------------
st.subheader("📊 Churn Score vs Churn Outcome")

fig_score_label = px.box(
    filtered_df,
    x='Churn Label',
    y='Churn Score',
    title="Churn Score vs Actual Churn"
)
st.plotly_chart(fig_score_label, use_container_width=True)

# -------------------------------
# Top Churn Reasons
# -------------------------------
st.subheader("❗ Top Reasons for Customer Churn")

churn_reasons = (
    filtered_df[filtered_df['Churn Value'] == 1]['Churn Reason']
    .value_counts()
    .head(10)
    .reset_index()
)

churn_reasons.columns = ['Churn Reason', 'Count']

fig_reason = px.bar(
    churn_reasons,
    x='Churn Reason',
    y='Count',
    title="Top 10 Churn Reasons"
)
st.plotly_chart(fig_reason, use_container_width=True)

# -------------------------------
# High Risk Customers
# -------------------------------
st.subheader("🚨 High-Risk Customers (Churn Score > 70)")

high_risk = filtered_df[filtered_df['Churn Score'] > 70]
st.dataframe(
    high_risk[['CustomerID', 'Contract', 'Monthly Charges', 'Churn Score']]
)