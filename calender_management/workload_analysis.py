import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from .authentication import check_authentication, get_events, get_calendar_list
from .view_calendar import parse_datetime, calculate_duration

def show_workload_analysis():
    st.header("📊 Workload Analysis & Optimization")
    
    if not check_authentication():
        st.error("❌ Please set up Google Calendar authentication first.")
        st.info("👉 Go to 'Setup Calendar Authentication' in the sidebar.")
        return
    
    # Analysis period selector
    col1, col2 = st.columns(2)
    with col1:
        analysis_period = st.selectbox(
            "Analysis Period",
            ["Last 7 days", "Last 30 days", "Last 90 days", "Custom Range"]
        )
    
    if analysis_period == "Custom Range":
        with col2:
            start_date = st.date_input("Start Date")
            end_date = st.date_input("End Date")
    else:
        days_map = {"Last 7 days": 7, "Last 30 days": 30, "Last 90 days": 90}
        days = days_map[analysis_period]
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
    
    # Calendar selector
    calendars = get_calendar_list()
    if not calendars:
        st.warning("No calendars found.")
        return
    
    selected_calendar = st.selectbox(
        "Select Calendar",
        options=[cal[0] for cal in calendars],
        format_func=lambda x: next(cal[1] for cal in calendars if cal[0] == x),
        index=0
    )
    
    # Fetch and analyze data
    time_min = datetime.combine(start_date, datetime.min.time()).isoformat() + 'Z'
    time_max = datetime.combine(end_date, datetime.max.time()).isoformat() + 'Z'
    
    events = get_events(selected_calendar, time_min, time_max, max_results=1000)
    
    if not events:
        st.warning("No events found in the selected period.")
        return
    
    # Process events data
    workload_data = process_workload_data(events, start_date, end_date)
    
    if workload_data.empty:
        st.warning("No workload data to analyze.")
        return
    
    # Display analysis
    show_workload_summary(workload_data)
    show_daily_analysis(workload_data)
    show_time_patterns(workload_data)
    show_recommendations(workload_data)

def process_workload_data(events, start_date, end_date):
    """Process events into workload analysis data"""
    workload_data = []
    
    for event in events:
        start = event.get('start', {})
        end = event.get('end', {})
        
        start_time = parse_datetime(start)
        end_time = parse_datetime(end)
        
        if not start_time or not end_time:
            continue
        
        duration = calculate_duration(start_time, end_time)
        
        # Categorize meeting type
        meeting_type = categorize_meeting(event.get('summary', ''))
        
        # Extract time information
        hour = start_time.hour
        day_of_week = start_time.strftime('%A')
        date = start_time.date()
        
        # Determine if it's work hours (9 AM - 6 PM)
        is_work_hours = 9 <= hour <= 18
        
        workload_data.append({
            'date': date,
            'day_of_week': day_of_week,
            'hour': hour,
            'duration': duration,
            'meeting_type': meeting_type,
            'is_work_hours': is_work_hours,
            'title': event.get('summary', 'No Title'),
            'attendees': len(event.get('attendees', [])),
            'is_recurring': 'recurringEventId' in event
        })
    
    return pd.DataFrame(workload_data)

def categorize_meeting(title):
    """Categorize meeting based on title"""
    title_lower = title.lower()
    
    if any(word in title_lower for word in ['standup', 'daily', 'scrum', 'sync']):
        return 'Daily Sync'
    elif any(word in title_lower for word in ['review', 'retrospective', 'retro']):
        return 'Review'
    elif any(word in title_lower for word in ['planning', 'plan', 'strategy']):
        return 'Planning'
    elif any(word in title_lower for word in ['1:1', 'one-on-one', 'catch up']):
        return '1:1'
    elif any(word in title_lower for word in ['interview', 'candidate']):
        return 'Interview'
    elif any(word in title_lower for word in ['training', 'workshop', 'learning']):
        return 'Training'
    else:
        return 'General Meeting'

