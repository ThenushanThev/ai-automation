import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

# Page configuration
st.set_page_config(page_title="Workload Balancer", layout="wide")

def main():
    st.title("Workload Balancer")
    
    st.header("Workload Balancer")
    
    # Display fake workload data
    st.subheader("Current Workload")
    
    workload_data = {
        "Day": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "Meetings (hours)": [3.5, 2.0, 4.0, 1.5, 3.0, 1.0, 0.0],
        "Focus Work (hours)": [2.0, 4.0, 2.5, 5.0, 3.0, 2.0, 0.0],
        "Total (hours)": [5.5, 6.0, 6.5, 6.5, 6.0, 3.0, 0.0]
    }
    
    workload_df = pd.DataFrame(workload_data)
    st.dataframe(workload_df)
    
    # Chart
    st.subheader("Workload Distribution")
    chart_data = pd.melt(workload_df, id_vars=['Day'], value_vars=['Meetings (hours)', 'Focus Work (hours)'])
    chart_df = pd.DataFrame({
        'Day': chart_data['Day'],
        'Hours': chart_data['value'],
        'Category': chart_data['variable']
    })
    
    # Create a pivot table for the stacked bar chart
    pivot_df = chart_df.pivot(index='Day', columns='Category', values='Hours')
    st.bar_chart(pivot_df)
    
    # Workload analysis
    st.subheader("Workload Analysis")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Peak Day", "Wednesday", "6.5 hours")
    
    with col2:
        st.metric("Average Daily Load", "4.4 hours")
    
    with col3:
        st.metric("Workload Balance", "Good", "Within limits")
    
    # Recommendations
    st.subheader("Workload Balancing Recommendations")
    st.markdown("""
    Based on your current schedule, here are some recommendations:
    
    1. **Move non-essential meetings** from Wednesday to Tuesday to balance workload
    2. **Block focus time** on Monday and Friday to ensure productivity
    3. **Delegate** at least 2 hours of tasks from Wednesday to create more balance
    4. **Consider working on Saturday** for light tasks to reduce weekday pressure
    
    ### Action Items:
    - Reschedule 1-2 meetings from Wednesday
    - Block 2-hour focus time on Tuesday morning
    - Set up delegation meeting for Wednesday tasks
    """)
    
    # Weekly trend
    st.subheader("Weekly Workload Trend")
    trend_data = pd.DataFrame({
        'Week': ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
        'Average Hours': [5.2, 4.8, 4.4, 4.6]
    })
    st.line_chart(trend_data.set_index('Week'))

if __name__ == "__main__":
    main()