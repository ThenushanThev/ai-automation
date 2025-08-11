import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, time
import numpy as np
from .authentication import check_authentication, get_events, create_event, get_calendar_list
from .view_calendar import parse_datetime, calculate_duration

def show_smart_scheduling():
    st.header("🤖 AI-Powered Smart Meeting Scheduling")
    
    if not check_authentication():
        st.error("❌ Please set up Google Calendar authentication first.")
        st.info("👉 Go to 'Setup Calendar Authentication' in the sidebar.")
        return
    
    # Meeting details form
    st.subheader("📝 Meeting Details")
    
    with st.form("meeting_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            meeting_title = st.text_input("Meeting Title", placeholder="e.g., Project Review")
            duration = st.selectbox("Duration", ["30 min", "45 min", "1 hour", "1.5 hours", "2 hours", "Custom"])
            if duration == "Custom":
                custom_duration = st.number_input("Duration (minutes)", min_value=15, max_value=480, value=60)
                duration_minutes = custom_duration
            else:
                duration_map = {"30 min": 30, "45 min": 45, "1 hour": 60, "1.5 hours": 90, "2 hours": 120}
                duration_minutes = duration_map[duration]
        
        with col2:
            meeting_type = st.selectbox("Meeting Type", [
                "General Meeting", "1:1", "Team Meeting", "Review", "Planning", 
                "Training", "Interview", "Client Meeting", "Brainstorming"
            ])
            priority = st.selectbox("Priority", ["High", "Medium", "Low"])
        
        # Attendees
        attendees_input = st.text_area(
            "Attendees (one email per line)", 
            placeholder="john@example.com\njane@example.com",
            help="Enter attendee email addresses, one per line"
        )
        
        # Scheduling preferences
        st.subheader("⚙️ Scheduling Preferences")
        
        col1, col2 = st.columns(2)
        with col1:
            preferred_days = st.multiselect(
                "Preferred Days", 
                ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                default=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
            )
        
        with col2:
            time_preferences = st.selectbox(
                "Time Preference",
                ["Morning (9 AM - 12 PM)", "Afternoon (1 PM - 5 PM)", "Any time", "Custom range"]
            )
        
        if time_preferences == "Custom range":
            col3, col4 = st.columns(2)
            with col3:
                start_time = st.time_input("Earliest time", value=time(9, 0))
            with col4:
                end_time = st.time_input("Latest time", value=time(17, 0))
        
        # Date range
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Earliest date", value=datetime.now().date())
        with col2:
            end_date = st.date_input("Latest date", value=(datetime.now() + timedelta(days=14)).date())
        
        # Advanced options
        with st.expander("🔧 Advanced Options"):
            avoid_lunch = st.checkbox("Avoid lunch time (12-1 PM)", value=True)
            buffer_time = st.selectbox("Buffer time between meetings", ["None", "15 min", "30 min", "45 min"], index=1)
            consider_workload = st.checkbox("Consider current workload", value=True)
            avoid_conflicts = st.checkbox("Avoid scheduling conflicts", value=True)
        
        submitted = st.form_submit_button("🔍 Find Optimal Times", type="primary")
    
    if submitted and meeting_title:
        # Get calendar data
        calendars = get_calendar_list()
        if not calendars:
            st.error("No calendars found.")
            return
        
        # Use primary calendar
        calendar_id = calendars[0][0]
        
        # Find optimal meeting times
        with st.spinner("🤖 AI is analyzing your calendar and finding optimal times..."):
            optimal_times = find_optimal_meeting_times(
                calendar_id, duration_minutes, preferred_days, time_preferences,
                start_date, end_date, avoid_lunch, buffer_time, consider_workload
            )
        
        if optimal_times:
            display_time_suggestions(optimal_times, meeting_title, duration_minutes, attendees_input, calendar_id)
        else:
            st.warning("No suitable times found. Try adjusting your preferences.")

def find_optimal_meeting_times(calendar_id, duration_minutes, preferred_days, time_preferences, 
                              start_date, end_date, avoid_lunch, buffer_time, consider_workload):
    """Find optimal meeting times using AI analysis"""
    
    # Get existing events
    time_min = datetime.combine(start_date, datetime.min.time()).isoformat() + 'Z'
    time_max = datetime.combine(end_date, datetime.max.time()).isoformat() + 'Z'
    events = get_events(calendar_id, time_min, time_max, max_results=1000)
    
    # Create busy time slots
    busy_slots = []
    for event in events:
        start = parse_datetime(event.get('start', {}))
        end = parse_datetime(event.get('end', {}))
        if start and end:
            busy_slots.append((start, end))
    
    # Generate time slots
    potential_slots = generate_time_slots(
        start_date, end_date, duration_minutes, preferred_days, time_preferences, avoid_lunch
    )
    
    # Filter available slots
    available_slots = []
    buffer_minutes = {"None": 0, "15 min": 15, "30 min": 30, "45 min": 45}.get(buffer_time, 15)
    
    for slot_start, slot_end in potential_slots:
        if is_slot_available(slot_start, slot_end, busy_slots, buffer_minutes):
            score = calculate_slot_score(slot_start, slot_end, events, consider_workload)
            available_slots.append({
                'start': slot_start,
                'end': slot_end,
                'score': score,
                'day': slot_start.strftime('%A'),
                'date': slot_start.date(),
                'time_range': f"{slot_start.strftime('%H:%M')} - {slot_end.strftime('%H:%M')}"
            })
    
    # Sort by score and return top options
    available_slots.sort(key=lambda x: x['score'], reverse=True)
    return available_slots[:10]

def generate_time_slots(start_date, end_date, duration_minutes, preferred_days, time_preferences, avoid_lunch):
    """Generate potential time slots"""
    slots = []
    current_date = start_date
    
    # Define time ranges based on preferences
    if time_preferences == "Morning (9 AM - 12 PM)":
        start_hour, end_hour = 9, 12
    elif time_preferences == "Afternoon (1 PM - 5 PM)":
        start_hour, end_hour = 13, 17
    else:  # Any time or custom
        start_hour, end_hour = 9, 17
    
    while current_date <= end_date:
        day_name = current_date.strftime('%A')
        
        if day_name in preferred_days:
            # Generate slots for this day
            current_hour = start_hour
            
            while current_hour < end_hour:
                slot_start = datetime.combine(current_date, time(current_hour, 0))
                slot_end = slot_start + timedelta(minutes=duration_minutes)
                
                # Check if slot ends within working hours
                if slot_end.time() <= time(end_hour, 0):
                    # Avoid lunch time if requested
                    if avoid_lunch and not (12 <= current_hour < 13):
                        slots.append((slot_start, slot_end))
                    elif not avoid_lunch:
                        slots.append((slot_start, slot_end))
                
                current_hour += 0.5  # 30-minute increments
        
        current_date += timedelta(days=1)
    
    return slots

def is_slot_available(slot_start, slot_end, busy_slots, buffer_minutes):
    """Check if a time slot is available"""
    buffer_delta = timedelta(minutes=buffer_minutes)
    
    for busy_start, busy_end in busy_slots:
        # Remove timezone info for comparison
        if busy_start.tzinfo:
            busy_start = busy_start.replace(tzinfo=None)
        if busy_end.tzinfo:
            busy_end = busy_end.replace(tzinfo=None)
        
        # Check for conflicts with buffer
        if (slot_start < busy_end + buffer_delta and 
            slot_end > busy_start - buffer_delta):
            return False
    
    return True

def calculate_slot_score(slot_start, slot_end, events, consider_workload):
    """Calculate a score for a time slot based on various factors"""
    score = 100
    
    # Time of day preferences (higher score for optimal times)
    hour = slot_start.hour
    if 10 <= hour <= 11 or 14 <= hour <= 15:  # Peak productivity hours
        score += 20
    elif 9 <= hour <= 10 or 15 <= hour <= 16:  # Good hours
        score += 10
    elif hour < 9 or hour > 17:  # Outside normal hours
        score -= 30
    
    # Day of week preferences
    day = slot_start.weekday()
    if day in [1, 2, 3]:  # Tuesday, Wednesday, Thursday
        score += 15
    elif day in [0, 4]:  # Monday, Friday
        score += 5
    else:  # Weekend
        score -= 20
    
    # Workload consideration
    if consider_workload:
        # Check meeting density for that day
        day_events = [e for e in events if parse_datetime(e.get('start', {})) and 
                     parse_datetime(e.get('start', {})).date() == slot_start.date()]
        
        total_day_hours = sum(calculate_duration(
            parse_datetime(e.get('start', {})), 
            parse_datetime(e.get('end', {}))
        ) for e in day_events if parse_datetime(e.get('start', {})) and parse_datetime(e.get('end', {})))
        
        if total_day_hours > 6:  # Heavy meeting day
            score -= 25
        elif total_day_hours > 4:  # Moderate meeting day
            score -= 10
    
    return max(0, score)

def display_time_suggestions(optimal_times, meeting_title, duration_minutes, attendees_input, calendar_id):
    """Display optimal time suggestions with booking options"""
    st.subheader("🎯 Optimal Meeting Times")
    
    st.write(f"Found {len(optimal_times)} optimal time slots for your meeting:")
    
    for i, slot in enumerate(optimal_times[:5], 1):
        with st.expander(f"Option {i}: {slot['day']}, {slot['date']} at {slot['time_range']} (Score: {slot['score']})"):
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**📅 Date:** {slot['date'].strftime('%B %d, %Y')}")
                st.write(f"**⏰ Time:** {slot['time_range']}")
                st.write(f"**📊 Optimization Score:** {slot['score']}/120")
                st.write(f"**⏱️ Duration:** {duration_minutes} minutes")
                
                # Explain why this time is optimal
                explain_slot_score(slot)
            
            with col2:
                if st.button(f"📅 Book This Time", key=f"book_{i}"):
                    book_meeting(slot, meeting_title, duration_minutes, attendees_input, calendar_id)

def explain_slot_score(slot):
    """Explain why a time slot received its score"""
    explanations = []
    
    hour = slot['start'].hour
    if 10 <= hour <= 11 or 14 <= hour <= 15:
        explanations.append("✅ Peak productivity hours")
    elif 9 <= hour <= 10 or 15 <= hour <= 16:
        explanations.append("✅ Good meeting hours")
    elif hour < 9 or hour > 17:
        explanations.append("⚠️ Outside normal business hours")
    
    day = slot['start'].weekday()
    if day in [1, 2, 3]:
        explanations.append("✅ Mid-week optimal day")
    elif day in [0, 4]:
        explanations.append("✅ Good meeting day")
    
    if explanations:
        st.write("**Why this time is optimal:**")
        for explanation in explanations:
            st.write(f"• {explanation}")

def book_meeting(slot, meeting_title, duration_minutes, attendees_input, calendar_id):
    """Book the selected meeting time"""
    try:
        # Parse attendees
        attendees = []
        if attendees_input.strip():
            email_list = [email.strip() for email in attendees_input.split('\n') if email.strip()]
            attendees = [{'email': email} for email in email_list]
        
        # Create event data
        event_data = {
            'summary': meeting_title,
            'start': {
                'dateTime': slot['start'].isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': slot['end'].isoformat(),
                'timeZone': 'UTC',
            },
            'attendees': attendees,
            'description': f"Meeting scheduled using AI-powered smart scheduling.\nOptimization score: {slot['score']}/120"
        }
        
        # Create the event
        event = create_event(calendar_id, event_data)
        
        if event:
            st.success(f"✅ Meeting '{meeting_title}' successfully booked for {slot['date']} at {slot['time_range']}!")
            st.info("📧 Calendar invitations will be sent to attendees automatically.")
            
            # Show event details
            if 'htmlLink' in event:
                st.write(f"[View in Google Calendar]({event['htmlLink']})")
        else:
            st.error("❌ Failed to create the meeting. Please try again.")
    
    except Exception as e:
        st.error(f"❌ Error booking meeting: {str(e)}")

# Quick scheduling templates
def show_quick_templates():
    """Show quick scheduling templates"""
    st.subheader("⚡ Quick Templates")
    
    templates = {
        "Daily Standup": {"duration": 30, "type": "Team Meeting", "priority": "Medium"},
        "1:1 Check-in": {"duration": 45, "type": "1:1", "priority": "High"},
        "Project Review": {"duration": 60, "type": "Review", "priority": "High"},
        "Brainstorming Session": {"duration": 90, "type": "Brainstorming", "priority": "Medium"},
        "Client Call": {"duration": 60, "type": "Client Meeting", "priority": "High"},
        "Team Planning": {"duration": 120, "type": "Planning", "priority": "High"}
    }
    
    selected_template = st.selectbox("Choose a template", ["None"] + list(templates.keys()))
    
    if selected_template != "None":
        template = templates[selected_template]
        st.write(f"**Duration:** {template['duration']} minutes")
        st.write(f"**Type:** {template['type']}")
        st.write(f"**Priority:** {template['priority']}")
        
        if st.button(f"Use '{selected_template}' Template"):
            # You can pre-fill the form with template values
            st.info("Template selected! Form will be pre-filled with these values.")
