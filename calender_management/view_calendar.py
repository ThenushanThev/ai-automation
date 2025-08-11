import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, timezone
import pytz
from .authentication import check_authentication, get_events, get_calendar_list

def show_calendar_overview():
    st.header("📅 Calendar Overview")
    
    if not check_authentication():
        st.error("❌ Please set up Google Calendar authentication first.")
        st.info("👉 Go to 'Setup Calendar Authentication' in the sidebar.")
        return
    
    # Date range selector
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", datetime.now().date())
    with col2:
        end_date = st.date_input("End Date", (datetime.now() + timedelta(days=7)).date())
    
    # Calendar selector
    calendars = get_calendar_list()
    if calendars:
        selected_calendar = st.selectbox(
            "Select Calendar",
            options=[cal[0] for cal in calendars],
            format_func=lambda x: next(cal[1] for cal in calendars if cal[0] == x),
            index=0
        )
    else:
        st.warning("No calendars found.")
        return
    
    # Fetch events
    if st.button("🔄 Refresh Calendar"):
        st.rerun()
    
    # Convert dates to RFC3339 format
    time_min = datetime.combine(start_date, datetime.min.time()).replace(tzinfo=timezone.utc).isoformat()
    time_max = datetime.combine(end_date, datetime.max.time()).replace(tzinfo=timezone.utc).isoformat()
    
    events = get_events(selected_calendar, time_min, time_max)
    
    if not events:
        st.info("No events found in the selected date range.")
        return
    
    # Display summary statistics
    st.subheader("📊 Summary Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_events = len(events)
    meetings_today = len([e for e in events if is_event_today(e)])
    total_hours = calculate_total_hours(events)
    avg_duration = total_hours / total_events if total_events > 0 else 0
    
    with col1:
        st.metric("Total Events", total_events)
    with col2:
        st.metric("Today's Meetings", meetings_today)
    with col3:
        st.metric("Total Hours", f"{total_hours:.1f}h")
    with col4:
        st.metric("Avg Duration", f"{avg_duration:.1f}h")
    
    # Events list
    st.subheader("📋 Upcoming Events")
    
    # Create DataFrame for better display
    events_data = []
    for event in events:
        start = event.get('start', {})
        end = event.get('end', {})
        
        start_time = parse_datetime(start)
        end_time = parse_datetime(end)
        
        duration = calculate_duration(start_time, end_time) if start_time and end_time else 0
        
        events_data.append({
            'Event': event.get('summary', 'No Title'),
            'Date': start_time.strftime('%Y-%m-%d') if start_time else 'N/A',
            'Start Time': start_time.strftime('%H:%M') if start_time else 'All Day',
            'End Time': end_time.strftime('%H:%M') if end_time else 'All Day',
            'Duration (h)': f"{duration:.2f}",
            'Location': event.get('location', ''),
            'Attendees': len(event.get('attendees', [])),
            'Status': event.get('status', 'confirmed').title()
        })
    
    if events_data:
        df = pd.DataFrame(events_data)
        st.dataframe(df, use_container_width=True)
        
        # Download option
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name=f"calendar_events_{start_date}_{end_date}.csv",
            mime="text/csv"
        )
    
    # Daily schedule view
    st.subheader("📅 Daily Schedule")
    
    # Group events by date
    events_by_date = {}
    for event in events:
        start = event.get('start', {})
        start_time = parse_datetime(start)
        if start_time:
            date_key = start_time.strftime('%Y-%m-%d')
            if date_key not in events_by_date:
                events_by_date[date_key] = []
            events_by_date[date_key].append(event)
    
    # Display events by date
    for date, day_events in sorted(events_by_date.items()):
        with st.expander(f"📅 {date} ({len(day_events)} events)"):
            for event in day_events:
                start = event.get('start', {})
                end = event.get('end', {})
                
                start_time = parse_datetime(start)
                end_time = parse_datetime(end)
                
                time_str = "All Day"
                if start_time and end_time:
                    time_str = f"{start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}"
                
                st.write(f"**{event.get('summary', 'No Title')}**")
                st.write(f"⏰ {time_str}")
                
                if event.get('location'):
                    st.write(f"📍 {event.get('location')}")
                
                if event.get('description'):
                    st.write(f"📝 {event.get('description')[:100]}...")
                
                st.write("---")
    
    # Weekly view chart
    st.subheader("📊 Weekly Hours Distribution")
    
    if events_data:
        df = pd.DataFrame(events_data)
        df['Date'] = pd.to_datetime(df['Date'])
        df['Duration (h)'] = pd.to_numeric(df['Duration (h)'])
        
        daily_hours = df.groupby(df['Date'].dt.date)['Duration (h)'].sum().reset_index()
        daily_hours['Date'] = pd.to_datetime(daily_hours['Date'])
        
        st.bar_chart(daily_hours.set_index('Date'))

def parse_datetime(datetime_dict):
    """Parse datetime from Google Calendar API response"""
    if not datetime_dict:
        return None
    
    # Handle date-only events
    if 'date' in datetime_dict:
        return datetime.strptime(datetime_dict['date'], '%Y-%m-%d')
    
    # Handle datetime events
    if 'dateTime' in datetime_dict:
        dt_str = datetime_dict['dateTime']
        # Parse ISO format datetime
        if dt_str.endswith('Z'):
            return datetime.fromisoformat(dt_str[:-1] + '+00:00')
        else:
            return datetime.fromisoformat(dt_str)
    
    return None

def calculate_duration(start_time, end_time):
    """Calculate duration in hours between two datetime objects"""
    if not start_time or not end_time:
        return 0
    
    # Remove timezone info for calculation if present
    if start_time.tzinfo:
        start_time = start_time.replace(tzinfo=None)
    if end_time.tzinfo:
        end_time = end_time.replace(tzinfo=None)
    
    duration = end_time - start_time
    return duration.total_seconds() / 3600

def is_event_today(event):
    """Check if event is today"""
    start = event.get('start', {})
    start_time = parse_datetime(start)
    
    if start_time:
        today = datetime.now().date()
        event_date = start_time.date()
        return event_date == today
    
    return False

def calculate_total_hours(events):
    """Calculate total hours from list of events"""
    total_seconds = 0
    
    for event in events:
        start = event.get('start', {})
        end = event.get('end', {})
        
        start_time = parse_datetime(start)
        end_time = parse_datetime(end)
        
        if start_time and end_time:
            duration = calculate_duration(start_time, end_time)
            total_seconds += duration
    
    return total_seconds
