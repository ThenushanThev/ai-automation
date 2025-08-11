import smtplib
import sqlite3
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Any, Optional
import json
import pytz
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
import os

class InterviewScheduler:
    """Automated interview scheduling system"""
    
    def __init__(self):
        self.db_path = "recruitment.db"
        self.gmail_credentials = None
        self.calendar_service = None
        
    def setup_gmail_credentials(self, email: str, password: str):
        """Setup Gmail credentials for sending emails"""
        self.gmail_email = email
        self.gmail_password = password
    
    def setup_google_calendar(self, credentials_file: str = "credentials.json"):
        """Setup Google Calendar integration"""
        try:
            SCOPES = ['https://www.googleapis.com/auth/calendar']
            
            if os.path.exists('token.json'):
                creds = Credentials.from_authorized_user_file('token.json', SCOPES)
            else:
                if os.path.exists(credentials_file):
                    flow = Flow.from_client_secrets_file(credentials_file, SCOPES)
                    flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
                    
                    auth_url, _ = flow.authorization_url(prompt='consent')
                    print(f'Please go to this URL: {auth_url}')
                    code = input('Enter the authorization code: ')
                    
                    flow.fetch_token(code=code)
                    creds = flow.credentials
                    
                    # Save credentials for future use
                    with open('token.json', 'w') as token:
                        token.write(creds.to_json())
                else:
                    print("Google Calendar credentials not found. Email-only mode.")
                    return False
            
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            
            self.calendar_service = build('calendar', 'v3', credentials=creds)
            return True
            
        except Exception as e:
            print(f"Error setting up Google Calendar: {e}")
            return False
    
    def check_availability(self, interviewer_email: str, start_time: datetime, duration_minutes: int = 60) -> bool:
        """Check if interviewer is available at the specified time"""
        if not self.calendar_service:
            return True  # Assume available if no calendar integration
        
        try:
            # Calculate end time
            end_time = start_time + timedelta(minutes=duration_minutes)
            
            # Check for conflicts
            events_result = self.calendar_service.events().list(
                calendarId=interviewer_email,
                timeMin=start_time.isoformat() + 'Z',
                timeMax=end_time.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            # If no events found, interviewer is available
            return len(events) == 0
            
        except Exception as e:
            print(f"Error checking availability: {e}")
            return True  # Assume available on error
    
    def suggest_time_slots(self, interviewer_email: str, preferred_date: datetime, 
                          duration_minutes: int = 60) -> List[datetime]:
        """Suggest available time slots for an interview"""
        time_slots = []
        
        # Business hours: 9 AM to 5 PM
        start_hour = 9
        end_hour = 17
        
        # Check for the next 5 business days
        current_date = preferred_date.date()
        days_checked = 0
        
        while len(time_slots) < 10 and days_checked < 10:
            # Skip weekends
            if current_date.weekday() < 5:  # Monday = 0, Friday = 4
                
                for hour in range(start_hour, end_hour):
                    slot_time = datetime.combine(current_date, datetime.min.time().replace(hour=hour))
                    
                    if self.check_availability(interviewer_email, slot_time, duration_minutes):
                        time_slots.append(slot_time)
                        
                        if len(time_slots) >= 10:
                            break
            
            current_date += timedelta(days=1)
            days_checked += 1
        
        return time_slots
    
    def create_calendar_event(self, candidate_name: str, candidate_email: str, 
                            interviewer_email: str, start_time: datetime, 
                            duration_minutes: int = 60, interview_type: str = "Interview") -> Optional[str]:
        """Create a calendar event for the interview"""
        if not self.calendar_service:
            return None
        
        try:
            end_time = start_time + timedelta(minutes=duration_minutes)
            
            event = {
                'summary': f'{interview_type}: {candidate_name}',
                'description': f'Interview with {candidate_name} ({candidate_email})',
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'attendees': [
                    {'email': interviewer_email},
                    {'email': candidate_email},
                ],
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'email', 'minutes': 24 * 60},  # 1 day before
                        {'method': 'popup', 'minutes': 30},        # 30 minutes before
                    ],
                },
                'conferenceData': {
                    'createRequest': {
                        'requestId': f"interview_{candidate_name}_{int(start_time.timestamp())}",
                        'conferenceSolutionKey': {'type': 'hangoutsMeet'}
                    }
                }
            }
            
            # Create the event
            event_result = self.calendar_service.events().insert(
                calendarId='primary',
                body=event,
                conferenceDataVersion=1
            ).execute()
            
            return event_result.get('id')
            
        except Exception as e:
            print(f"Error creating calendar event: {e}")
            return None
    
    def send_interview_invitation(self, candidate_name: str, candidate_email: str,
                                interviewer_email: str, interview_datetime: datetime,
                                interview_type: str, meeting_link: str = None) -> bool:
        """Send interview invitation email"""
        try:
            # Email content
            subject = f"Interview Invitation - {interview_type}"
            
            body = f"""
Dear {candidate_name},

Thank you for your interest in our position. We would like to invite you for an interview.

Interview Details:
- Type: {interview_type}
- Date: {interview_datetime.strftime('%A, %B %d, %Y')}
- Time: {interview_datetime.strftime('%I:%M %p')}
- Interviewer: {interviewer_email}
"""
            
            if meeting_link:
                body += f"\n- Meeting Link: {meeting_link}"
            
            body += """

Please confirm your attendance by replying to this email.

If you need to reschedule, please let us know as soon as possible.

We look forward to speaking with you!

Best regards,
HR Team
"""
            
            # Send email
            if hasattr(self, 'gmail_email') and hasattr(self, 'gmail_password'):
                return self._send_email(candidate_email, subject, body)
            else:
                print(f"Email notification for {candidate_name}: {subject}")
                print(body)
                return True
                
        except Exception as e:
            print(f"Error sending interview invitation: {e}")
            return False
    
    def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """Send email using Gmail SMTP"""
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.gmail_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Gmail SMTP
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(self.gmail_email, self.gmail_password)
            
            text = msg.as_string()
            server.sendmail(self.gmail_email, to_email, text)
            server.quit()
            
            return True
            
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def schedule_interview(self, candidate_id: int, interviewer_email: str,
                         interview_datetime: datetime, interview_type: str) -> bool:
        """Schedule an interview"""
        try:
            # Get candidate information
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT name, email FROM candidates WHERE id = ?
            """, (candidate_id,))
            
            candidate_info = cursor.fetchone()
            if not candidate_info:
                conn.close()
                return False
            
            candidate_name, candidate_email = candidate_info
            
            # Check availability
            if not self.check_availability(interviewer_email, interview_datetime):
                conn.close()
                return False
            
            # Create calendar event
            event_id = self.create_calendar_event(
                candidate_name, candidate_email, interviewer_email,
                interview_datetime, 60, interview_type
            )
            
            # Save interview to database
            cursor.execute("""
                INSERT INTO interviews 
                (candidate_id, interviewer_email, scheduled_date, interview_type, status)
                VALUES (?, ?, ?, ?, 'scheduled')
            """, (candidate_id, interviewer_email, interview_datetime, interview_type))
            
            interview_id = cursor.lastrowid
            
            # Send invitation email
            meeting_link = f"https://meet.google.com/{event_id}" if event_id else None
            
            email_sent = self.send_interview_invitation(
                candidate_name, candidate_email, interviewer_email,
                interview_datetime, interview_type, meeting_link
            )
            
            # Update candidate status
            cursor.execute("""
                UPDATE candidates SET status = 'interview' WHERE id = ?
            """, (candidate_id,))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Error scheduling interview: {e}")
            return False
    
    def reschedule_interview(self, interview_id: int, new_datetime: datetime) -> bool:
        """Reschedule an existing interview"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get interview details
            cursor.execute("""
                SELECT i.candidate_id, i.interviewer_email, i.interview_type,
                       c.name, c.email
                FROM interviews i
                JOIN candidates c ON i.candidate_id = c.id
                WHERE i.id = ?
            """, (interview_id,))
            
            interview_info = cursor.fetchone()
            if not interview_info:
                conn.close()
                return False
            
            candidate_id, interviewer_email, interview_type, candidate_name, candidate_email = interview_info
            
            # Check new time availability
            if not self.check_availability(interviewer_email, new_datetime):
                conn.close()
                return False
            
            # Update interview in database
            cursor.execute("""
                UPDATE interviews 
                SET scheduled_date = ?, status = 'rescheduled'
                WHERE id = ?
            """, (new_datetime, interview_id))
            
            # Send reschedule notification
            self.send_reschedule_notification(
                candidate_name, candidate_email, interviewer_email,
                new_datetime, interview_type
            )
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Error rescheduling interview: {e}")
            return False
    
    def send_reschedule_notification(self, candidate_name: str, candidate_email: str,
                                   interviewer_email: str, new_datetime: datetime,
                                   interview_type: str) -> bool:
        """Send reschedule notification"""
        subject = f"Interview Rescheduled - {interview_type}"
        
        body = f"""
Dear {candidate_name},

Your interview has been rescheduled to:

New Interview Details:
- Type: {interview_type}
- Date: {new_datetime.strftime('%A, %B %d, %Y')}
- Time: {new_datetime.strftime('%I:%M %p')}
- Interviewer: {interviewer_email}

Please confirm your attendance for the new time.

We apologize for any inconvenience.

Best regards,
HR Team
"""
        
        if hasattr(self, 'gmail_email') and hasattr(self, 'gmail_password'):
            return self._send_email(candidate_email, subject, body)
        else:
            print(f"Reschedule notification for {candidate_name}: {subject}")
            print(body)
            return True
    
    def cancel_interview(self, interview_id: int, reason: str = "") -> bool:
        """Cancel an interview"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get interview details
            cursor.execute("""
                SELECT i.candidate_id, i.interviewer_email, i.interview_type,
                       c.name, c.email
                FROM interviews i
                JOIN candidates c ON i.candidate_id = c.id
                WHERE i.id = ?
            """, (interview_id,))
            
            interview_info = cursor.fetchone()
            if not interview_info:
                conn.close()
                return False
            
            candidate_id, interviewer_email, interview_type, candidate_name, candidate_email = interview_info
            
            # Update interview status
            cursor.execute("""
                UPDATE interviews 
                SET status = 'cancelled'
                WHERE id = ?
            """, (interview_id,))
            
            # Send cancellation notification
            self.send_cancellation_notification(
                candidate_name, candidate_email, interview_type, reason
            )
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Error cancelling interview: {e}")
            return False
    
    def send_cancellation_notification(self, candidate_name: str, candidate_email: str,
                                     interview_type: str, reason: str = "") -> bool:
        """Send interview cancellation notification"""
        subject = f"Interview Cancelled - {interview_type}"
        
        body = f"""
