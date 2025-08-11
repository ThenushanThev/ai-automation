import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import json
import random
import sys
import os

st.set_page_config(
    page_title="Customer Support Center",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    st.header("Customer Support AI Assistant")
    
    st.markdown("""
    **Welcome to the Customer Support AI Assistant!**
    
    I can help you with all automation systems including:
    - 📄 **OCR Data Entry** - Document processing and data extraction
    - 📧 **Email Automation** - Smart filtering and automated responses  
    - 📅 **Calendar Management** - Meeting scheduling and optimization
    - 💰 **Invoice Processing** - Payment automation and tracking
    - 📊 **Report Generation** - Automated analytics and insights
    - 📁 **Document Management** - File organization and workflows
    - 📱 **Social Media Management** - Content scheduling and monitoring
    - 👥 **Recruitment Automation** - Candidate screening and management
    
    Just type your question or describe the issue you're experiencing!
    """)
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = [
            {"role": "assistant", "message": "Hello! I'm your Enterprise AI Assistant. I can help you with any issues related to our automation systems. What would you like assistance with today?", "timestamp": datetime.now()}
        ]
    
    # Chat interface
    st.subheader("Enterprise AI Support Chat")
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for chat in st.session_state.chat_history:
            if chat["role"] == "user":
                st.markdown(f"""
                <div style="text-align: right; margin: 10px 0;">
                    <div style="background-color: #007bff; color: white; padding: 10px; border-radius: 10px; display: inline-block; max-width: 70%;">
                        {chat["message"]}
                    </div>
                    <div style="font-size: 0.8em; color: #666; margin-top: 5px;">
                        You • {chat["timestamp"].strftime("%H:%M")}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="text-align: left; margin: 10px 0;">
                    <div style="background-color: #f1f3f4; color: #333; padding: 10px; border-radius: 10px; display: inline-block; max-width: 70%;">
                        {chat["message"]}
                    </div>
                    <div style="font-size: 0.8em; color: #666; margin-top: 5px;">
                        Customer Support AI • {chat["timestamp"].strftime("%H:%M")}
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    # Chat input
    col1, col2 = st.columns([4, 1])
    with col1:
        user_input = st.text_input("Type your message here...", key="chat_input", placeholder="Ask me about OCR, Email, Calendar, Invoice, Reports, Documents, Social Media, or Recruitment systems!")
    with col2:
        st.markdown("<div style='padding-top: 29px;'></div>", unsafe_allow_html=True)  # Add padding to align with text input
        send_button = st.button("Send", type="primary")
    
    # Process user input
    if send_button and user_input:
        # Add user message
        st.session_state.chat_history.append({
            "role": "user", 
            "message": user_input, 
            "timestamp": datetime.now()
        })
        
        # Generate AI response
        ai_response = generate_enterprise_ai_response(user_input)
        st.session_state.chat_history.append({
            "role": "assistant", 
            "message": ai_response, 
            "timestamp": datetime.now()
        })
        
        st.rerun()

    # Quick action buttons for customer support
    st.subheader("Quick Support")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("� OCR Issues"):
            quick_response("I can help with OCR processing issues. Common problems include low accuracy (check document quality), processing delays (current queue: 2-3 min), or format errors (supported: PDF, JPG, PNG, TIFF). What specific OCR issue are you experiencing?")
    
    with col2:
        if st.button("📧 Email Problems"):
            quick_response("I can assist with email automation issues. This includes filter configuration, auto-response delays (current: 2-3 min), missing emails (check spam/whitelist), or template errors. What email automation issue can I help with?")
    
    with col3:
        if st.button("📅 Calendar Sync"):
            quick_response("I can help with calendar management issues including missing meetings (check permissions), timezone conflicts (verify settings), double bookings (enable conflict detection), or integration problems (reconnect account). What calendar issue are you facing?")
    
    with col4:
        if st.button("� Invoice Help"):
            quick_response("I can assist with invoice processing including payment delays (check verification), processing errors (verify format), failed payments (check account), or tax calculations. What invoice issue can I help resolve?")
    
    # Additional enterprise systems
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📊 Report Issues"):
            quick_response("I can help with report generation problems including reports not generating (check data connections), incomplete data (verify filters), format issues (check templates), or scheduling problems. What report issue are you experiencing?")
    
    with col2:
        if st.button("📁 Document Access"):
            quick_response("I can assist with document management including file access (check permissions), upload failures (max 50MB), storage issues (currently 85% full - cleanup recommended), or organization problems. What document issue can I help with?")
    
    with col3:
        if st.button("📱 Social Media"):
            quick_response("I can help with social media automation including post scheduling (check API connections), content approval workflows, missing analytics (refresh connections), or engagement tracking. What social media issue are you facing?")
    
    with col4:
        if st.button("👥 Recruitment"):
            quick_response("I can assist with recruitment automation including application screening (check criteria), interview scheduling (verify calendar), candidate notifications (check templates), or resume parsing issues. What recruitment issue can I help resolve?")
        if st.button("🔧 Technical Support"):
            quick_response("I can help troubleshoot technical issues. Could you describe the problem you're experiencing?")
    
    with col4:
        if st.button("📞 Request Callback"):
            quick_response("I'll arrange a callback for you. A human agent will contact you within 30 minutes.")
    

def generate_enterprise_ai_response(user_input):
    """Generate AI response for enterprise automation systems"""
    user_input_lower = user_input.lower()
    
    # OCR System responses
    if any(word in user_input_lower for word in ['ocr', 'document', 'scan', 'extract', 'text recognition']):
        responses = [
            "I can help with OCR processing issues. Our system currently has 98.5%% accuracy. Are you experiencing low accuracy, processing delays, or format errors?",
            "OCR system is online and processing documents. Current queue time is 2-3 minutes. What specific OCR issue can I help resolve?",
            "For OCR problems, check document quality and supported formats (PDF, JPG, PNG, TIFF). What type of document are you processing?"
        ]
    
    # Email Automation responses
    elif any(word in user_input_lower for word in ['email', 'auto-reply', 'filter', 'response', 'mail']):
        responses = [
            "Email automation system is running smoothly with 99.2%% delivery rate. Are you having issues with filters, auto-responses, or missing emails?",
            "I can help with email automation. Current response time is 2-3 minutes. What email feature needs assistance?",
            "For email issues, check rule configuration, spam filters, and template syntax. What email problem are you experiencing?"
        ]
    
    # Calendar Management responses
    elif any(word in user_input_lower for word in ['calendar', 'meeting', 'schedule', 'appointment', 'sync']):
        responses = [
            "Calendar system has 97.8%% sync success rate. Are you experiencing missing meetings, timezone conflicts, or double bookings?",
            "I can help with calendar management. Check permissions and timezone settings. What calendar issue can I resolve?",
            "Calendar sync problems often involve integration settings. Are you having trouble with meeting scheduling or calendar connections?"
        ]
    
    # Invoice Processing responses
    elif any(word in user_input_lower for word in ['invoice', 'payment', 'billing', 'money', 'transaction']):
        responses = [
            "Invoice processing system has 99.7%% success rate. Are you experiencing payment delays, processing errors, or tax calculation issues?",
            "I can assist with invoice automation. Check bank verification and invoice format. What payment issue needs attention?",
            "For invoice problems, verify account balance and required fields. What specific invoice processing issue are you facing?"
        ]
    
    # Report Generation planning responses  
    elif any(word in user_input_lower for word in ['report', 'analytics', 'data', 'chart', 'generate', 'planning']):
        responses = [
            "I can help you plan the report generation system! We'll need to define data sources, report templates, scheduling requirements, and distribution methods. What types of reports do you want to automate?",
            "Report automation planning involves data connectivity, template design, and scheduling. What business metrics or data do you want to include in automated reports?",
            "For report generation planning, we should consider data sources, visualization requirements, and delivery schedules. What reporting needs do you have?"
        ]
    
    # Document Management planning responses
    elif any(word in user_input_lower for word in ['document', 'file', 'storage', 'management', 'workflow']):
        responses = [
            "I can assist with document management system planning! We'll design file organization, access controls, storage requirements, and automation workflows. What document processes need automation?",
            "Document management planning includes file structure design, permission systems, and workflow automation. What types of documents will you be managing?",
            "For document automation planning, we should consider storage architecture, access controls, and process workflows. What's your document management scope?"
        ]
    
    # Social Media planning responses
    elif any(word in user_input_lower for word in ['social', 'media', 'post', 'content', 'marketing']):
        responses = [
            "I can help plan your social media automation system! We'll research platform APIs, design content scheduling, and plan engagement tracking. Which platforms are you targeting?",
            "Social media automation planning involves platform integration, content strategy, and analytics setup. What social media goals do you have?",
            "For social media planning, we should consider platform APIs, content scheduling, and performance tracking. What's your social media automation vision?"
        ]
    
    # Recruitment planning responses
    elif any(word in user_input_lower for word in ['recruitment', 'hiring', 'candidate', 'resume', 'hr', 'job']):
        responses = [
            "I can assist with recruitment automation planning! We'll design resume screening algorithms, interview scheduling, and candidate communication systems. What recruitment processes need automation?",
            "Recruitment automation planning includes candidate screening, workflow design, and communication systems. What hiring challenges do you want to solve?",
            "For recruitment planning, we should consider screening criteria, interview logistics, and candidate experience. What's your recruitment automation scope?"
        ]
    
    # General system responses
    elif any(word in user_input_lower for word in ['system', 'status', 'online', 'down', 'working']):
        responses = [
            "All enterprise systems are operational! OCR: 98.5%, Email: 99.2%, Calendar: 97.8%, Invoice: 99.7%, Reports: 96.3%, Social: 94.7%, Recruitment: 92.1%. Document system has storage warning (85% full).",
            "System status overview: 7 of 8 systems online with excellent performance. Only document management needs attention due to storage capacity. Which system status interests you?",
            "Enterprise automation systems are running smoothly. Current uptime averages 99.4%% across all systems. Any specific system performance question?"
        ]
    
    # Help and general responses
    elif any(word in user_input_lower for word in ['help', 'support', 'assist', 'problem', 'issue']):
        responses = [
            "I'm here to help with all enterprise automation systems. I can assist with OCR, Email, Calendar, Invoice, Reports, Documents, Social Media, and Recruitment. What do you need help with?",
            "Enterprise support available for all automation systems. Please describe your issue or select from: OCR processing, Email automation, Calendar management, Invoice processing, Report generation, Document management, Social media, or Recruitment.",
            "I can provide support for any automation system issue. Which area needs assistance: Data processing, Communication automation, Scheduling, Financial processing, Analytics, File management, Marketing, or HR systems?"
        ]
    
    elif any(word in user_input_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon']):
        responses = [
            "Hello! I'm your Enterprise AI Assistant for automation systems. I can help with OCR, Email, Calendar, Invoice, Reports, Documents, Social Media, and Recruitment. What brings you here today?",
            "Hi there! Welcome to Enterprise Automation Support. I'm equipped to handle issues across all 8 automation systems. How can I assist you?",
            "Good day! I'm here to support your enterprise automation needs. Whether it's processing, communication, scheduling, or management - I'm ready to help!"
        ]
    
    elif any(word in user_input_lower for word in ['thank', 'thanks', 'appreciate']):
        responses = [
            "You're welcome! I'm always here to support your enterprise automation systems. Feel free to ask about any system performance or issues.",
            "Happy to help with your automation needs! Don't hesitate to reach out for any OCR, Email, Calendar, Invoice, Report, Document, Social Media, or Recruitment questions.",
            "My pleasure! Enterprise automation support is available 24/7. Contact me anytime for system assistance."
        ]
    
    elif any(word in user_input_lower for word in ['human', 'agent', 'person', 'escalate']):
        responses = [
            "I'll connect you with a human agent right away. Please hold while I transfer your chat.",
            "Let me escalate this to one of our human representatives. They'll be with you shortly.",
            "I understand you'd prefer to speak with a person. Transferring you to an agent now."
        ]
    
    else:
        responses = [
            "I understand your concern. Could you provide more details so I can better assist you?",
            "That's an interesting question. Let me see how I can help you with that.",
            "I want to make sure I understand correctly. Could you rephrase your question?",
            "I'm here to help! Could you give me a bit more information about what you need?",
            "Let me look into that for you. Could you provide some additional context?"
        ]
    
    return random.choice(responses)

def quick_response(message):
    """Add a quick response to chat history"""
    st.session_state.chat_history.append({
        "role": "assistant", 
        "message": message, 
        "timestamp": datetime.now()
    })
    st.rerun()

    


if __name__ == "__main__":
    main()
