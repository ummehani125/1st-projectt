import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Delivery Dashboard", page_icon="🚚", layout="wide")
st.title("🚚 Delivery & Orders Dashboard")

CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fd.csv")


@st.cache_data
def load_data():
    df = pd.read_csv(CSV_PATH)

    # Clean text columns
    df["City"] = df["City"].astype(str).str.strip().str.title()
    df["Time_Slot"] = df["Time_Slot"].astype(str).str.strip().str.title()
    df["Status"] = df["Status"].astype(str).str.strip().str.title()

    # Remove duplicates
    df = df.drop_duplicates().reset_index(drop=True)

    # Fix numeric columns and fill missing values
    df["Delivery_Min"] = pd.to_numeric(df["Delivery_Min"], errors="coerce")
    df["Order_Amount"] = pd.to_numeric(df["Order_Amount"], errors="coerce")
    df["Delivery_Min"] = df["Delivery_Min"].fillna(df["Delivery_Min"].median())
    df["Order_Amount"] = df["Order_Amount"].fillna(df["Order_Amount"].median())
    return df


try:
    df = load_data()

    # Sidebar filters
    st.sidebar.header("Filters")
    cities = sorted(df["City"].unique())
    statuses = sorted(df["Status"].unique())
    slots = sorted(df["Time_Slot"].unique())

    selected_city = st.sidebar.multiselect("City", cities, default=cities)
    selected_status = st.sidebar.multiselect("Status", statuses, default=statuses)
    selected_slot = st.sidebar.multiselect("Time Slot", slots, default=slots)

    filtered_df = df[
        df["City"].isin(selected_city)
        & df["Status"].isin(selected_status)
        & df["Time_Slot"].isin(selected_slot)
    ]

    if filtered_df.empty:
        st.warning("No data for the selected filters.")
        st.stop()

    # Metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Orders", len(filtered_df))
    c2.metric("Avg Delivery (Min)", f"{filtered_df['Delivery_Min'].mean():.2f}")
    c3.metric("Total Order Amount", f"Rs. {filtered_df['Order_Amount'].sum():,.0f}")
    delivered_pct = (filtered_df["Status"] == "Delivered").mean() * 100
    c4.metric("Delivered %", f"{delivered_pct:.1f}%")

    st.subheader("Visualizations")
    col1, col2 = st.columns(2)

    with col1:
        st.write("### Avg Delivery Time by City")
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.barplot(data=filtered_df, x="City", y="Delivery_Min", hue="City",
                    palette="Set2", errorbar=None, legend=False, ax=ax)
        ax.set_xlabel("City")
        ax.set_ylabel("Delivery Minutes")
        st.pyplot(fig)

    with col2:
        st.write("### Delivery Time vs Order Amount")
        fig2, ax2 = plt.subplots(figsize=(8, 5))
        sns.scatterplot(data=filtered_df, x="Order_Amount", y="Delivery_Min",
                        hue="Status", palette="Set1", ax=ax2)
        ax2.set_xlabel("Order Amount")
        ax2.set_ylabel("Delivery Minutes")
        ax2.grid(True, linestyle="--", alpha=0.5)
        st.pyplot(fig2)

    col3, col4 = st.columns(2)

    with col3:
        st.write("### Total Order Amount by City")
        fig3, ax3 = plt.subplots(figsize=(8, 5))
        sns.barplot(data=filtered_df, x="City", y="Order_Amount", hue="City",
                    estimator=sum, palette="Set1", errorbar=None, legend=False, ax=ax3)
        ax3.set_xlabel("City")
        ax3.set_ylabel("Total Order Amount")
        st.pyplot(fig3)

    with col4:
        st.write("### Orders by Time Slot")
        fig4, ax4 = plt.subplots(figsize=(8, 5))
        sns.countplot(data=filtered_df, x="Time_Slot", hue="Status",
                      palette="Set2", ax=ax4)
        ax4.set_xlabel("Time Slot")
        ax4.set_ylabel("Orders")
        st.pyplot(fig4)

    st.subheader("Cleaned Data")
    st.dataframe(filtered_df)

except FileNotFoundError:
    st.error("fd.csv not found. Keep fd.csv in the same folder as app.py.")
except Exception as e:
    st.error(f"Error: {e}")
