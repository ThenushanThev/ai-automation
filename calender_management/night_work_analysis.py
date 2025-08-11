import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Page configuration
st.set_page_config(page_title="Night Work Analysis", layout="wide")

def main():
    st.title("Night Work Analysis")
    
    st.header("Night Work Analysis")
    
    st.markdown("""
    This feature helps you manage and analyze late night work to maintain a healthy work-life balance.
    """)
    
    # Sample night work data
    night_work_data = {
        "Week": ["Week 1", "Week 2", "Week 3", "Week 4"],
        "Night Hours": [2.5, 4.0, 1.5, 3.0],
        "Total Work Hours": [40, 42, 38, 45],
        "Percentage": ["6.25%", "9.52%", "3.95%", "6.67%"]
    }
    
    night_df = pd.DataFrame(night_work_data)
    st.subheader("Night Work History (Demo Data)")
    st.dataframe(night_df)
    
    # Line chart for trends
    st.subheader("Night Work Trend")
    chart_df = pd.DataFrame({
        'Week': night_work_data['Week'],
        'Hours': night_work_data['Night Hours']
    })
    chart_df = chart_df.set_index('Week')
    st.line_chart(chart_df)
    
    # Metrics
    st.subheader("Night Work Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Average Night Hours", "2.75", "-0.5 hrs")
    
    with col2:
        st.metric("Peak Week", "Week 2", "4.0 hrs")
    
    with col3:
        st.metric("Night Work %", "6.8%", "+1.2%")
    
    with col4:
        st.metric("Work-Life Balance", "Fair", "⚠️")
    
    # Detailed analysis
    st.subheader("Detailed Night Work Breakdown")
    
    # Sample detailed data
    detailed_data = {
        "Date": ["2025-07-21", "2025-07-22", "2025-07-24", "2025-07-26", "2025-07-28"],
        "Start Time": ["18:30", "19:00", "20:00", "18:00", "19:30"],
        "End Time": ["21:00", "22:30", "21:30", "20:30", "22:00"],
        "Duration (hours)": [2.5, 3.5, 1.5, 2.5, 2.5],
        "Task Type": ["Email catch-up", "Project work", "Documentation", "Client calls", "Planning"],
        "Urgency": ["Medium", "High", "Low", "High", "Medium"]
    }
    
    detailed_df = pd.DataFrame(detailed_data)
    st.dataframe(detailed_df)
    
    # Analysis and recommendations
    st.subheader("Analysis & Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Key Observations:**
        - Your night work seems to be fluctuating with a peak in Week 2
        - Overall trend is within acceptable limits (under 10% of total work time)
        - Most night work is project-related and client calls
        - Email catch-up could be moved to daytime hours
        """)
    
    with col2:
        st.markdown("""
        **Health Impact:**
        - 🟡 Moderate night work levels detected
        - 🔴 Consecutive late nights in Week 2
        - 🟢 Good recovery in Week 3
        - ⚠️ Trending upward in Week 4
        """)
    
    st.subheader("Recommendations")
    st.markdown("""
    **Immediate Actions:**
    
    1. **Time Management:**
       - Try to shift some of the Week 2 night work to daytime if possible
       - Schedule email catch-up during lunch breaks instead of evenings
       - Set a hard stop at 8 PM for non-urgent tasks
    
    2. **Work-Life Balance:**
       - Schedule recovery time after nights with extended work hours
       - Block 1-2 hours of personal time after 6 PM on weekdays
       - Consider "No Meeting Fridays" to catch up on work during the day
    
    3. **Process Improvements:**
       - Set up automated reminders to take breaks during night work sessions
       - Use time-blocking to be more efficient during day hours
       - Delegate or postpone non-critical tasks that cause overtime
    
    4. **Health Considerations:**
       - Maintain consistent sleep schedule even after late work
       - Take short breaks every hour during night work
       - Consider blue light filters after 7 PM
    """)
    
    # Action planner
    st.subheader("Night Work Action Planner")
    
    target_reduction = st.slider("Target reduction in night work hours per week", 0.0, 5.0, 1.0, 0.5)
    
    if st.button("Generate Action Plan"):
        st.success(f"Action plan generated to reduce night work by {target_reduction} hours per week!")
        
        action_plan = [
            f"Move {target_reduction/2:.1f} hours of email work to lunch breaks",
            f"Delegate {target_reduction/3:.1f} hours of documentation tasks",
            f"Schedule {target_reduction/4:.1f} hours of project work earlier in the day",
            "Set up 'Do Not Disturb' hours after 7 PM for non-urgent items"
        ]
        
        for i, action in enumerate(action_plan, 1):
            st.write(f"{i}. {action}")

if __name__ == "__main__":
    main()
