
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sqlite3
from pathlib import Path
import sys
import os

# Add the parent directory to the path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from social_media_management.content_curator import ContentCurator
from social_media_management.social_media_poster import SocialMediaPoster
from social_media_management.response_automation import SocialMediaResponder

st.set_page_config(
    page_title="Social Media Management Dashboard",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

class SocialMediaDashboard:
    def __init__(self):
        self.db_path = Path(__file__).parent / "social_media.db"
        self.curator = ContentCurator()
        self.poster = SocialMediaPoster()
        self.responder = SocialMediaResponder()
    
    def run(self):
        """Main dashboard interface"""
        st.title("📱 Social Media Management Dashboard")
        st.markdown("AI-powered social media automation platform")
        
        # Sidebar navigation
        st.sidebar.title("Navigation")
        page = st.sidebar.selectbox(
            "Choose a section:",
            ["Content Creation", "Posting Scheduler", "Response Management", "Settings"]
        )
        
        if page == "Content Creation":
            self.show_content_creation()
        elif page == "Posting Scheduler":
            self.show_posting_scheduler()
        elif page == "Response Management":
            self.show_response_management()
        elif page == "Settings":
            self.show_settings()
    
    
    def show_content_creation(self):
        """Content creation and curation page"""
        st.header("✍️ Content Creation & Curation")
        
        tab1, tab2, tab3 = st.tabs(["Generate Ideas", "Trending Topics", "Content Calendar"])
        
        with tab1:
            st.subheader("🧠 AI Content Ideas Generator")
            
            col1, col2 = st.columns(2)
            
            with col1:
                topic = st.text_input("Topic/Theme", placeholder="e.g., artificial intelligence, productivity tips")
                platform = st.selectbox("Target Platform", ["general", "twitter", "facebook", "instagram", "linkedin"])
            
            with col2:
                count = st.slider("Number of Ideas", 1, 10, 5)
                content_type = st.selectbox("Content Type", ["all", "text", "image", "video", "poll"])
            
            if st.button("Generate Content Ideas", type="primary"):
                if topic:
                    with st.spinner("Generating content ideas..."):
                        ideas = self.curator.generate_content_ideas(topic, platform, count)
                    
                    st.success(f"Generated {len(ideas)} content ideas!")
                    
                    for i, idea in enumerate(ideas, 1):
                        with st.expander(f"💡 Idea {i}: {idea.get('title', 'Untitled')}"):
                            st.write("**Content:**", idea.get('content', 'N/A'))
                            st.write("**Hashtags:**", idea.get('hashtags', 'N/A'))
                            st.write("**Type:**", idea.get('content_type', 'N/A'))
                            st.write("**Best Time:**", idea.get('best_posting_time', 'N/A'))
                            
                            if st.button(f"Schedule This Content {i}", key=f"schedule_{i}"):
                                st.info("Content saved to scheduler! Go to 'Posting Scheduler' to set time.")
                else:
                    st.warning("Please enter a topic to generate ideas.")
        
        with tab2:
            st.subheader("🔥 Trending Topics")
            
            platform_filter = st.selectbox("Platform", ["all", "twitter", "facebook", "instagram", "linkedin"], key="trending_platform")
            
            trending = self.curator.get_trending_topics()
            
            if trending:
                st.write("**Current Trending Topics:**")
                for topic in trending:
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.write(f"📈 **{topic['topic']}**")
                    
                    with col2:
                        st.write(f"Score: {topic['trend_score']}")
                    
                    with col3:
                        if st.button(f"Use", key=f"use_trend_{topic['topic']}"):
                            st.session_state.selected_topic = topic['topic']
                            st.success(f"Topic '{topic['topic']}' selected!")
            else:
                st.info("No trending topics available")
            
            # Auto-curate content from trending topics
            if st.button("Auto-Curate from Trending Topics"):
                with st.spinner("Curating content from trending topics..."):
                    curated = self.curator.curate_trending_content()
                
                st.success(f"Curated {len(curated)} pieces of content!")
                
                for i, content in enumerate(curated[:3], 1):  # Show top 3
                    with st.expander(f"🎯 Curated Content {i}"):
                        st.write(content.get('title', 'Untitled'))
                        st.write(content.get('content', 'N/A'))
        
        with tab3:
            st.subheader("📅 Content Calendar")
            
            # Date range selector
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input("Start Date", datetime.now().date())
            with col2:
                end_date = st.date_input("End Date", (datetime.now() + timedelta(days=30)).date())
            
            # Get scheduled content
            calendar = self.curator.get_content_calendar(30)
            
            if calendar:
                df = pd.DataFrame(calendar)
                df['scheduled_time'] = pd.to_datetime(df['scheduled_time'])
                
                # Filter by date range
                mask = (df['scheduled_time'].dt.date >= start_date) & (df['scheduled_time'].dt.date <= end_date)
                filtered_df = df.loc[mask]
                
                if not filtered_df.empty:
                    st.dataframe(
                        filtered_df[['scheduled_time', 'platform', 'title', 'status']],
                        use_container_width=True
                    )
                    
                    # Calendar view
                    st.subheader("📊 Calendar Visualization")
                    fig = px.timeline(
                        filtered_df,
                        x_start='scheduled_time',
                        x_end='scheduled_time',
                        y='platform',
                        color='status',
                        title="Scheduled Posts Timeline"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No scheduled content in the selected date range")
            else:
                st.info("No scheduled content available")
    
    def show_posting_scheduler(self):
        """Posting scheduler page"""
        st.header("📅 Posting Scheduler")
        
        tab1, tab2 = st.tabs(["Schedule New Post", "Manage Scheduled Posts"])
        
        with tab1:
            st.subheader("📝 Create New Scheduled Post")
            
            with st.form("schedule_post_form"):
                content = st.text_area("Post Content", height=100, placeholder="Write your post content here...")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    platforms = st.multiselect(
                        "Select Platforms",
                        ["twitter", "facebook", "instagram", "linkedin"],
                        default=["twitter"]
                    )
                    
                    scheduled_date = st.date_input("Schedule Date", datetime.now().date())
                    scheduled_time = st.time_input("Schedule Time", datetime.now().time())
                
                with col2:
                    hashtags = st.text_input("Hashtags", placeholder="#example #hashtags")
                    
                    media_files = st.file_uploader(
                        "Media Files (optional)",
                        accept_multiple_files=True,
                        type=['png', 'jpg', 'jpeg', 'gif', 'mp4']
                    )
                
                # Auto-generate hashtags
                if content and st.form_submit_button("🏷️ Generate Hashtags"):
                    generated_hashtags = self.curator.optimize_hashtags(content, platforms[0] if platforms else "general")
                    hashtags = " ".join([f"#{tag}" for tag in generated_hashtags])
                    st.success("Hashtags generated!")
                
                submit_button = st.form_submit_button("📅 Schedule Post", type="primary")
                
                if submit_button:
                    if content and platforms:
                        scheduled_datetime = datetime.combine(scheduled_date, scheduled_time)
                        
                        # Save media files if any
                        media_paths = []
                        if media_files:
                            for file in media_files:
                                # In a real implementation, save files to storage
                                media_paths.append(f"temp/{file.name}")
                        
                        success = self.poster.schedule_post(
                            platforms=platforms,
                            content=content,
                            scheduled_time=scheduled_datetime,
                            hashtags=hashtags,
                            media_paths=media_paths
                        )
                        
                        if success:
                            st.success(f"Post scheduled for {scheduled_datetime} on {', '.join(platforms)}")
                        else:
                            st.error("Failed to schedule post")
                    else:
                        st.warning("Please provide content and select at least one platform")
        
        with tab2:
            st.subheader("📋 Manage Scheduled Posts")
            
            calendar = self.curator.get_content_calendar(30)
            
            if calendar:
                for post in calendar:
                    with st.expander(f"{post['platform']} - {post['title'][:50]}... ({post['scheduled_time']})"):
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.write("**Content:**", post['content'])
                            st.write("**Hashtags:**", post['hashtags'])
                            st.write("**Scheduled:**", post['scheduled_time'])
                            st.write("**Status:**", post['status'])
                        
                        with col2:
                            if st.button(f"Edit", key=f"edit_{post['id']}"):
                                st.info("Edit functionality would open here")
                            
                            if st.button(f"Delete", key=f"delete_{post['id']}"):
                                st.warning("Delete functionality would work here")
            else:
                st.info("No scheduled posts")
    
    def show_response_management(self):
        """Response management page"""
        st.header("💬 Response Management")
        
        tab1, tab2, tab3 = st.tabs(["Pending Reviews", "Auto-Response Rules", "Response Templates"])
        
        with tab1:
            st.subheader("⏳ Interactions Pending Review")
            
            pending = self.responder.get_pending_reviews()
            
            if pending:
                st.info(f"You have {len(pending)} interactions that need human review")
                
                for interaction in pending:
                    with st.expander(f"{interaction['platform']} - {interaction['author']} (Priority: {interaction['priority']})"):
                        col1, col2 = st.columns([2, 1])
                        
                        with col1:
                            st.write("**Original Message:**")
                            st.write(interaction['content'])
                            st.write(f"**Sentiment:** {interaction['sentiment']}")
                            st.write(f"**Created:** {interaction['created_at']}")
                        
                        with col2:
                            response = st.text_area(
                                "Your Response:",
                                key=f"response_{interaction['id']}",
                                height=100
                            )
                            
                            col_a, col_b = st.columns(2)
                            
                            with col_a:
                                if st.button("✅ Approve", key=f"approve_{interaction['id']}"):
                                    self.responder.mark_reviewed(interaction['id'], response)
                                    st.success("Marked as reviewed!")
                                    st.rerun()
                            
                            with col_b:
                                if st.button("❌ Dismiss", key=f"dismiss_{interaction['id']}"):
                                    self.responder.mark_reviewed(interaction['id'])
                                    st.success("Dismissed!")
                                    st.rerun()
            else:
                st.success("✅ No pending reviews! All interactions have been handled.")
        
        with tab2:
            st.subheader("🤖 Auto-Response Rules")
            
            st.write("Configure when the system should automatically respond:")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Auto-respond to:**")
                st.multiselect(
                    "Keywords that trigger auto-response",
                    ["thank you", "thanks", "great post", "question", "help"],
                    default=["thank you", "thanks"],
                    key="auto_respond_keywords"
                )
                
                auto_respond_sentiment = st.multiselect(
                    "Sentiment types to auto-respond",
                    ["positive", "neutral"],
                    default=["positive"],
                    key="auto_respond_sentiment"
                )
            
            with col2:
                st.write("**Escalate to human for:**")
                st.multiselect(
                    "Keywords that need human attention",
                    ["complaint", "refund", "angry", "lawsuit", "terrible"],
                    default=["complaint", "refund"],
                    key="escalate_keywords"
                )
                
                escalate_sentiment = st.multiselect(
                    "Sentiment types to escalate",
                    ["negative"],
                    default=["negative"],
                    key="escalate_sentiment"
                )
            
            if st.button("💾 Save Rules"):
                st.success("Auto-response rules updated!")
        
        with tab3:
            st.subheader("📝 Response Templates")
            
            st.write("Manage response templates for different scenarios:")
            
            # Add new template
            with st.expander("➕ Add New Template"):
                with st.form("new_template_form"):
                    template_category = st.selectbox("Category", ["gratitude", "question", "complaint", "general"])
                    template_sentiment = st.selectbox("Sentiment", ["positive", "neutral", "negative"])
                    template_text = st.text_area("Template Text", height=100)
                    template_priority = st.slider("Priority", 1, 5, 1)
                    
                    if st.form_submit_button("Add Template"):
                        st.success("Template added!")
            
            # Show existing templates
            st.write("**Existing Templates:**")
            
            # Mock templates for demo
            templates = [
                {"category": "gratitude", "sentiment": "positive", "text": "Thank you so much! 😊 We're thrilled you enjoyed our content!"},
                {"category": "question", "sentiment": "neutral", "text": "Great question! Let me help you with that. 🤔"},
                {"category": "complaint", "sentiment": "negative", "text": "We understand your concern and take all feedback seriously. Please DM us so we can help resolve this."}
            ]
            
            for i, template in enumerate(templates):
                with st.expander(f"{template['category']} - {template['sentiment']}"):
                    st.write(template['text'])
                    
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        if st.button("Edit", key=f"edit_template_{i}"):
                            st.info("Edit functionality would open here")
                    with col2:
                        if st.button("Delete", key=f"delete_template_{i}"):
                            st.warning("Delete functionality would work here")
    
    
    def show_settings(self):
        """Settings and configuration page"""
        st.header("⚙️ Settings & Configuration")
        
        tab1, tab2, tab3 = st.tabs(["Platform Settings", "AI Configuration", "Automation Rules"])
        
        with tab1:
            st.subheader("🔗 Platform Connections")
            
            platforms = ["Twitter", "Facebook", "Instagram", "LinkedIn"]
            
            for platform in platforms:
                with st.expander(f"{platform} Configuration"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.text_input(f"{platform} API Key", type="password", key=f"{platform.lower()}_api_key")
                        st.text_input(f"{platform} Access Token", type="password", key=f"{platform.lower()}_token")
                        
                        if platform in ["Facebook", "Instagram"]:
                            st.text_input(f"{platform} Page/Account ID", key=f"{platform.lower()}_id")
                    
                    with col2:
                        connected = st.session_state.get(f"{platform.lower()}_connected", False)
                        status = "🟢 Connected" if connected else "🔴 Disconnected"
                        st.write(f"**Status:** {status}")
                        
                        if st.button(f"Test Connection", key=f"test_{platform.lower()}"):
                            # Mock connection test
                            st.session_state[f"{platform.lower()}_connected"] = True
                            st.success(f"{platform} connection successful!")
                            st.rerun()
        
        with tab2:
            st.subheader("🤖 AI Configuration")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.text_input("OpenAI API Key", type="password", help="Required for AI content generation and sentiment analysis")
                
                ai_model = st.selectbox(
                    "AI Model",
                    ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"],
                    help="Choose the AI model for content generation"
                )
                
                creativity_level = st.slider(
                    "Creativity Level",
                    0.0, 1.0, 0.7,
                    help="Higher values make content more creative but less predictable"
                )
            
            with col2:
                st.write("**AI Features:**")
                
                enable_content_generation = st.checkbox("Enable AI Content Generation", value=True)
                enable_hashtag_optimization = st.checkbox("Enable AI Hashtag Optimization", value=True)
                enable_sentiment_analysis = st.checkbox("Enable AI Sentiment Analysis", value=True)
                enable_auto_responses = st.checkbox("Enable AI Auto-Responses", value=True)
                
                st.write("**Content Guidelines:**")
                content_tone = st.selectbox("Default Tone", ["Professional", "Casual", "Friendly", "Humorous"])
                content_length = st.selectbox("Default Length", ["Short", "Medium", "Long"])
        
        with tab3:
            st.subheader("🔄 Automation Rules")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Posting Automation:**")
                
                auto_posting = st.checkbox("Enable Scheduled Posting", value=True)
                optimal_timing = st.checkbox("Use AI Optimal Timing", value=True)
                cross_platform = st.checkbox("Enable Cross-Platform Posting", value=True)
                
                st.write("**Content Curation:**")
                auto_curation = st.checkbox("Enable Auto-Curation", value=False)
                trending_monitoring = st.checkbox("Monitor Trending Topics", value=True)
                
                curation_frequency = st.selectbox(
                    "Curation Frequency",
                    ["Hourly", "Daily", "Weekly"]
                )
            
            with col2:
                st.write("**Response Automation:**")
                
                auto_response = st.checkbox("Enable Auto-Responses", value=True)
                sentiment_filtering = st.checkbox("Filter by Sentiment", value=True)
                
                max_auto_responses = st.slider(
                    "Max Auto-Responses per Hour",
                    1, 50, 10
                )
                
                response_delay = st.slider(
                    "Response Delay (seconds)",
                    0, 300, 30,
                    help="Delay before auto-responding to appear more natural"
                )
                
                st.write("**Escalation Rules:**")
                escalate_negative = st.checkbox("Escalate Negative Sentiment", value=True)
                escalate_keywords = st.text_area(
                    "Escalation Keywords",
                    value="complaint, refund, angry, lawsuit, terrible",
                    help="Comma-separated keywords that trigger human review"
                )
        
        # Save Settings
        if st.button("💾 Save All Settings", type="primary"):
            st.success("Settings saved successfully!")
            st.balloons()

# Main execution
if __name__ == "__main__":
    dashboard = SocialMediaDashboard()
    dashboard.run()