def show_workload_summary(df):
    """Display workload summary metrics"""
    st.subheader("📈 Workload Summary")
    
    # Calculate key metrics
    total_hours = df['duration'].sum()
    avg_daily_hours = total_hours / df['date'].nunique()
    total_meetings = len(df)
    avg_meeting_duration = df['duration'].mean()
    work_hours_percentage = (df[df['is_work_hours']]['duration'].sum() / total_hours * 100) if total_hours > 0 else 0
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Hours", f"{total_hours:.1f}h")
    with col2:
        st.metric("Daily Average", f"{avg_daily_hours:.1f}h")
    with col3:
        st.metric("Total Meetings", total_meetings)
    with col4:
        st.metric("Avg Duration", f"{avg_meeting_duration:.1f}h")
    with col5:
        st.metric("Work Hours %", f"{work_hours_percentage:.1f}%")
    
    # Workload health score
    health_score = calculate_workload_health_score(df)
    
    st.subheader("🏥 Workload Health Score")
    
    color = "green" if health_score >= 80 else "orange" if health_score >= 60 else "red"
    st.metric("Health Score", f"{health_score}/100", help="Based on work-life balance, meeting density, and time distribution")
    
    if health_score >= 80:
        st.success("✅ Excellent workload balance!")
    elif health_score >= 60:
        st.warning("⚠️ Good workload but room for improvement")
    else:
        st.error("❌ Workload needs attention - consider optimization")

def show_daily_analysis(df):
    """Display daily workload analysis"""
    st.subheader("📅 Daily Workload Analysis")
    
    # Daily hours chart
    daily_hours = df.groupby('date')['duration'].sum().reset_index()
    daily_hours['date'] = pd.to_datetime(daily_hours['date'])
    
    fig = px.line(daily_hours, x='date', y='duration', 
                  title='Daily Meeting Hours Trend',
                  labels={'duration': 'Hours', 'date': 'Date'})
    fig.add_hline(y=daily_hours['duration'].mean(), line_dash="dash", 
                  annotation_text=f"Average: {daily_hours['duration'].mean():.1f}h")
    st.plotly_chart(fig, use_container_width=True)
    
    # Day of week analysis
    col1, col2 = st.columns(2)
    
    with col1:
        dow_hours = df.groupby('day_of_week')['duration'].sum().reindex([
            'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
        ]).fillna(0)
        
        fig = px.bar(x=dow_hours.index, y=dow_hours.values,
                     title='Hours by Day of Week',
                     labels={'x': 'Day', 'y': 'Hours'})
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Meeting type distribution
        type_dist = df.groupby('meeting_type')['duration'].sum().sort_values(ascending=False)
        
        fig = px.pie(values=type_dist.values, names=type_dist.index,
                     title='Meeting Types Distribution')
        st.plotly_chart(fig, use_container_width=True)

