import streamlit as st
import pandas as pd
import plotly.express as px

df=pd.read_csv('data/flights_clean.csv')

st.set_page_config(page_title="Texas Flight Intelligence", layout="wide")

st.title("✈️ Texas Flight Intelligence")

st.write("Created by KB, Eddie, Henri, and Kennedy")

st.write("Explore flight delays, cancellations, and airline performance across Texas.")

st.sidebar.header("Flight Filters")

airport=st.sidebar.selectbox("Departure Airport", ["All"]+sorted(df['Origin'].unique()))

airline=st.sidebar.selectbox("Airline", ["All"]+sorted(df['AirlineName'].unique()))

if airport!="All":
    df=df[df['Origin']==airport]

if airline!="All":
    df=df[df['AirlineName']==airline]
  
completed=df[df['Cancelled']==0]
completed=completed[completed['Diverted']==0]

col1,col2,col3,col4=st.columns(4)

col1.metric("Total Flights",len(df))

col2.metric("Avg Delay (Min)",round(completed['ArrDelay'].mean(),1))

col3.metric("On-Time Rate (%)",round((1-completed['ArrDel15'].mean())*100,1))

col4.metric("Cancellation Rate (%)",round(df['Cancelled'].mean()*100,1))
airlines=completed.groupby('AirlineName').agg(
    mean_delay=("ArrDelay","mean")
).reset_index()

monthly=completed.groupby('YearMonth').agg(
    mean_delay=("ArrDelay","mean")
).reset_index()

left,right=st.columns(2)

fig1=px.bar(airlines,x="AirlineName",y="mean_delay",
            title="Average Arrival Delay by Airline")

fig2=px.line(monthly,x="YearMonth",y="mean_delay",
             title="Monthly Arrival Delay Trends",markers=True)

left.plotly_chart(fig1,width="stretch")
right.plotly_chart(fig2,width="stretch")
st.subheader("Airline Performance Summary")

summary=df.groupby('AirlineName').agg(
    flights=("AirlineName","size"),
    mean_delay=("ArrDelay","mean"),
    cancellations=("Cancelled","sum")
).reset_index()

st.dataframe(summary.round(2),width="stretch")
