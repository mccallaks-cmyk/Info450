import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# add the file
file = Path(__file__).parent / "data/flights_clean.csv"
df = pd.read_csv(file)

# title
st.set_page_config(page_title="Texas Flight Intelligence", layout="wide")

st.title("✈️ Texas Flight Intelligence")
st.write("Created by KB, Eddie, Henri, and Kennedy")
st.write("Explore flight delays, cancellations, and airline performance across Texas.")

#  filters
st.sidebar.header("Flight Filters")

airport = st.sidebar.selectbox(
    "Departure Airport", ["All"] + sorted(df["Origin"].unique())
)

airline = st.sidebar.selectbox(
    "Airline", ["All"] + sorted(df["AirlineName"].unique())
)

# 
if airport != "All":
    df = df[df["Origin"] == airport]

if airline != "All":
    df = df[df["AirlineName"] == airline]

# Remove cancelled and diverted flights for delay calculations
completed = df[df["Cancelled"] == 0]
completed = completed[completed["Diverted"] == 0]

# summary stats
total_flights = len(df)
average_delay = completed["ArrDelay"].mean()
on_time_rate = (1 - completed["ArrDel15"].mean()) * 100
cancellation_rate = df["Cancelled"].mean() * 100

# summary stats
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Flights", f"{total_flights:,}")
col2.metric("Average Arrival Delay", f"{average_delay:.1f} min")
col3.metric("On-Time Rate", f"{on_time_rate:.1f}%")
col4.metric("Cancellation Rate", f"{cancellation_rate:.1f}%")

#  delay by airline
airlines = completed.groupby("AirlineName")["ArrDelay"].mean().reset_index()

airlines = airlines.sort_values("ArrDelay")

# delay by month
monthly = completed.groupby("YearMonth")["ArrDelay"].mean().reset_index()

#  bar chart
fig1 = px.bar(
    airlines,
    x="ArrDelay",
    y="AirlineName",
    orientation="h",
    title="Average Arrival Delay by Airline",
    labels={
        "ArrDelay": "Average Arrival Delay (Minutes)",
        "AirlineName": "Airline"
    }
)
fig1.update_traces(width=0.4)

#  line chart
fig2 = px.line(
    monthly,
    x="YearMonth",
    y="ArrDelay",
    title="Monthly Arrival Delay Trends",
    markers=True,
    labels={
        "YearMonth": "Month",
        "ArrDelay": "Average Arrival Delay (Minutes)"
    }
)


left, right = st.columns(2)

left.plotly_chart(fig1, width="stretch")
right.plotly_chart(fig2, width="stretch")

st.subheader("Airline Performance Summary")

summary = df.groupby("AirlineName").agg(
    flights=("AirlineName", "size"),
    mean_delay=("ArrDelay", "mean"),
    cancellations=("Cancelled", "sum")
).reset_index()


summary.columns = [
    "Airline",
    "Total Flights",
    "Average Delay (Minutes)",
    "Total Cancellations"
]

# Display  table
st.dataframe(
    summary.round(2),
    width="stretch",
    hide_index=True
)
