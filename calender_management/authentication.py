import streamlit as st
import os
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scopes required for Google Calendar API
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly',
          'https://www.googleapis.com/auth/calendar.events']

def show_authentication():
    st.header("🔐 Google Calendar Authentication Setup")
    

    # File uploader for credentials
    uploaded_file = st.file_uploader(
        "Upload credentials.json file",
        type=['json'],
        help="Download this file from Google Cloud Console"
    )
    
    if uploaded_file is not None:
        # Save the uploaded file
        with open('credentials.json', 'wb') as f:
            f.write(uploaded_file.getbuffer())
        st.success("✅ Credentials file uploaded successfully!")
    
    # Check authentication status
    st.subheader("Authentication Status")
    
    if os.path.exists('credentials.json'):
        st.success("✅ Credentials file found")
        
        if os.path.exists('token.pickle'):
            st.success("✅ Authentication token found - You're ready to use the calendar!")
            
            # Test connection button
            if st.button("🔄 Test Connection"):
                try:
                    service = get_calendar_service()
                    if service:
                        st.success("✅ Successfully connected to Google Calendar!")
                    else:
                        st.error("❌ Failed to connect to Google Calendar")
                except Exception as e:
                    st.error(f"❌ Connection failed: {str(e)}")
        else:
            st.warning("⚠️ Authentication required")
            
            if st.button("🚀 Start Authentication", type="primary"):
                try:
                    authenticate_google_calendar()
                    st.success("✅ Authentication completed!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Authentication failed: {str(e)}")
    else:
        st.error("❌ No credentials file found. Please upload credentials.json first.")
    
    # Reset authentication
    st.subheader("Reset Authentication")
    if st.button("🔄 Reset Authentication", help="Clear stored tokens and re-authenticate"):
        if os.path.exists('token.pickle'):
            os.remove('token.pickle')
            st.success("✅ Authentication reset. Please authenticate again.")
            st.rerun()

def authenticate_google_calendar():
    """Handle Google Calendar authentication flow"""
    creds = None
    
    # Check if token file exists
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # If there are no valid credentials, run the OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                st.error(f"Token refresh failed: {str(e)}")
                creds = None
        
        if not creds:
            if not os.path.exists('credentials.json'):
                raise Exception("credentials.json file not found")
            
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    return creds

def get_calendar_service():
    """Get authenticated Google Calendar service"""
    try:
        creds = authenticate_google_calendar()
        service = build('calendar', 'v3', credentials=creds)
        return service
    except Exception as e:
        st.error(f"Failed to get calendar service: {str(e)}")
        return None

def check_authentication():
    """Check if user is authenticated"""
    return os.path.exists('credentials.json') and os.path.exists('token.pickle')

def get_calendar_list():
    """Get list of user's calendars"""
    try:
        service = get_calendar_service()
        if not service:
            return []
        
        calendars_result = service.calendarList().list().execute()
        calendars = calendars_result.get('items', [])
        
        return [(cal['id'], cal['summary']) for cal in calendars]
    except Exception as e:
        st.error(f"Failed to get calendar list: {str(e)}")
        return []

def get_events(calendar_id='primary', time_min=None, time_max=None, max_results=100):
    """Get events from calendar"""
    try:
        service = get_calendar_service()
        if not service:
            return []
        
        events_result = service.events().list(
            calendarId=calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            maxResults=max_results,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        return events
    except Exception as e:
        st.error(f"Failed to get events: {str(e)}")
        return []

def create_event(calendar_id='primary', event_data=None):
    """Create a new calendar event"""
    try:
        service = get_calendar_service()
        if not service:
            return None
        
        event = service.events().insert(calendarId=calendar_id, body=event_data).execute()
        return event
    except Exception as e:
        st.error(f"Failed to create event: {str(e)}")
        return None
