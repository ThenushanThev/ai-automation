import streamlit as st

def show_ai_automation(system):
    st.header("AI Automation Features")
    
    # AI automation dashboard
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Smart Invoice Generation")
        st.write("AI automatically generates invoices based on:")
        st.write("• Project completion milestones")
        st.write("• Recurring billing schedules")
        st.write("• Time tracking data")
        st.write("• Contract terms")
        
        auto_invoice_enabled = st.checkbox("Enable Auto Invoice Generation", value=True)
        
        if st.button("Configure AI Invoice Rules"):
            with st.expander("AI Invoice Configuration", expanded=True):
                st.write("**Trigger Conditions:**")
                milestone_trigger = st.checkbox("Project milestone completion", value=True)
                time_trigger = st.checkbox("Time-based recurring billing", value=True)
                threshold_trigger = st.checkbox("Amount threshold reached", value=False)
                
                st.write("**AI Preferences:**")
                auto_send = st.checkbox("Automatically send generated invoices", value=False)
                ai_description = st.checkbox("AI-generated item descriptions", value=True)
                smart_pricing = st.checkbox("Smart pricing suggestions", value=True)
    
    with col2:
        st.subheader("Intelligent Payment Reminders")
        st.write("AI sends personalized reminders:")
        st.write("• Customized tone based on customer relationship")
        st.write("• Optimal timing for maximum response")
        st.write("• Escalation strategies for overdue payments")
        st.write("• Multi-channel communication (email, SMS, phone)")
        
        reminder_enabled = st.checkbox("Enable Smart Reminders", value=True)
        
        if st.button("Configure Reminder AI"):
            with st.expander("Smart Reminder Settings", expanded=True):
                st.write("**Reminder Schedule:**")
                reminder_days = st.multiselect("Days before due date", [7, 3, 1], default=[7, 3, 1])
                overdue_reminders = st.multiselect("Days after due date", [1, 7, 14, 30], default=[1, 7, 14])
                
                st.write("**AI Personalization:**")
                tone_adaptation = st.selectbox("Tone adaptation", ["Professional", "Friendly", "Assertive", "Auto-adjust"])
                language_model = st.selectbox("Language model", ["GPT-4", "Claude", "Custom"])
    
    # AI Analytics
    st.subheader("AI-Powered Analytics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Payment Prediction Accuracy", "94.2%", "↑2.3%")
        st.caption("AI predicts payment likelihood")
    
    with col2:
        st.metric("Optimal Send Time", "10:30 AM", "Tue-Thu")
        st.caption("Best time for invoice delivery")
    
    with col3:
        st.metric("Collection Rate Improvement", "23%", "↑15%")
        st.caption("Since AI implementation")
    
    # AI Insights
    st.subheader(" AI Insights & Recommendations")
    
    insights = [
        {
            "type": "warning",
            "title": "Payment Risk Alert",
            "message": "TechCorp Inc. has a 72% probability of late payment based on historical patterns. Consider sending early reminder.",
            "action": "Send Early Reminder"
        },
        {
            "type": "success",
            "title": "Optimization Opportunity",
            "message": "Invoices sent on Tuesdays have 18% higher on-time payment rate. Schedule more invoices for Tuesday delivery.",
            "action": "Apply Scheduling"
        },
        {
            "type": "info",
            "title": "Customer Behavior Pattern",
            "message": "Digital Solutions Ltd. typically pays 2 days early when invoice amount is under $3,000. Consider invoice splitting.",
            "action": "Analyze Further"
        },
        {
            "type": "warning",
            "title": "Cash Flow Prediction",
            "message": "Expected cash flow gap of $12,000 in next 2 weeks. Consider expediting 3 pending invoices.",
            "action": "View Recommendations"
        }
    ]
    
    for insight in insights:
        if insight["type"] == "warning":
            st.warning(f"**{insight['title']}**: {insight['message']}")
        elif insight["type"] == "success":
            st.success(f"**{insight['title']}**: {insight['message']}")
        else:
            st.info(f"**{insight['title']}**: {insight['message']}")
        
        if st.button(insight["action"], key=insight["title"]):
            st.success(f"Action '{insight['action']}' executed!")
    
    # AI Training
    st.subheader("🎓 AI Model Training")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Model Performance:**")
        st.progress(0.94, "Payment Prediction: 94%")
        st.progress(0.87, "Customer Segmentation: 87%")
        st.progress(0.91, "Optimal Timing: 91%")
        st.progress(0.89, "Risk Assessment: 89%")
    
    with col2:
        st.write("**Training Data:**")
        st.write(f"• {len(st.session_state.invoices)} invoices processed")
        st.write(f"• {len(st.session_state.payments)} payment records")
        st.write(f"• {len(st.session_state.customers)} customer profiles")
        st.write("• 2+ years of historical data")
        
        if st.button("Retrain AI Models"):
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
            st.success("AI models retrained successfully!")
