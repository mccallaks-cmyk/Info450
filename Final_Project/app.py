import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

#clean data file load
file = Path(__file__).parent / "data/flights_clean.csv"
df = pd.read_csv(file)

# dashboard title
st.set_page_config(page_title="Texas Flight Intelligence", layout="wide")

st.title("✈️ Texas Flight Intelligence")
st.write("Created by KB, Eddie, Henri, and Kennedy")
st.write("Explore flight delays, cancellations, and airline performance across Texas.")

# filter between airports and stuff
st.sidebar.header("Flight Filters")

airport = st.sidebar.selectbox(
    "Departure Airport", ["All"] + sorted(df["Origin"].unique())
)

airline = st.sidebar.selectbox(
    "Airline", ["All"] + sorted(df["AirlineName"].unique())
)

# another filter
if airport != "All":
    df = df[df["Origin"] == airport]

if airline != "All":
    df = df[df["AirlineName"] == airline]

#canceled flight removal
completed = df[df["Cancelled"] == 0]
completed = completed[completed["Diverted"] == 0]

#  summary statistics
total_flights = len(df)
average_delay = completed["ArrDelay"].mean()
on_time_rate = (1 - completed["ArrDel15"].mean()) * 100
cancellation_rate = df["Cancelled"].mean() * 100


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Flights", total_flights)
col2.metric("Avg Delay (Min)", round(average_delay, 1))
col3.metric("On-Time Rate (%)", round(on_time_rate, 1))
col4.metric("Cancellation Rate (%)", round(cancellation_rate, 1))

# average delay by airline
airlines = completed.groupby("AirlineName")["ArrDelay"].mean().reset_index()

# average delay by month
monthly = completed.groupby("YearMonth")["ArrDelay"].mean().reset_index()

# bar chart
fig1 = px.bar(
    airlines,
    x="AirlineName",
    y="ArrDelay",
    title="Average Arrival Delay by Airline"
)

# line chart
fig2 = px.line(
    monthly,
    x="YearMonth",
    y="ArrDelay",
    title="Monthly Arrival Delay Trends",
    markers=True
)

#  charts side by side
left, right = st.columns(2)

left.plotly_chart(fig1, width="stretch")
right.plotly_chart(fig2, width="stretch")

# summary table
st.subheader("Airline Performance Summary")

summary = df.groupby("AirlineName").agg(
    flights=("AirlineName", "size"),
    mean_delay=("ArrDelay", "mean"),
    cancellations=("Cancelled", "sum")
).reset_index()

#  summary table
st.dataframe(summary.round(2), width="stretch")