Dear {candidate_name},

We regret to inform you that your scheduled {interview_type} has been cancelled.

"""
        
        if reason:
            body += f"Reason: {reason}\n\n"
        
        body += """
We will contact you soon to reschedule or provide further updates.

We apologize for any inconvenience.

Best regards,
HR Team
"""
        
        if hasattr(self, 'gmail_email') and hasattr(self, 'gmail_password'):
            return self._send_email(candidate_email, subject, body)
        else:
            print(f"Cancellation notification for {candidate_name}: {subject}")
            print(body)
            return True
    
    def get_upcoming_interviews(self, days_ahead: int = 7) -> List[Dict[str, Any]]:
        """Get upcoming interviews within specified days"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            end_date = datetime.now() + timedelta(days=days_ahead)
            
            query = """
                SELECT i.id, i.scheduled_date, i.interview_type, i.status,
                       c.name, c.email, i.interviewer_email
                FROM interviews i
                JOIN candidates c ON i.candidate_id = c.id
                WHERE i.scheduled_date BETWEEN ? AND ?
                AND i.status IN ('scheduled', 'rescheduled')
                ORDER BY i.scheduled_date ASC
            """
            
            interviews = conn.execute(query, (datetime.now(), end_date)).fetchall()
            
            result = []
            for interview in interviews:
                result.append({
                    'id': interview[0],
                    'scheduled_date': interview[1],
                    'interview_type': interview[2],
                    'status': interview[3],
                    'candidate_name': interview[4],
                    'candidate_email': interview[5],
                    'interviewer_email': interview[6]
                })
            
            conn.close()
            return result
            
        except Exception as e:
            print(f"Error getting upcoming interviews: {e}")
            return []
    
    def send_interview_reminders(self, hours_before: int = 24) -> int:
        """Send interview reminders to candidates and interviewers"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            reminder_time = datetime.now() + timedelta(hours=hours_before)
            end_time = reminder_time + timedelta(hours=1)  # 1 hour window
            
            query = """
                SELECT i.id, i.scheduled_date, i.interview_type,
                       c.name, c.email, i.interviewer_email
                FROM interviews i
                JOIN candidates c ON i.candidate_id = c.id
                WHERE i.scheduled_date BETWEEN ? AND ?
                AND i.status = 'scheduled'
            """
            
            interviews = conn.execute(query, (reminder_time, end_time)).fetchall()
            
            reminders_sent = 0
            
            for interview in interviews:
                interview_id, scheduled_date, interview_type, candidate_name, candidate_email, interviewer_email = interview
                
                # Send reminder to candidate
                if self.send_interview_reminder(candidate_name, candidate_email, scheduled_date, interview_type):
                    reminders_sent += 1
                
                # Send reminder to interviewer
                self.send_interviewer_reminder(interviewer_email, candidate_name, scheduled_date, interview_type)
            
            conn.close()
            return reminders_sent
            
        except Exception as e:
            print(f"Error sending interview reminders: {e}")
            return 0
    
    def send_interview_reminder(self, candidate_name: str, candidate_email: str,
                              scheduled_date: datetime, interview_type: str) -> bool:
        """Send interview reminder to candidate"""
        subject = f"Interview Reminder - {interview_type}"
        
        body = f"""
