import os
import pickle
import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pytz
from datetime import datetime, timedelta
import logging
import time
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("calendar_sync.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Define the scopes for Google Calendar API
SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_google_calendar_service(credentials_file='credentials.json', token_file='token.pickle'):
    """Get authenticated Google Calendar service with better error handling and token refresh"""
    creds = None
    
    # Check if token file exists
    if os.path.exists(token_file):
        with open(token_file, 'rb') as token:
            try:
                creds = pickle.load(token)
                logger.info("Loaded existing credentials from token file")
            except Exception as e:
                logger.error(f"Error loading credentials: {e}")
                creds = None
    
    # If credentials don't exist or are invalid, get new ones
    if not creds or not creds.valid:
        # Try to refresh token if possible
        if creds and creds.expired and creds.refresh_token:
            try:
                logger.info("Refreshing expired credentials")
                creds.refresh(Request())
            except Exception as e:
                logger.error(f"Error refreshing credentials: {e}")
                creds = None
        
        # If refresh failed or no credentials exist, create new ones
        if not creds:
            if not os.path.exists(credentials_file):
                logger.error(f"Credentials file '{credentials_file}' not found")
                raise FileNotFoundError(f"Credentials file '{credentials_file}' not found")
                
            try:
                logger.info("Getting new credentials")
                flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
            except Exception as e:
                logger.error(f"Error getting new credentials: {e}")
                raise
        
        # Save the credentials for the next run
        with open(token_file, 'wb') as token:
            try:
                pickle.dump(creds, token)
                logger.info("Saved new credentials to token file")
            except Exception as e:
                logger.error(f"Error saving credentials: {e}")
    
    # Build and return the Google Calendar service
    try:
        service = build('calendar', 'v3', credentials=creds)
        logger.info("Successfully created Google Calendar service")
        return service
    except Exception as e:
        logger.error(f"Error building Google Calendar service: {e}")
        raise

def retry_on_connection_error(max_retries=3, delay=1):
    """Decorator to retry Google API calls on connection errors"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            retries = 0
            while retries < max_retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if "socket" in str(e).lower() or "connection" in str(e).lower():
                        logger.warning(f"Connection error: {e}. Retry {retries+1}/{max_retries}")
                        retries += 1
                        time.sleep(delay * retries)  # Exponential backoff
                    else:
                        logger.error(f"Error in {func.__name__}: {e}")
                        raise
            logger.error(f"Failed after {max_retries} retries")
            raise Exception(f"Failed to execute {func.__name__} after {max_retries} retries")
        return wrapper
    return decorator

@retry_on_connection_error()
def list_calendars(service):
    """List all available calendars with error handling"""
    try:
        calendar_list = service.calendarList().list().execute()
        calendars = [
            {
                'id': calendar['id'],
                'summary': calendar['summary'],
                'primary': calendar.get('primary', False),
                'access_role': calendar.get('accessRole', 'reader')
            }
            for calendar in calendar_list.get('items', [])
        ]
        return calendars
    except Exception as e:
        logger.error(f"Error listing calendars: {e}")
        raise

@retry_on_connection_error()
def sync_calendars(service, source_calendar_id, target_calendar_id, days_to_sync=30):
    """Sync events from one calendar to another"""
    # Get time bounds
    now = datetime.utcnow()
    time_min = now.isoformat() + 'Z'
    time_max = (now + timedelta(days=days_to_sync)).isoformat() + 'Z'
    
    try:
        # Get events from source calendar
        events_result = service.events().list(
            calendarId=source_calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True
        ).execute()
        
        source_events = events_result.get('items', [])
        logger.info(f"Found {len(source_events)} events in source calendar")
        
        # Get events from target calendar to avoid duplicates
        events_result = service.events().list(
            calendarId=target_calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True
        ).execute()
        
        target_events = events_result.get('items', [])
        target_event_ids = {event.get('id', '') for event in target_events}
        
        # Create a set of existing event fingerprints to avoid duplicates
        target_event_fingerprints = {
            f"{event.get('summary', '')}-{event.get('start', {}).get('dateTime', '')}": event.get('id')
            for event in target_events
        }
        
        # Sync events
        synced_events = 0
        for event in source_events:
            # Skip events that are already in target calendar
            event_fingerprint = f"{event.get('summary', '')}-{event.get('start', {}).get('dateTime', '')}"
            if event_fingerprint in target_event_fingerprints:
                continue
            
            # Copy relevant event details
            new_event = {
                'summary': event.get('summary', 'No title'),
                'description': event.get('description', '') + '\n\nSynced from: ' + source_calendar_id,
                'start': event.get('start', {}),
                'end': event.get('end', {}),
                'location': event.get('location', '')
            }
            
            # Create event in target calendar
            service.events().insert(calendarId=target_calendar_id, body=new_event).execute()
            synced_events += 1
        
        logger.info(f"Successfully synced {synced_events} new events to target calendar")
        return synced_events
    except Exception as e:
        logger.error(f"Error syncing calendars: {e}")
        raise

def fix_sync_issues(service, calendar_id, days_to_check=30):
    """Fix common calendar sync issues"""
    now = datetime.utcnow()
    time_min = now.isoformat() + 'Z'
    time_max = (now + timedelta(days=days_to_check)).isoformat() + 'Z'
    
    try:
        # Get all events for the period
        events_result = service.events().list(
            calendarId=calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True
        ).execute()
        
        events = events_result.get('items', [])
        
        # Check for and fix issues
        issues_fixed = {
            "duplicates_removed": 0,
            "timezone_fixed": 0,
            "recurrence_fixed": 0
        }
        
        # Find duplicate events (events with same title on the same day)
        event_fingerprints = {}
        for event in events:
            # Skip all-day events
            if 'date' in event.get('start', {}):
                continue
                
            title = event.get('summary', '')
            # Get the date part only for comparison
            if 'dateTime' in event.get('start', {}):
                start_dt = datetime.fromisoformat(event['start']['dateTime'].replace('Z', '+00:00'))
                date_str = start_dt.strftime('%Y-%m-%d')
                
                # Create fingerprint for detecting duplicates
                fingerprint = f"{title}-{date_str}"
                
                if fingerprint in event_fingerprints:
                    # Duplicate found, delete the newest one
                    service.events().delete(
                        calendarId=calendar_id,
                        eventId=event['id']
                    ).execute()
                    issues_fixed["duplicates_removed"] += 1
                else:
                    event_fingerprints[fingerprint] = event['id']
        
        # Check and fix timezone issues
        for event in events:
            # Skip already processed events
            if event['id'] in [event_id for event_id in event_fingerprints.values() if issues_fixed["duplicates_removed"] > 0]:
                continue
                
            # Check if event has timezone info
            if 'dateTime' in event.get('start', {}) and 'timeZone' not in event.get('start', {}):
                # Add default timezone (UTC)
                updated_event = {
                    'start': {
                        'dateTime': event['start']['dateTime'],
                        'timeZone': 'UTC'
                    },
                    'end': {
                        'dateTime': event['end']['dateTime'],
                        'timeZone': 'UTC'
                    }
                }
                
                service.events().patch(
                    calendarId=calendar_id,
                    eventId=event['id'],
                    body=updated_event
                ).execute()
                issues_fixed["timezone_fixed"] += 1
        
        logger.info(f"Calendar sync issues fixed: {json.dumps(issues_fixed)}")
        return issues_fixed
    except Exception as e:
        logger.error(f"Error fixing sync issues: {e}")
        raise

def get_calendar_health_status(service, calendar_id):
    """Check calendar health and return status"""
    try:
        # Get calendar details
        calendar = service.calendars().get(calendarId=calendar_id).execute()
        
        # Get recent events
        now = datetime.utcnow()
        time_min = (now - timedelta(days=7)).isoformat() + 'Z'
        time_max = (now + timedelta(days=30)).isoformat() + 'Z'
        
        events_result = service.events().list(
            calendarId=calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            maxResults=1000
        ).execute()
        
        events = events_result.get('items', [])
        
        # Calculate health metrics
        total_events = len(events)
        events_without_time = sum(1 for e in events if 'date' in e.get('start', {}) and 'dateTime' not in e.get('start', {}))
        events_without_timezone = sum(1 for e in events if 'dateTime' in e.get('start', {}) and 'timeZone' not in e.get('start', {}))
        events_without_title = sum(1 for e in events if not e.get('summary'))
        
        # Check for duplicates
        event_fingerprints = {}
        duplicate_count = 0
        
        for event in events:
            if 'dateTime' in event.get('start', {}):
                title = event.get('summary', '')
                start_dt = datetime.fromisoformat(event['start']['dateTime'].replace('Z', '+00:00'))
                date_str = start_dt.strftime('%Y-%m-%d')
                fingerprint = f"{title}-{date_str}"
                
                if fingerprint in event_fingerprints:
                    duplicate_count += 1
                else:
                    event_fingerprints[fingerprint] = event['id']
        
        # Get sync token to check if calendar is accessible for syncing
        sync_token = None
        try:
            sync_result = service.events().list(calendarId=calendar_id, maxResults=1).execute()
            sync_token = sync_result.get('nextSyncToken')
        except Exception:
            pass
        
        health_status = {
            "calendar_name": calendar.get('summary', 'Unknown'),
            "total_events": total_events,
            "events_without_time": events_without_time,
            "events_without_timezone": events_without_timezone,
            "events_without_title": events_without_title,
            "duplicate_events": duplicate_count,
            "sync_capability": "OK" if sync_token else "Issues Detected",
            "health_score": calculate_health_score(total_events, events_without_time, events_without_timezone, events_without_title, duplicate_count)
        }
        
        return health_status
    except Exception as e:
        logger.error(f"Error checking calendar health: {e}")
        return {
            "calendar_name": "Error",
            "error": str(e),
            "health_score": 0
        }

def calculate_health_score(total_events, without_time, without_timezone, without_title, duplicates):
    """Calculate a simple health score from 0-100 for the calendar"""
    if total_events == 0:
        return 100  # Empty calendar is technically healthy
    
    # Calculate error percentages
    pct_without_time = (without_time / total_events) * 100 if total_events > 0 else 0
    pct_without_timezone = (without_timezone / total_events) * 100 if total_events > 0 else 0
    pct_without_title = (without_title / total_events) * 100 if total_events > 0 else 0
    pct_duplicates = (duplicates / total_events) * 100 if total_events > 0 else 0
    
    # Weighted score calculation
    score = 100
    score -= pct_without_timezone * 0.3  # timezone issues are moderately bad
    score -= pct_without_title * 0.2    # missing titles are somewhat bad
    score -= pct_duplicates * 0.5       # duplicates are very bad
    
    return max(0, min(100, round(score)))
