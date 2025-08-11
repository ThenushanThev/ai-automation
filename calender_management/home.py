import streamlit as st
import os

def show_home():
    st.header("🏠 Welcome to AI Calendar Management System")
    
    st.markdown("""
    This intelligent calendar management system helps you optimize your schedule, balance workload, 
    and make smart meeting decisions using AI-powered analytics.
    
    ### 🌟 Key Features:
    - **Smart Calendar Overview**: View and analyze your upcoming events
    - **AI Meeting Scheduler**: Intelligent meeting time recommendations based on your patterns
    - **Workload Analysis**: Balance your work hours and identify optimization opportunities
    - **Google Calendar Integration**: Full integration with your Google Calendar
    
    ### 🚀 Getting Started:
    1. **Setup Authentication**: Configure Google Calendar API access
    2. **View Calendar**: See your upcoming events and schedule overview
    3. **Schedule Meetings**: Use AI to find optimal meeting times
    4. **Analyze Workload**: Get insights and recommendations for better work-life balance
    """)
    
    # Quick stats (demo data)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Meetings This Week", "12", "↑2")
    
    with col2:
        st.metric("Average Meeting Duration", "45 min", "↓5 min")
    
    with col3:
        st.metric("Work-Life Balance Score", "85%", "↑8%")
    
    with col4:
        st.metric("Free Time Available", "15 hours", "↑3 hours")
    
    # Authentication status
    st.subheader("🔐 Authentication Status")
    
    if os.path.exists('credentials.json'):
        if os.path.exists('token.pickle'):
            st.success("✅ Google Calendar authenticated and ready to use!")
        else:
            st.warning("⚠️ Credentials found but authentication needed. Please complete setup.")
    else:
        st.error("❌ Google Calendar credentials not found. Please set up authentication first.")
        st.info("👉 Go to 'Setup Calendar Authentication' to get started.")
    
    # Quick actions
    st.subheader("🚀 Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📅 View Today's Schedule", type="primary"):
            st.info("Please select 'View Calendar' from the sidebar to see your schedule.")
    
    with col2:
        if st.button("➕ Schedule Smart Meeting", type="primary"):
            st.info("Please select 'Smart Meeting Scheduling' from the sidebar.")
    
    with col3:
        if st.button("📊 Analyze Workload", type="primary"):
            st.info("Please select 'Workload Analysis' from the sidebar.")
    
    # Tips section
    st.subheader("💡 Smart Calendar Tips")
    
    tips = [
        "**Morning Focus Time**: Block 2-3 hours in the morning for deep work before meetings start.",
        "**Meeting-Free Zones**: Designate certain days or times as meeting-free for focused work.",
        "**Buffer Time**: Add 15-minute buffers between meetings to avoid back-to-back scheduling.",
        "**Time Zone Awareness**: Use the timezone converter for international meetings.",
        "**Regular Reviews**: Analyze your workload weekly to identify optimization opportunities."
    ]
    
    for tip in tips:
        st.write(f"• {tip}")
    
    # Recent activity (demo)
    st.subheader("📋 Recent Activity")
    
    activities = [
        {"time": "10 minutes ago", "action": "Meeting 'Project Review' scheduled for tomorrow 2:00 PM", "type": "success"},
        {"time": "1 hour ago", "action": "Workload analysis completed - 3 recommendations generated", "type": "info"},
        {"time": "3 hours ago", "action": "Calendar synchronized with Google Calendar", "type": "success"},
        {"time": "Yesterday", "action": "AI suggested moving 2 meetings to balance workload", "type": "info"},
        {"time": "2 days ago", "action": "Meeting reminder sent to 5 attendees", "type": "success"}
    ]
    
    for activity in activities:
        if activity["type"] == "success":
            st.success(f"**{activity['time']}** - {activity['action']}")
        else:
            st.info(f"**{activity['time']}** - {activity['action']}")
