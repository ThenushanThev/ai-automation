# Calendar Management System
# Main demo file for modular calendar management system

import streamlit as st
import sys
import os
import pandas as pd
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import all modular components from both folders
try:
    # Import from calender_management (advanced structure)
    from calender_management.home import show_home
    from calender_management.authentication import show_authentication
    from calender_management.view_calendar import show_calendar_overview as show_calendar_overview_new
    from calender_management.smart_scheduling import show_smart_scheduling
    from calender_management.workload_analysis import show_workload_analysis
except ImportError:
    # Fallback to None if not available
    show_home = None
    show_authentication = None
    show_calendar_overview_new = None
    show_smart_scheduling = None
    show_workload_analysis = None

# Import from calender (demo components)
from calender.calendar_overview import show_calendar_overview
from calender.meeting_scheduler import show_meeting_scheduler
from calender.workload_balancer import show_workload_balancer
from calender.timezone_converter import show_timezone_converter
from calender.night_work_analysis import show_night_work_analysis

# Page configuration
st.set_page_config(
    page_title="AI Calendar Management System",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sidebar-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #ff7f0e;
        margin-bottom: 1rem;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main header
    st.markdown('<div class="main-header">📅 AI Calendar Management System</div>', unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.markdown('<div class="sidebar-header">🗂️ Navigation</div>', unsafe_allow_html=True)
    
    # Navigation options
    pages = {
        "🏠 Home": "home",
        "🔐 Setup Calendar Authentication": "auth",
        "📅 Calendar Overview": "calendar",
        "📝 Meeting Scheduler": "scheduler",
        "📊 Workload Balancer": "workload",
        "🌍 Time Zone Converter": "timezone",
        "🌙 Night Work Analysis": "nightwork",
        "🤖 Smart Meeting Scheduling": "smart_scheduling",
        "📈 Advanced Workload Analysis": "advanced_workload"
    }
    
    selected_page = st.sidebar.selectbox(
        "Choose a section:",
        list(pages.keys()),
        index=0
    )
    
    # Route to appropriate page
    page_key = pages[selected_page]
    
    if page_key == "home":
        if show_home:
            show_home()
        else:
            show_demo_home()
    
    elif page_key == "auth":
        if show_authentication:
            show_authentication()
        else:
            st.info("Authentication module not available in demo mode")
    
    elif page_key == "calendar":
        show_calendar_overview()
    
    elif page_key == "scheduler":
        show_meeting_scheduler()
    
    elif page_key == "workload":
        show_workload_balancer()
    
    elif page_key == "timezone":
        show_timezone_converter()
    
    elif page_key == "nightwork":
        show_night_work_analysis()
    
    elif page_key == "smart_scheduling":
        if show_smart_scheduling:
            show_smart_scheduling()
        else:
            st.info("Smart scheduling module not available - using demo scheduler")
            show_meeting_scheduler()
    
    elif page_key == "advanced_workload":
        if show_workload_analysis:
            show_workload_analysis()
        else:
            st.info("Advanced workload analysis not available - using demo workload balancer")
            show_workload_balancer()
    
    # Sidebar additional information
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📖 About")
    st.sidebar.markdown("""
    This AI-powered calendar management system helps you:
    
    - **🔍 Analyze** your calendar patterns
    - **🤖 Schedule** meetings intelligently  
    - **⚖️ Balance** your workload
    - **📊 Optimize** your time management
    - **🌍 Convert** time zones globally
    - **🌙 Monitor** night work patterns
    
    **Built with:**
    - Streamlit for the web interface
    - Google Calendar API for integration
    - AI algorithms for optimization
    - Modular architecture for maintainability
    """)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🛠️ System Status")
    
    # Check system status
    if os.path.exists('credentials.json'):
        if os.path.exists('token.pickle'):
            st.sidebar.success("✅ Google Calendar Connected")
        else:
            st.sidebar.warning("⚠️ Authentication Required")
    else:
        st.sidebar.error("❌ Setup Required")
    
    # Module status
    st.sidebar.markdown("### 📦 Modules")
    if show_home:
        st.sidebar.success("✅ Advanced Features Available")
    else:
        st.sidebar.info("ℹ️ Demo Mode Active")
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("*AI Calendar Management v2.0*")

def show_demo_home():
    """Demo home page when advanced modules not available"""
    st.header("🏠 Welcome to Calendar Management System")
    
    st.markdown("""
    This application provides tools to help you manage your calendar more effectively.
    
    ### 🌟 Features Available:
    - **📅 Calendar Overview**: View and analyze your schedule
    - **📝 Meeting Scheduler**: Find optimal times for meetings  
    - **📊 Workload Balancer**: Analyze and balance your workload
    - **🌍 Time Zone Converter**: Convert times across different time zones
    - **🌙 Night Work Analysis**: Monitor and optimize late work patterns
    
    ### 📊 Quick Stats (Demo Data):
    """)
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("This Week's Meetings", "12", "↑2")
    
    with col2:
        st.metric("Avg Meeting Duration", "45 min", "↓5 min")
    
    with col3:
        st.metric("Work-Life Balance", "85%", "↑8%")
    
    with col4:
        st.metric("Night Work Hours", "2.5h", "↓1.2h")
    
    # Sample calendar data visualization
    st.subheader("📈 Weekly Overview")
    
    # Generate sample data
    dates = pd.date_range(start=datetime.now(), periods=7, freq='D')
    events_data = [
        {"date": dates[0], "meetings": 3, "hours": 2.5},
        {"date": dates[1], "meetings": 5, "hours": 4.0},
        {"date": dates[2], "meetings": 2, "hours": 1.5},
        {"date": dates[3], "meetings": 6, "hours": 5.0},
        {"date": dates[4], "meetings": 4, "hours": 3.0},
        {"date": dates[5], "meetings": 1, "hours": 1.0},
        {"date": dates[6], "meetings": 0, "hours": 0.0},
    ]
    
    df = pd.DataFrame(events_data)
    st.line_chart(df.set_index('date')['hours'])
    
    # Quick access buttons
    st.subheader("🚀 Quick Access")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📅 View Calendar", type="primary"):
            st.info("Select 'Calendar Overview' from the sidebar to view your schedule.")
    
    with col2:
        if st.button("📝 Schedule Meeting", type="primary"):
            st.info("Select 'Meeting Scheduler' from the sidebar to schedule a meeting.")
    
    with col3:
        if st.button("📊 Analyze Workload", type="primary"):
            st.info("Select 'Workload Balancer' from the sidebar to analyze your workload.")
    
    # Tips section
    st.subheader("💡 Today's Tips")
    
    tips = [
        "🌅 **Schedule important meetings in the morning** when energy levels are highest",
        "⏰ **Use time blocking** to reserve focused work time in your calendar",
        "🌍 **Check time zones** before scheduling international meetings",
        "🌙 **Monitor night work** to maintain healthy work-life balance",
        "🔄 **Review your weekly schedule** every Sunday for better planning"
    ]
    
    for tip in tips:
        st.write(f"• {tip}")

if __name__ == "__main__":
    main()
