
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales Analytics Dashboard")
st.write("Analyze sales, profit, products and regions.")

# Sample dataset
def sample_data():
    return pd.DataFrame({
        "Date": pd.date_range("2026-01-01", periods=12, freq="MS"),
        "Product": [
            "Laptop", "Mobile", "Tablet", "Laptop",
            "Mobile", "Tablet", "Laptop", "Mobile",
            "Tablet", "Laptop", "Mobile", "Tablet"
        ],
        "Category": [
            "Electronics", "Electronics", "Electronics",
            "Electronics", "Electronics", "Electronics",
            "Electronics", "Electronics", "Electronics",
            "Electronics", "Electronics", "Electronics"
        ],
        "Region": [
            "North", "South", "East", "West",
            "North", "South", "East", "West",
            "North", "South", "East", "West"
        ],
        "Sales": [
            45000, 32000, 25000, 52000,
            38000, 29000, 61000, 42000,
            35000, 58000, 47000, 33000
        ],
        "Profit": [
            9000, 6500, 5000, 11000,
            8000, 5500, 13000, 8500,
            7000, 12000, 9500, 6000
        ],
        "Quantity": [12, 15, 10, 14, 18, 11, 20, 16, 13, 17, 19, 12]
    })


uploaded_file = st.sidebar.file_uploader(
    "Upload your Sales CSV file",
    type=["csv"]
)

if uploaded_file:
    df = pd.read_csv(uploaded_file)
else:
    df = sample_data()
    st.info("Showing sample sales data. Upload your own CSV to analyze it.")

required = [
    "Date", "Product", "Category",
    "Region", "Sales", "Profit", "Quantity"
]

if not all(col in df.columns for col in required):
    st.error("CSV must contain: " + ", ".join(required))
    st.stop()

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

for col in ["Sales", "Profit", "Quantity"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=required)

if df.empty:
    st.error("No valid sales records found.")
    st.stop()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=list(df["Region"].unique())
)

products = st.sidebar.multiselect(
    "Select Product",
    df["Product"].unique(),
    default=list(df["Product"].unique())
)

filtered = df[
    df["Region"].isin(regions) &
    df["Product"].isin(products)
]

if filtered.empty:
    st.warning("No records match your filters.")
    st.stop()

# KPI metrics
total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
total_quantity = filtered["Quantity"].sum()
average_sales = filtered["Sales"].mean()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Sales", f"₹{total_sales:,.0f}")
c2.metric("Total Profit", f"₹{total_profit:,.0f}")
c3.metric("Total Quantity", f"{total_quantity:,.0f}")
c4.metric("Average Sales", f"₹{average_sales:,.0f}")

st.divider()

# Sales charts
left, right = st.columns(2)

with left:
    st.subheader("Sales by Product")
    product_sales = filtered.groupby(
        "Product", as_index=False
    )["Sales"].sum()

    fig1 = px.bar(
        product_sales,
        x="Product",
        y="Sales",
        color="Product",
        title="Product-wise Sales"
    )
    st.plotly_chart(fig1, use_container_width=True)

with right:
    st.subheader("Sales by Region")
    region_sales = filtered.groupby(
        "Region", as_index=False
    )["Sales"].sum()

    fig2 = px.pie(
        region_sales,
        names="Region",
        values="Sales",
        title="Regional Sales Distribution"
    )
    st.plotly_chart(fig2, use_container_width=True)

# Monthly sales trend
st.subheader("Monthly Sales Trend")

monthly = (
    filtered.dropna(subset=["Date"])
    .groupby(pd.Grouper(key="Date", freq="MS"))["Sales"]
    .sum()
    .reset_index()
)

fig3 = px.line(
    monthly,
    x="Date",
    y="Sales",
    markers=True,
    title="Monthly Sales Performance"
)

st.plotly_chart(fig3, use_container_width=True)

# Data table
st.subheader("Sales Records")
st.dataframe(filtered, use_container_width=True)

# Download report
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Sales Report",
    data=csv,
    file_name="sales_report.csv",
    mime="text/csv"
)

st.success("Sales Dashboard loaded successfully!")
