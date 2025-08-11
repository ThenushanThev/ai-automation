import streamlit as st
import pandas as pd
import numpy as np
import os
import datetime
import pytz
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import pickle
import json
import time
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Set up NLTK
try:
    import nltk
    nltk.data.find('corpora/stopwords')
    nltk.data.find('tokenizers/punkt')
except LookupError:
    import nltk
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt', quiet=True)
except ImportError:
    # NLTK not available, will handle this in the functions
    pass

# Define the scopes for Google Calendar API
SCOPES = ['https://www.googleapis.com/auth/calendar']

def authenticate_google_calendar():
    """Authenticate with Google Calendar API using OAuth2"""
    creds = None
    # The file token.pickle stores the user's access and refresh tokens
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # If there are no valid credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    # Build the Google Calendar API service
    service = build('calendar', 'v3', credentials=creds)
    
    return service

def get_calendar_events(service, calendar_id='primary', days=7):
    """Get all events from the calendar for the next specified number of days"""
    # Set time bounds
    now = datetime.utcnow()
    time_min = now.isoformat() + 'Z'  # 'Z' indicates UTC time
    time_max = (now + timedelta(days=days)).isoformat() + 'Z'
    
    # Call the Calendar API
    events_result = service.events().list(
        calendarId=calendar_id,
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    
    events = events_result.get('items', [])
    
    return events

def analyze_schedule(events):
    """Analyze the schedule to identify patterns and available slots"""
    if not events:
        return {
            'busy_hours': [],
            'free_slots': [],
            'meeting_preferences': {'morning': 0, 'afternoon': 0, 'evening': 0},
            'common_attendees': []
        }
    
    # Extract busy hours
    busy_hours = []
    attendees_count = {}
    meeting_times = {'morning': 0, 'afternoon': 0, 'evening': 0}
    
    for event in events:
        # Get start and end time
        start = event['start'].get('dateTime')
        if not start:  # All-day event
            continue
        
        end = event['end'].get('dateTime')
        
        # Convert to datetime objects
        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
        
        # Add to busy hours
        busy_hours.append((start_dt, end_dt))
        
        # Count meeting preferences
        hour = start_dt.hour
        if 5 <= hour < 12:
            meeting_times['morning'] += 1
        elif 12 <= hour < 17:
            meeting_times['afternoon'] += 1
        else:
            meeting_times['evening'] += 1
        
        # Count common attendees
        if 'attendees' in event:
            for attendee in event['attendees']:
                email = attendee.get('email', '')
                if email:
                    attendees_count[email] = attendees_count.get(email, 0) + 1
    
    # Find free slots (assuming working hours from 9 AM to 6 PM)
    free_slots = []
    current_day = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    
    for day in range(7):  # Look ahead for 7 days
        day_start = current_day + timedelta(days=day)
        day_end = day_start.replace(hour=18)
        
        # Merge overlapping busy periods
        day_busy = [b for b in busy_hours if b[0].date() == day_start.date()]
        day_busy.sort()
        
        if not day_busy:
            # The entire day is free
            free_slots.append((day_start, day_end))
            continue
        
        merged_busy = []
        for start, end in day_busy:
            if not merged_busy or start > merged_busy[-1][1]:
                merged_busy.append((start, end))
            else:
                merged_busy[-1] = (merged_busy[-1][0], max(merged_busy[-1][1], end))
        
        # Find gaps between busy periods
        free_start = day_start
        for busy_start, busy_end in merged_busy:
            if busy_start > free_start:
                free_slots.append((free_start, busy_start))
            free_start = busy_end
        
        # Add remaining time until end of day
        if free_start < day_end:
            free_slots.append((free_start, day_end))
    
    # Get top common attendees
    common_attendees = sorted(attendees_count.items(), key=lambda x: x[1], reverse=True)[:5]
    
    return {
        'busy_hours': busy_hours,
        'free_slots': free_slots,
        'meeting_preferences': meeting_times,
        'common_attendees': common_attendees
    }

def create_event(service, calendar_id, summary, location, description, start_time, end_time, attendees=None, timezone='UTC'):
    """Create an event in the calendar"""
    # Convert to proper timezone
    tz = pytz.timezone(timezone)
    start_time = start_time.astimezone(tz)
    end_time = end_time.astimezone(tz)
    
    event = {
        'summary': summary,
        'location': location,
        'description': description,
        'start': {
            'dateTime': start_time.isoformat(),
            'timeZone': timezone,
        },
        'end': {
            'dateTime': end_time.isoformat(),
            'timeZone': timezone,
        },
        'reminders': {
            'useDefault': False,
            'overrides': [
                {'method': 'email', 'minutes': 24 * 60},
                {'method': 'popup', 'minutes': 30},
            ],
        },
    }
    
    if attendees:
        event['attendees'] = [{'email': email} for email in attendees]
    
    event = service.events().insert(calendarId=calendar_id, body=event, sendUpdates='all').execute()
    return event

def identify_meeting_type(summary, description):
    """Use simple NLP to identify the type of meeting"""
    # Convert to lowercase
    text = (summary + " " + description).lower()
    
    # Tokenize
    stop_words = set(stopwords.words('english'))
    word_tokens = word_tokenize(text)
    
    # Remove stopwords and non-alphanumeric tokens
    filtered_tokens = [word for word in word_tokens if word not in stop_words and word.isalnum()]
    
    # Check for meeting types
    meeting_types = {
        'interview': ['interview', 'candidate', 'recruitment', 'hiring'],
        'project_review': ['review', 'project', 'status', 'update', 'progress'],
        'client': ['client', 'customer', 'prospect', 'demo', 'presentation'],
        'team': ['team', 'staff', 'department', 'all-hands', 'sync'],
        'training': ['training', 'workshop', 'learn', 'seminar', 'course'],
        'personal': ['doctor', 'appointment', 'personal', 'family', 'break']
    }
    
    # Count occurrences of keywords for each type
    type_scores = {mtype: 0 for mtype in meeting_types}
    
    for token in filtered_tokens:
        for mtype, keywords in meeting_types.items():
            if token in keywords:
                type_scores[mtype] += 1
    
    # Get the meeting type with the highest score
    if all(score == 0 for score in type_scores.values()):
        return 'other'
    
    return max(type_scores.items(), key=lambda x: x[1])[0]

def recommend_meeting_time(service, meeting_duration, meeting_type, preferred_attendees=None, timezone='UTC'):
    """Recommend meeting times based on schedule analysis and meeting type"""
    # Get events for the next 7 days
    events = get_calendar_events(service, days=7)
    
    # Analyze schedule
    analysis = analyze_schedule(events)
    
    # Consider meeting preferences based on type
    type_preferences = {
        'interview': 'morning',  # Interviews are better in the morning when people are fresh
        'project_review': 'afternoon',  # Project reviews after some work has been done
        'client': 'morning',  # Client meetings when everyone is energetic
        'team': 'afternoon',  # Team meetings after individual work time
        'training': 'morning',  # Training when people can concentrate
        'personal': 'afternoon',  # Personal appointments during less busy hours
        'other': 'afternoon'  # Default to afternoon for other types
    }
    
    preferred_time = type_preferences.get(meeting_type, 'afternoon')
    
    # Filter free slots by preferred time and duration
    filtered_slots = []
    for start, end in analysis['free_slots']:
        # Check if slot duration is sufficient
        duration = (end - start).total_seconds() / 60  # Convert to minutes
        if duration < meeting_duration:
            continue
        
        # Check if slot is in preferred time of day
        hour = start.hour
        is_preferred_time = False
        if preferred_time == 'morning' and 9 <= hour < 12:
            is_preferred_time = True
        elif preferred_time == 'afternoon' and 12 <= hour < 17:
            is_preferred_time = True
        elif preferred_time == 'evening' and 17 <= hour < 20:
            is_preferred_time = True
        
        if is_preferred_time:
            filtered_slots.append((start, end))
    
    # If no slots in preferred time, take any available slot
    if not filtered_slots:
        filtered_slots = [(start, end) for start, end in analysis['free_slots'] 
                        if (end - start).total_seconds() / 60 >= meeting_duration]
    
    # If still no slots, we need to suggest outside normal hours (early morning or late evening)
    if not filtered_slots:
        # Create slots for early morning (7-9 AM) and late evening (6-8 PM) for the next 7 days
        current_day = datetime.now()
        for day in range(7):
            day_date = (current_day + timedelta(days=day)).date()
            
            # Early morning
            early_start = datetime.combine(day_date, datetime.min.time().replace(hour=7))
            early_end = datetime.combine(day_date, datetime.min.time().replace(hour=9))
            
            # Late evening
            late_start = datetime.combine(day_date, datetime.min.time().replace(hour=18))
            late_end = datetime.combine(day_date, datetime.min.time().replace(hour=20))
            
            # Check if these times conflict with existing events
            morning_conflict = any(early_start < end and early_end > start for start, end in analysis['busy_hours'])
            evening_conflict = any(late_start < end and late_end > start for start, end in analysis['busy_hours'])
            
            if not morning_conflict and meeting_type != 'client':  # Avoid early meetings with clients
                filtered_slots.append((early_start, early_end))
            
            if not evening_conflict:
                filtered_slots.append((late_start, late_end))
    
    # Sort by date
    filtered_slots.sort()
    
    # Return the top 3 recommended slots
    return filtered_slots[:3]

def send_meeting_reminder(to_email, subject, meeting_details):
    """Send an email reminder about the meeting"""
    from_email = "your_email@gmail.com"  # Replace with your email
    password = "your_app_password"  # Replace with an app password
    
    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject
    
    # Create message body
    body = f"""
    Hi there,
    
    This is a reminder for your upcoming meeting:
    
    Title: {meeting_details['summary']}
    Time: {meeting_details['start_time'].strftime('%A, %B %d, %Y at %I:%M %p')}
    Location: {meeting_details.get('location', 'Not specified')}
    
    Description:
    {meeting_details.get('description', 'No description provided')}
    
    Attendees: {', '.join(meeting_details.get('attendees', ['No attendees specified']))}
    
    Please be prepared and arrive on time.
    """
    
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        # Connect to Gmail's SMTP server
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(from_email, to_email, text)
        server.quit()
        
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def convert_timezone(dt, from_zone, to_zone):
    """Convert datetime from one timezone to another"""
    from_tz = pytz.timezone(from_zone)
    to_tz = pytz.timezone(to_zone)
    
    # Ensure dt is aware of its timezone
    if dt.tzinfo is None:
        dt = from_tz.localize(dt)
    
    # Convert to target timezone
    return dt.astimezone(to_tz)

def balance_workload(events, work_hours_per_day=8):
    """Analyze and balance workload throughout the week"""
    # Initialize workload by day
    workload = {i: 0 for i in range(7)}  # 0 = Monday, 6 = Sunday
    
    # Calculate current workload by day
    for event in events:
        # Skip all-day events
        start = event.get('start', {}).get('dateTime')
        if not start:
            continue
        
        end = event.get('end', {}).get('dateTime')
        
        # Convert to datetime objects
        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
        
        # Calculate duration in hours
        duration = (end_dt - start_dt).total_seconds() / 3600
        
        # Add to workload
        day_of_week = start_dt.weekday()
        workload[day_of_week] += duration
    
    # Identify overloaded and underloaded days
    avg_workload = sum(workload.values()) / len(workload)
    overloaded_days = {day: hours for day, hours in workload.items() if hours > work_hours_per_day}
    underloaded_days = {day: hours for day, hours in workload.items() if hours < work_hours_per_day}
    
    # Generate recommendations
    recommendations = []
    
    if overloaded_days:
        for day, hours in overloaded_days.items():
            day_name = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][day]
            recommendations.append(f"{day_name} is overloaded with {hours:.1f} hours of meetings (exceeding {work_hours_per_day} hour limit).")
            
            # Suggest moving meetings to underloaded days
            if underloaded_days:
                potential_days = []
                for uday, uhours in underloaded_days.items():
                    available_hours = work_hours_per_day - uhours
                    if available_hours > 0:
                        uday_name = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][uday]
                        potential_days.append(f"{uday_name} ({available_hours:.1f} hours available)")
                
                if potential_days:
                    recommendations.append(f"Consider moving some meetings from {day_name} to: {', '.join(potential_days)}")
    
    # Check night meetings (after 6 PM)
    night_meetings = [event for event in events 
                    if event.get('start', {}).get('dateTime') and 
                    datetime.fromisoformat(event['start']['dateTime'].replace('Z', '+00:00')).hour >= 18]
    
    if night_meetings:
        night_count = len(night_meetings)
        recommendations.append(f"You have {night_count} {'meeting' if night_count == 1 else 'meetings'} scheduled after 6 PM.")
        recommendations.append("Consider moving evening meetings to morning slots if possible to maintain work-life balance.")
    
    return {
        'workload_by_day': {
            ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][day]: hours 
            for day, hours in workload.items()
        },
        'average_daily_load': avg_workload,
        'recommendations': recommendations
    }

