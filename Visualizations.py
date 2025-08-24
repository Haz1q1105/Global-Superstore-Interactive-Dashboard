import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Global Superstore Dashboard", layout="wide")
st.title("Global Superstore Interactive Dashboard")
st.markdown("Analyzing sales and profits per categories and distinctions")

# loading dataset into the app
@st.cache_data
def load_data():
    df = pd.read_csv("Global_Data.csv",encoding="latin1")
    return df

df = load_data()


st.subheader("Raw Data Preview")
st.dataframe(df.head())

# -------------------------Performing Data Cleaning and Pre Processing----------------------------------- 

# Converting string columns into numerical representation 
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")

# Checking for any missing values 
missing = df.isnull().sum()
print(missing)

# Dropping rows with missing information 
df.dropna(subset=["Sales", "Profit", "Customer Name"], inplace=True)

# Verifying if there are any inconsistencies 
df["Region"] = df["Region"].str.strip()
df["Category"] = df["Category"].str.strip()
df["Sub-Category"] = df["Sub-Category"].str.strip()

# removing any duplicates 
df.drop_duplicates(inplace=True)

print(df["Sales"].describe())
print(df["Profit"].describe())

#------------------------------Creating Dashboards----------------------------

st.header("Key Performance Indicators")

# Total Sales
total_sales = df["Sales"].sum()

# Total Profit
total_profit = df["Profit"].sum()

# Top 5 Customers by Sales
top_customers = (
    df.groupby("Customer Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

# Display KPIs
col1, col2 = st.columns(2)
col1.metric("Total Sales", f"${total_sales:,.0f}")
col2.metric("Total Profit", f"${total_profit:,.0f}")

st.subheader("Top 5 Customers by Sales")
st.table(top_customers.reset_index())

#-------Dashboard for Sales and Profits----------------------------
st.header("Sales & Profit Dashboard")

# Making sidebar filters 
st.sidebar.header("Filters")

# 1) Filter for region 
region = st.sidebar.multiselect(
    "Select Region:",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)

# 2) Filter for Category 
category = st.sidebar.multiselect(
    "Select Category:",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)

# 3) Filter for sub-category

sub_category = st.sidebar.multiselect(
    "Select Sub-Category:",
    options=df["Sub-Category"].unique(),
    default=df["Sub-Category"].unique()
)

# -- filtering data -
filtered_df = df[
    (df["Region"].isin(region)) & (df["Category"].isin(category)) & (df["Sub-Category"].isin(sub_category))
]



# --- Determining sales and profits per category ---
st.subheader("Sales & Profit by Category")
category_sales = ( filtered_df.groupby("Category")[["Sales", "Profit"]].sum().reset_index())

fig_bar = px.bar(category_sales,x="Category",y=["Sales", "Profit"],barmode="group",title="Sales and Profit by Category",text_auto=True
)
st.plotly_chart(fig_bar, use_container_width=True)

# Scatter Plot 
st.subheader("Sales vs Profit")
fig_scatter = px.scatter(filtered_df,x="Sales",y="Profit",color="Category",size="Quantity" if "Quantity" in filtered_df.columns else None,hover_data=["Customer Name"],title="Sales vs Profit (by Category)"
)

# Chart using plotly
st.plotly_chart(fig_scatter, use_container_width=True)

#------------------------------------------------------------------------