Dear {candidate_name},

This is a friendly reminder about your upcoming interview:

Interview Details:
- Type: {interview_type}
- Date: {scheduled_date.strftime('%A, %B %d, %Y')}
- Time: {scheduled_date.strftime('%I:%M %p')}

Please make sure to:
- Join the meeting on time
- Have a stable internet connection
- Prepare your questions about the role
- Bring copies of your resume

We look forward to speaking with you!

Best regards,
HR Team
"""
        
        if hasattr(self, 'gmail_email') and hasattr(self, 'gmail_password'):
            return self._send_email(candidate_email, subject, body)
        else:
            print(f"Interview reminder for {candidate_name}: {subject}")
            return True
    
    def send_interviewer_reminder(self, interviewer_email: str, candidate_name: str,
                                scheduled_date: datetime, interview_type: str) -> bool:
        """Send interview reminder to interviewer"""
        subject = f"Interview Reminder - {candidate_name}"
        
        body = f"""
Dear Interviewer,

You have an upcoming interview scheduled:

Interview Details:
- Candidate: {candidate_name}
- Type: {interview_type}
- Date: {scheduled_date.strftime('%A, %B %d, %Y')}
- Time: {scheduled_date.strftime('%I:%M %p')}

Please make sure to:
- Review the candidate's resume beforehand
- Prepare interview questions
- Join the meeting on time

Thank you!

Best regards,
HR System
"""
        
        if hasattr(self, 'gmail_email') and hasattr(self, 'gmail_password'):
            return self._send_email(interviewer_email, subject, body)
        else:
            print(f"Interviewer reminder: {subject}")
            return True
