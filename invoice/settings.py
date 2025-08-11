import streamlit as st

def show_settings(system):
    st.header("⚙️ System Settings")
    
    # General Settings
    st.subheader("🔧 General Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Company Information:**")
        company_name = st.text_input("Company Name", "Your Company Inc.")
        company_address = st.text_area("Company Address", "123 Business St\nCity, State 12345")
        company_email = st.text_input("Default Email", "billing@yourcompany.com")
        company_phone = st.text_input("Phone Number", "+1-555-0123")
    
    with col2:
        st.write("**Invoice Settings:**")
        default_currency = st.selectbox("Default Currency", ["USD", "EUR", "GBP", "CAD"])
        default_tax_rate = st.number_input("Default Tax Rate (%)", min_value=0.0, max_value=30.0, value=10.0)
        payment_terms = st.selectbox("Default Payment Terms", ["Net 15", "Net 30", "Net 60", "Due on Receipt"])
        invoice_prefix = st.text_input("Invoice Number Prefix", "INV")
    
    # Email Templates
    st.subheader("📧 Email Templates")
    
    template_type = st.selectbox("Template Type", 
                                ["Invoice Delivery", "Payment Reminder", "Overdue Notice", "Thank You"])
    
    if template_type == "Invoice Delivery":
        template_content = """
Subject: Invoice {invoice_number} from {company_name}

Dear {customer_name},

Please find attached invoice {invoice_number} for ${total_amount}.

Payment is due by {due_date}.

Best regards,
{company_name}
        """
    elif template_type == "Payment Reminder":
        template_content = """
Subject: Payment Reminder - Invoice {invoice_number}

Dear {customer_name},

This is a friendly reminder that invoice {invoice_number} for ${total_amount} is due on {due_date}.

Please process payment at your earliest convenience.

Best regards,
{company_name}
        """
    else:
        template_content = "Template content for " + template_type
    
    edited_template = st.text_area("Template Content", template_content, height=200)
    
    if st.button("Save Template"):
        st.success(f"{template_type} template saved!")
    
    # Integration Settings
    st.subheader("🔗 Integrations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Accounting Software:**")
        accounting_software = st.selectbox("Select Software", ["None", "QuickBooks", "Xero", "FreshBooks", "Sage"])
        if accounting_software != "None":
            api_key = st.text_input("API Key", type="password")
            sync_enabled = st.checkbox("Enable Auto Sync")
    
    with col2:
        st.write("**Payment Gateways:**")
        payment_gateway = st.selectbox("Primary Gateway", ["Stripe", "PayPal", "Square", "Authorize.Net"])
        webhook_url = st.text_input("Webhook URL")
        test_mode = st.checkbox("Test Mode", value=True)
    
    # Notification Settings
    st.subheader("Notification Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Email Notifications:**")
        notify_new_invoice = st.checkbox("New invoice created", value=True)
        notify_payment_received = st.checkbox("Payment received", value=True)
        notify_overdue = st.checkbox("Invoice overdue", value=True)
        
    with col2:
        st.write("**SMS Notifications:**")
        sms_enabled = st.checkbox("Enable SMS notifications")
        if sms_enabled:
            phone_number = st.text_input("Notification Phone Number")
            sms_overdue_only = st.checkbox("SMS for overdue invoices only", value=True)
    
    # Security Settings
    st.subheader("Security Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Access Control:**")
        require_2fa = st.checkbox("Require Two-Factor Authentication")
        session_timeout = st.selectbox("Session Timeout", ["30 minutes", "1 hour", "4 hours", "8 hours"])
        
    with col2:
        st.write("**Data Backup:**")
        auto_backup = st.checkbox("Enable automatic backups", value=True)
        backup_frequency = st.selectbox("Backup Frequency", ["Daily", "Weekly", "Monthly"])
    
    # Save Settings
    if st.button("Save All Settings", type="primary"):
        st.success("All settings saved successfully!")
        
    # Export/Import Settings
    st.subheader("Data Management")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Export Data"):
            st.success("Data exported successfully!")
    
    with col2:
        uploaded_file = st.file_uploader("Import Data", type=['json', 'csv'])
        if uploaded_file and st.button("Import"):
            st.success("Data imported successfully!")
    
    with col3:
        if st.button("Reset All Data"):
            st.error("All data has been reset! (Demo)")
