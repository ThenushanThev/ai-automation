import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(page_title="Calendar Overview", layout="wide")

def main():
    st.title("Calendar Overview")
    
    st.header("Calendar Overview")
    
    # Create sample calendar data
    st.subheader("Your Schedule (Demo Data)")
    
    # Create a date range for the current week
    today = datetime.now()
    start_of_week = today - timedelta(days=today.weekday())
    dates = pd.date_range(start=start_of_week, periods=7, freq='D')
    
    # Create sample events
    sample_events = [
        {"title": "Team Meeting", "start": "9:00 AM", "end": "10:00 AM", "day": "Monday"},
        {"title": "Project Review", "start": "2:00 PM", "end": "3:30 PM", "day": "Monday"},
        {"title": "Client Call", "start": "11:00 AM", "end": "12:00 PM", "day": "Tuesday"},
        {"title": "Training Session", "start": "3:00 PM", "end": "5:00 PM", "day": "Wednesday"},
        {"title": "Planning Meeting", "start": "9:30 AM", "end": "11:00 AM", "day": "Thursday"},
        {"title": "Product Demo", "start": "1:00 PM", "end": "2:00 PM", "day": "Thursday"},
        {"title": "Weekly Report", "start": "10:00 AM", "end": "11:00 AM", "day": "Friday"}
    ]
    
    # Display events in a table
    df = pd.DataFrame(sample_events)
    st.dataframe(df)
    
    # Show a simple visualization
    st.subheader("Meeting Distribution by Day")
    day_counts = df['day'].value_counts().reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], fill_value=0)
    st.bar_chart(day_counts)
    
    # Calendar insights
    st.subheader("Calendar Insights")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Meetings", len(sample_events))
    
    with col2:
        st.metric("Busiest Day", "Thursday")
    
    with col3:
        st.metric("Free Days", "2 (Sat, Sun)")

if __name__ == "__main__":
    main()