# Streamlit UI
st.title("AI Calendar Management System")

# Sidebar
st.sidebar.title("Options")
option = st.sidebar.selectbox(
    "Choose an option",
    ["View Calendar", "Smart Meeting Scheduling", "Workload Analysis", "Setup Calendar Authentication"]
)

if option == "Setup Calendar Authentication":
    st.subheader("Google Calendar Authentication")
    
    st.write("""
    To use this application, you need to authenticate with Google Calendar API.
    
    Follow these steps:
    1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
    2. Create a new project
    3. Enable the Google Calendar API
    4. Create OAuth 2.0 credentials
    5. Download the credentials JSON file
    6. Rename it to 'credentials.json' and upload it below
    """)
    
    uploaded_file = st.file_uploader("Upload your credentials.json file", type="json")
    
    if uploaded_file is not None:
        # Save the uploaded file
        with open("credentials.json", "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.success("Credentials file uploaded successfully!")
        
        if st.button("Authenticate Now"):
            try:
                service = authenticate_google_calendar()
                st.success("Authentication successful! You can now use the calendar features.")
            except Exception as e:
                st.error(f"Authentication failed: {str(e)}")
                st.write("Please check your credentials file and try again.")

elif option == "View Calendar":
    st.subheader("Calendar Overview")
    
    # Check if authentication is set up
    if not os.path.exists('credentials.json'):
        st.warning("You need to set up authentication first. Go to 'Setup Calendar Authentication'.")
    else:
        try:
            # Authenticate and get calendar service
            service = authenticate_google_calendar()
            
            # Get time range for events
            days_ahead = st.slider("Number of days to look ahead", 1, 30, 7)
            
            # Timezone selection
            all_timezones = pytz.all_timezones
            default_timezone = 'UTC'
            if 'America/New_York' in all_timezones:
                default_timezone = 'America/New_York'
            
            user_timezone = st.selectbox("Select your timezone", all_timezones, index=all_timezones.index(default_timezone))
            
            # Get calendar events
            with st.spinner("Loading calendar events..."):
                events = get_calendar_events(service, days=days_ahead)
            
            if not events:
                st.info("No upcoming events found.")
            else:
                # Display events
                st.write(f"**Upcoming events for the next {days_ahead} days:**")
                
                for event in events:
                    start = event['start'].get('dateTime')
                    if start:  # For timed events
                        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                        end_dt = datetime.fromisoformat(event['end'].get('dateTime').replace('Z', '+00:00'))
                        
                        # Convert to user's timezone
                        start_dt = convert_timezone(start_dt, 'UTC', user_timezone)
                        end_dt = convert_timezone(end_dt, 'UTC', user_timezone)
                        
                        # Format date and time
                        date_str = start_dt.strftime('%A, %B %d, %Y')
                        time_str = f"{start_dt.strftime('%I:%M %p')} - {end_dt.strftime('%I:%M %p')}"
                        
                        with st.expander(f"{date_str}: {event['summary']}"):
                            st.write(f"**Time:** {time_str}")
                            st.write(f"**Duration:** {(end_dt - start_dt).total_seconds() / 60:.0f} minutes")
                            
                            if event.get('location'):
                                st.write(f"**Location:** {event['location']}")
                            
                            if event.get('description'):
                                st.write(f"**Description:** {event['description']}")
                            
                            if event.get('attendees'):
                                attendees = [attendee.get('email') for attendee in event.get('attendees')]
                                st.write(f"**Attendees:** {', '.join(attendees)}")
                
        except Exception as e:
            st.error(f"Error accessing calendar: {str(e)}")
            st.write("Please make sure you have set up authentication correctly.")

elif option == "Smart Meeting Scheduling":
    st.subheader("Schedule a Smart Meeting")
    
    # Check if authentication is set up
    if not os.path.exists('credentials.json'):
        st.warning("You need to set up authentication first. Go to 'Setup Calendar Authentication'.")
    else:
        try:
            # Authenticate and get calendar service
            service = authenticate_google_calendar()
            
            # Meeting details
            meeting_summary = st.text_input("Meeting Title")
            meeting_location = st.text_input("Location", value="Online / Zoom")
            meeting_description = st.text_area("Description")
            
            col1, col2 = st.columns(2)
            
            with col1:
                meeting_duration = st.slider("Duration (minutes)", 15, 120, 30, step=15)
            
            with col2:
                all_timezones = pytz.all_timezones
                default_timezone = 'UTC'
                if 'America/New_York' in all_timezones:
                    default_timezone = 'America/New_York'
                
                user_timezone = st.selectbox("Your timezone", all_timezones, index=all_timezones.index(default_timezone))
            
            # Attendees
            attendees_input = st.text_area("Attendees (one email per line)")
            attendees = [email.strip() for email in attendees_input.split('\n') if email.strip()]
            
            if st.button("Find Optimal Meeting Times"):
                if meeting_summary and meeting_description:
                    # Identify meeting type
                    meeting_type = identify_meeting_type(meeting_summary, meeting_description)
                    
                    st.write(f"Meeting type identified: **{meeting_type.replace('_', ' ').title()}**")
                    
                    # Get recommended times
                    with st.spinner("Analyzing schedule and finding optimal times..."):
                        recommended_slots = recommend_meeting_time(
                            service, 
                            meeting_duration, 
                            meeting_type, 
                            preferred_attendees=attendees, 
                            timezone=user_timezone
                        )
                    
                    if recommended_slots:
                        st.success("Here are the recommended meeting times:")
                        
                        selected_slot = None
                        
                        for i, (start, end) in enumerate(recommended_slots):
                            # Convert to user timezone
                            start = convert_timezone(start, 'UTC', user_timezone)
                            end = convert_timezone(end, 'UTC', user_timezone)
                            
                            date_str = start.strftime('%A, %B %d, %Y')
                            time_str = f"{start.strftime('%I:%M %p')} - {end.strftime('%I:%M %p')}"
                            
                            slot_key = f"slot_{i}"
                            if st.button(f"Select: {date_str} at {time_str}", key=slot_key):
                                selected_slot = (start, end)
                        
                        if selected_slot:
                            start_time, end_time = selected_slot
                            
                            # Create the event
                            create_event(
                                service,
                                'primary',
                                meeting_summary,
                                meeting_location,
                                meeting_description,
                                start_time,
                                end_time,
                                attendees=attendees,
                                timezone=user_timezone
                            )
                            
                            st.success(f"Meeting scheduled for {start_time.strftime('%A, %B %d at %I:%M %p')}!")
                            
                            # Set up a reminder
                            if st.checkbox("Send reminder emails to attendees"):
                                meeting_details = {
                                    'summary': meeting_summary,
                                    'start_time': start_time,
                                    'location': meeting_location,
                                    'description': meeting_description,
                                    'attendees': attendees
                                }
                                
                                for attendee in attendees:
                                    success = send_meeting_reminder(
                                        attendee,
                                        f"Reminder: {meeting_summary}",
                                        meeting_details
                                    )
                                    
                                    if success:
                                        st.write(f"✅ Reminder sent to {attendee}")
                                    else:
                                        st.write(f"❌ Failed to send reminder to {attendee}")
                    else:
                        st.warning("No suitable time slots found in the next 7 days.")
                        st.write("Consider scheduling further in the future or adjusting the meeting duration.")
                else:
                    st.error("Please provide a meeting title and description.")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")

elif option == "Workload Analysis":
    st.subheader("Calendar Workload Analysis")
    
    # Check if authentication is set up
    if not os.path.exists('credentials.json'):
        st.warning("You need to set up authentication first. Go to 'Setup Calendar Authentication'.")
    else:
        try:
            # Authenticate and get calendar service
            service = authenticate_google_calendar()
            
            # Get events for analysis
            days_for_analysis = st.slider("Number of days to analyze", 7, 30, 14)
            
            with st.spinner("Analyzing your calendar..."):
                events = get_calendar_events(service, days=days_for_analysis)
                
                if not events:
                    st.info(f"No events found in the next {days_for_analysis} days.")
                else:
                    # Perform workload analysis
                    target_hours = st.slider("Target work hours per day", 1, 12, 8)
                    workload_analysis = balance_workload(events, work_hours_per_day=target_hours)
                    
                    # Display workload by day
                    st.write("### Daily Meeting Hours")
                    
                    daily_data = workload_analysis['workload_by_day']
                    days = list(daily_data.keys())
                    hours = list(daily_data.values())
                    
                    # Create DataFrame for chart
                    df = pd.DataFrame({
                        'Day': days,
                        'Hours': hours
                    })
                    
                    # Sort days correctly
                    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                    df['Day'] = pd.Categorical(df['Day'], categories=day_order, ordered=True)
                    df = df.sort_values('Day')
                    
                    # Create bar chart using Streamlit
                    st.bar_chart(df.set_index('Day'))
                    
                    # Display average
                    st.write(f"**Average daily meeting load:** {workload_analysis['average_daily_load']:.2f} hours")
                    
                    # Display recommendations
                    st.write("### Workload Recommendations")
                    for recommendation in workload_analysis['recommendations']:
                        st.write(f"- {recommendation}")
                    
                    # Night work analysis
                    st.write("### Night Work Analysis")
                    
                    # Find meetings after 6 PM
                    night_meetings = [event for event in events 
                                     if event.get('start', {}).get('dateTime') and 
                                     datetime.fromisoformat(event['start']['dateTime'].replace('Z', '+00:00')).hour >= 18]
                    
                    if night_meetings:
                        st.write(f"**{len(night_meetings)} evening/night meetings found.**")
                        st.write("Details of evening meetings:")
                        
                        for event in night_meetings:
                            start = event['start'].get('dateTime')
                            start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                            date_str = start_dt.strftime('%A, %B %d')
                            time_str = start_dt.strftime('%I:%M %p')
                            
                            st.write(f"- {date_str} at {time_str}: {event['summary']}")
                        
                        st.write("""
                        **Recommendations for night work:**
                        - Consider rescheduling some evening meetings to morning slots
                        - Block off personal time after 6 PM on some days for work-life balance
                        - If night meetings are with different time zones, try rotating the schedule to share the burden
                        """)
                    else:
                        st.success("No evening/night meetings detected. Good job maintaining work-life balance!")
                        
        except Exception as e:
            st.error(f"Error analyzing calendar: {str(e)}")

# Footer
st.markdown("---")
st.caption("Calendar Management Tool - Built with Streamlit and AI")

# This ensures the Streamlit app runs when the script is executed
if __name__ == "__main__":
    # The Streamlit app code above will automatically run when this file is executed
    pass