def show_time_patterns(df):
    """Display time pattern analysis"""
    st.subheader("⏰ Time Pattern Analysis")
    
    # Hourly distribution
    hourly_dist = df.groupby('hour')['duration'].sum()
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=hourly_dist.index, y=hourly_dist.values, name='Meeting Hours'))
    
    # Add work hours shading
    fig.add_vrect(x0=9, x1=18, fillcolor="lightgreen", opacity=0.2, 
                  annotation_text="Work Hours", annotation_position="top left")
    
    fig.update_layout(
        title='Meeting Distribution by Hour of Day',
        xaxis_title='Hour',
        yaxis_title='Total Hours',
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Peak hours analysis
    peak_hours = hourly_dist.nlargest(3)
    st.write("**Peak Meeting Hours:**")
    for hour, duration in peak_hours.items():
        time_str = f"{hour}:00 - {hour+1}:00"
        st.write(f"• {time_str}: {duration:.1f} hours")

def show_recommendations(df):
    """Show workload optimization recommendations"""
    st.subheader("💡 Optimization Recommendations")
    
    recommendations = generate_recommendations(df)
    
    for i, rec in enumerate(recommendations, 1):
        if rec['type'] == 'warning':
            st.warning(f"**{i}. {rec['title']}**\n{rec['description']}")
        elif rec['type'] == 'info':
            st.info(f"**{i}. {rec['title']}**\n{rec['description']}")
        else:
            st.success(f"**{i}. {rec['title']}**\n{rec['description']}")

def calculate_workload_health_score(df):
    """Calculate overall workload health score"""
    score = 100
    
    # Check daily average (penalize if > 6 hours/day)
    avg_daily = df.groupby('date')['duration'].sum().mean()
    if avg_daily > 6:
        score -= min(30, (avg_daily - 6) * 5)
    
    # Check work-life balance (penalize meetings outside work hours)
    work_hours_pct = (df[df['is_work_hours']]['duration'].sum() / df['duration'].sum() * 100) if df['duration'].sum() > 0 else 100
    if work_hours_pct < 80:
        score -= (80 - work_hours_pct) * 0.5
    
    # Check meeting density (penalize too many short meetings)
    avg_duration = df['duration'].mean()
    if avg_duration < 0.5:  # Less than 30 minutes average
        score -= 15
    
    # Check weekend work
    weekend_hours = df[df['day_of_week'].isin(['Saturday', 'Sunday'])]['duration'].sum()
    if weekend_hours > 2:  # More than 2 hours on weekends
        score -= min(20, weekend_hours * 2)
    
    return max(0, min(100, int(score)))

def generate_recommendations(df):
    """Generate personalized recommendations"""
    recommendations = []
    
    # Check daily average
    avg_daily = df.groupby('date')['duration'].sum().mean()
    if avg_daily > 6:
        recommendations.append({
            'type': 'warning',
            'title': 'High Daily Meeting Load',
            'description': f'Your average of {avg_daily:.1f} hours/day exceeds recommended 6 hours. Consider declining non-essential meetings or scheduling shorter sessions.'
        })
    
    # Check fragmentation
    avg_duration = df['duration'].mean()
    if avg_duration < 0.5:
        recommendations.append({
            'type': 'info',
            'title': 'Meeting Fragmentation',
            'description': f'Average meeting duration is {avg_duration*60:.0f} minutes. Consider batching similar topics into longer, more focused sessions.'
        })
    
    # Check time distribution
    peak_hour = df.groupby('hour')['duration'].sum().idxmax()
    if peak_hour < 10 or peak_hour > 16:
        recommendations.append({
            'type': 'warning',
            'title': 'Suboptimal Meeting Times',
            'description': f'Peak meeting time is {peak_hour}:00. Consider scheduling important meetings during peak productivity hours (10 AM - 4 PM).'
        })
    
    # Check recurring meetings
    recurring_pct = (df['is_recurring'].sum() / len(df) * 100) if len(df) > 0 else 0
    if recurring_pct > 70:
        recommendations.append({
            'type': 'info',
            'title': 'High Recurring Meeting Ratio',
            'description': f'{recurring_pct:.1f}% of meetings are recurring. Review if all recurring meetings are still necessary and valuable.'
        })
    
    # Check weekend work
    weekend_hours = df[df['day_of_week'].isin(['Saturday', 'Sunday'])]['duration'].sum()
    if weekend_hours > 0:
        recommendations.append({
            'type': 'warning',
            'title': 'Weekend Meetings',
            'description': f'You have {weekend_hours:.1f} hours of weekend meetings. Consider rescheduling to maintain work-life balance.'
        })
    
    # Positive reinforcement
    if not recommendations:
        recommendations.append({
            'type': 'success',
            'title': 'Great Workload Balance!',
            'description': 'Your meeting schedule shows excellent time management and work-life balance. Keep up the good work!'
        })
    
    return recommendations
