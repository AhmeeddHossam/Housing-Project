import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

# Load Data
df = pd.read_csv("hotels.csv")
df = df.dropna()

# Convert to datetime
df['reservation_status_date'] = pd.to_datetime(df['reservation_status_date'])

# Sidebar
st.sidebar.header("🏨 Hotel Booking Dashboard")
st.sidebar.image("download.jpeg")
st.sidebar.write("Visual insights into hotel booking patterns.")

# Sidebar Date Filter with Reset Option
min_date = df['reservation_status_date'].min()
max_date = df['reservation_status_date'].max()

start_date, end_date = st.sidebar.date_input(
    "Select Date Range", [min_date, max_date],
    min_value=min_date, max_value=max_date
)

# Checkbox to reset dates
reset_dates = st.sidebar.checkbox("Reset to full date range")

if reset_dates:
    start_date, end_date = min_date, max_date

# Apply date filter
df = df[(df['reservation_status_date'] >= pd.to_datetime(start_date)) &
        (df['reservation_status_date'] <= pd.to_datetime(end_date))]

# Sidebar Category Filter
cat_filter = st.sidebar.selectbox(
    "Filter by Category", ["hotel", "market_segment", "customer_type", "reserved_room_type", None]
)

# KPIs
special_req_pct = (df[df['total_of_special_requests'] > 0].shape[0] / len(df)) * 100

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("💰 Avg. ADR", f"${round(df['adr'].mean(), 2)}")
kpi2.metric("📦 Total Bookings", f"{df.shape[0]:,}")
kpi3.metric("❌ Canceled %", f"{round((df['is_canceled'].mean()) * 100, 1)}%")
kpi4.metric("📨 Special Requests", f"{special_req_pct:.1f}%")

# Space
st.markdown("<br>", unsafe_allow_html=True)

# Histogram - ADR Distribution
st.subheader("ADR Distribution")
fig_hist = px.histogram(df, x="adr", nbins=20, title="Average Daily Rate (ADR) Distribution")
st.plotly_chart(fig_hist, use_container_width=True)

# Space
st.markdown("<br>", unsafe_allow_html=True)

# Scatter Plot - Lead Time vs ADR
st.subheader("Lead Time vs ADR")
fig_scatter = px.scatter(
    df,
    x="lead_time",
    y="adr",
    color=cat_filter,
    size="adr",
    title="Lead Time vs Average Daily Rate (ADR)",
)
st.plotly_chart(fig_scatter, use_container_width=True)

# Space
st.markdown("<br>", unsafe_allow_html=True)

# Bar and Pie Charts
col1, _, col2 = st.columns([4, 0.5, 3])

with col1:
    st.text("📊 ADR by Hotel Type")
    adr_by_hotel = df.groupby("hotel")["adr"].mean().reset_index()
    fig_bar1 = px.bar(adr_by_hotel, x="hotel", y="adr", color="hotel", title="Avg ADR by Hotel Type")
    st.plotly_chart(fig_bar1, use_container_width=True)

with col2:
    st.text("🧍 Distribution of Customer Type")
    cust_counts = df["customer_type"].value_counts().reset_index()
    cust_counts.columns = ["Customer Type", "Count"]
    fig_pie = px.pie(cust_counts, names="Customer Type", values="Count", title="Customer Type Share")
    st.plotly_chart(fig_pie, use_container_width=True)

# Space
st.markdown("<br>", unsafe_allow_html=True)

# Heatmap
num_cols = [
    "lead_time",
    "adr",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "total_of_special_requests",
]
df_num = df[num_cols]

st.text("📈 Correlation Heatmap")
fig_heat, ax = plt.subplots(figsize=(10, 6))
sns.heatmap(df_num.corr(), annot=True, cmap="YlGnBu", fmt=".2f", ax=ax)
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")
st.pyplot(fig_heat)

# Space
st.markdown("<br>", unsafe_allow_html=True)

# Box Plot - ADR by Customer Type
st.subheader("ADR by Customer Type")
fig_box = px.box(df, x="customer_type", y="adr", color="customer_type", title="ADR by Customer Segments")
st.plotly_chart(fig_box, use_container_width=True)

# Space
st.markdown("<br>", unsafe_allow_html=True)

# Cancellation Rate Charts

st.subheader("Cancellation Insights")

# Bar Chart: Cancellation Rate by Hotel Type
st.markdown("**Cancellation Rate by Hotel Type**")
cancel_by_hotel = df.groupby("hotel")["is_canceled"].mean().reset_index()
cancel_by_hotel["Cancellation Rate (%)"] = cancel_by_hotel["is_canceled"] * 100
fig_cancel_bar = px.bar(cancel_by_hotel, x="hotel", y="Cancellation Rate (%)", color="hotel", title="Cancellation Rate by Hotel Type")
st.plotly_chart(fig_cancel_bar, use_container_width=True)

# Space
st.markdown("<br>", unsafe_allow_html=True)

# Line Chart: Monthly Cancellation Trend
st.markdown("**Monthly Cancellation Trend**")
df["Month"] = df["reservation_status_date"].dt.to_period("M").astype(str)
monthly_cancel = df.groupby("Month")["is_canceled"].mean().reset_index()
monthly_cancel["Cancellation Rate (%)"] = monthly_cancel["is_canceled"] * 100
fig_cancel_line = px.line(monthly_cancel, x="Month", y="Cancellation Rate (%)", markers=True, title="Cancellation Trend Over Time")
fig_cancel_line.update_xaxes(tickangle=45)
st.plotly_chart(fig_cancel_line, use_container_width=True)

# Space
st.markdown("<br>", unsafe_allow_html=True)

# Pie Chart: Overall Cancellation Distribution
st.markdown("**Overall Cancellation Rate**")
cancel_dist = df["is_canceled"].value_counts().reset_index()
cancel_dist.columns = ["Canceled", "Count"]
cancel_dist["Canceled"] = cancel_dist["Canceled"].map({0: "Not Canceled", 1: "Canceled"})
fig_cancel_pie = px.pie(cancel_dist, names="Canceled", values="Count", title="Cancellation Distribution")
st.plotly_chart(fig_cancel_pie, use_container_width=True)
