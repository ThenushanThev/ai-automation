import streamlit as st
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(page_title="Meeting Scheduler", layout="wide")

def main():
    st.title("Meeting Scheduler")
    
    st.header("Meeting Scheduler")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Set Meeting Parameters")
        meeting_title = st.text_input("Meeting Title", "Project Discussion")
        meeting_duration = st.slider("Duration (minutes)", 15, 120, 30, step=15)
        meeting_date = st.date_input("Date", datetime.now() + timedelta(days=1))
        priority = st.selectbox("Priority", ["High", "Medium", "Low"])
        attendees = st.multiselect("Attendees", ["Thenushan", "Ajanthan", "Ranul", "Jeba", "Saskin"])
        
        # Additional meeting details
        st.subheader("Meeting Details")
        meeting_location = st.text_input("Location", "Conference Room A")
        meeting_description = st.text_area("Description", "Project status update and next steps discussion")
        meeting_type = st.selectbox("Meeting Type", ["Team Meeting", "Client Call", "Review", "Planning", "Training"])
    
    with col2:
        st.subheader("Suggested Times")
        st.info("Based on attendee availability, the following times are recommended:")
        
        # Generate some fake recommended times
        fake_times = [
            {"time": "9:00 AM - 9:30 AM", "score": 95, "conflicts": "None"},
            {"time": "11:00 AM - 11:30 AM", "score": 85, "conflicts": "Minor overlap with lunch"},
            {"time": "2:00 PM - 2:30 PM", "score": 75, "conflicts": "1 attendee busy"},
            {"time": "4:00 PM - 4:30 PM", "score": 65, "conflicts": "2 attendees busy"},
        ]
        
        for idx, slot in enumerate(fake_times):
            with st.expander(f"{idx+1}. {slot['time']} (Match Score: {slot['score']}%)"):
                st.write(f"**Conflicts:** {slot['conflicts']}")
                if st.button(f"Select Time Slot {idx+1}", key=f"select_{idx}"):
                    st.success(f"Time slot {slot['time']} selected!")
        
        st.subheader("Schedule Meeting")
        if st.button("Schedule Selected Time", type="primary"):
            st.success("Meeting scheduled successfully! (Demo - no actual scheduling occurs)")
            st.balloons()
            
            # Show meeting summary
            st.subheader("Meeting Summary")
            st.write(f"**Title:** {meeting_title}")
            st.write(f"**Date:** {meeting_date}")
            st.write(f"**Duration:** {meeting_duration} minutes")
            st.write(f"**Priority:** {priority}")
            st.write(f"**Attendees:** {', '.join(attendees) if attendees else 'None selected'}")
            st.write(f"**Location:** {meeting_location}")
            st.write(f"**Type:** {meeting_type}")

if __name__ == "__main__":
    main()
