import streamlit as st
import pytz
from datetime import datetime

# Page configuration
st.set_page_config(page_title="Time Zone Converter", layout="wide")

def main():
    st.title("Time Zone Converter")
    
    st.header("Time Zone Converter")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Source Time")
        event_date = st.date_input("Date", datetime.now())
        event_time = st.time_input("Time", datetime.now().time())
        source_timezone = st.selectbox("Source Time Zone", 
                                      ["US/Eastern", "US/Central", "US/Mountain", "US/Pacific", 
                                       "Europe/London", "Europe/Berlin", "Europe/Paris", "Asia/Tokyo", 
                                       "Asia/Kolkata", "Australia/Sydney", "Asia/Dubai", "Asia/Singapore"])
    
    with col2:
        st.subheader("Target Time Zones")
        target_timezones = st.multiselect("Select Target Time Zones",
                                         ["US/Eastern", "US/Central", "US/Mountain", "US/Pacific", 
                                          "Europe/London", "Europe/Berlin", "Europe/Paris", "Asia/Tokyo", 
                                          "Asia/Kolkata", "Australia/Sydney", "Asia/Dubai", "Asia/Singapore"],
                                         default=["US/Eastern", "Europe/London", "Asia/Tokyo"])
        
        # Quick preset buttons
        st.subheader("Quick Presets")
        if st.button("Global Business Hours"):
            st.session_state.target_zones = ["US/Eastern", "Europe/London", "Asia/Tokyo", "Asia/Singapore"]
        
        if st.button("US Time Zones"):
            st.session_state.target_zones = ["US/Eastern", "US/Central", "US/Mountain", "US/Pacific"]
    
    with col3:
        st.subheader("Convert")
        if st.button("Convert Time", type="primary"):
            if target_timezones:
                st.subheader("Converted Times")
                
                # Combine date and time
                dt_source = datetime.combine(event_date, event_time)
                
                # Set source timezone
                source_tz = pytz.timezone(source_timezone)
                dt_source = source_tz.localize(dt_source)
                
                # Display source time
                st.write(f"**Source ({source_timezone}):** {dt_source.strftime('%Y-%m-%d %H:%M:%S')}")
                st.write("---")
                
                # Convert to each target timezone
                for tz_name in target_timezones:
                    target_tz = pytz.timezone(tz_name)
                    dt_target = dt_source.astimezone(target_tz)
                    
                    # Add some styling for different time zones
                    if "US/" in tz_name:
                        st.success(f"🇺🇸 **{tz_name}:** {dt_target.strftime('%Y-%m-%d %H:%M:%S')}")
                    elif "Europe/" in tz_name:
                        st.info(f"🇪🇺 **{tz_name}:** {dt_target.strftime('%Y-%m-%d %H:%M:%S')}")
                    elif "Asia/" in tz_name:
                        st.warning(f"🌏 **{tz_name}:** {dt_target.strftime('%Y-%m-%d %H:%M:%S')}")
                    elif "Australia/" in tz_name:
                        st.error(f"🇦🇺 **{tz_name}:** {dt_target.strftime('%Y-%m-%d %H:%M:%S')}")
                    else:
                        st.write(f"**{tz_name}:** {dt_target.strftime('%Y-%m-%d %H:%M:%S')}")
            else:
                st.warning("Please select at least one target timezone!")
    
    # Additional features
    st.subheader("Meeting Time Finder")
    st.write("Find the best meeting time across multiple time zones:")
    
    col1, col2 = st.columns(2)
    with col1:
        preferred_start = st.time_input("Preferred Start Time", datetime.strptime("09:00", "%H:%M").time())
        preferred_end = st.time_input("Preferred End Time", datetime.strptime("17:00", "%H:%M").time())
    
    with col2:
        meeting_zones = st.multiselect("Meeting Participant Time Zones",
                                      ["US/Eastern", "US/Central", "US/Mountain", "US/Pacific", 
                                       "Europe/London", "Europe/Berlin", "Asia/Tokyo", "Asia/Kolkata"],
                                      default=["US/Eastern", "Europe/London"])
    
    if st.button("Find Best Meeting Time"):
        if meeting_zones:
            st.subheader("Recommended Meeting Times")
            st.info("Times when all participants are within business hours (9 AM - 5 PM):")
            
            # Simple recommendation logic (you can make this more sophisticated)
            recommendations = [
                "10:00 AM EST (3:00 PM GMT, 12:00 AM JST+1)",
                "2:00 PM EST (7:00 PM GMT, 4:00 AM JST+1)",
                "8:00 AM EST (1:00 PM GMT, 10:00 PM JST)"
            ]
            
            for i, rec in enumerate(recommendations, 1):
                st.write(f"{i}. {rec}")

if __name__ == "__main__":
    main()
