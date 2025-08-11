import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

def show_dashboard(system):
    st.header("Dashboard Overview")
    
    # Key metrics
    invoices = st.session_state.invoices
    payments = st.session_state.payments
    
    # Calculate metrics
    total_invoiced = sum(inv['amount'] * 1.1 for inv in invoices)  # Including tax
    total_paid = sum(pay['amount'] for pay in payments if pay['status'] == 'Completed')
    pending_amount = sum(inv['amount'] * 1.1 for inv in invoices if inv['status'] == 'Pending')
    overdue_amount = sum(inv['amount'] * 1.1 for inv in invoices if inv['status'] == 'Overdue')
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Invoiced", f"${total_invoiced:,.2f}", "8.5%")
    
    with col2:
        st.metric("Total Paid", f"${total_paid:,.2f}", "12.3%")
    
    with col3:
        st.metric("Pending Payments", f"${pending_amount:,.2f}", "-2.1%")
    
    with col4:
        st.metric("Overdue Amount", f"${overdue_amount:,.2f}", "⚠️")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Invoice Status Distribution")
        status_counts = pd.Series([inv['status'] for inv in invoices]).value_counts()
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = ['#28a745', '#ffc107', '#dc3545', '#6c757d']
        ax.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%', colors=colors)
        ax.set_title('Invoice Status Distribution')
        st.pyplot(fig)
    
    with col2:
        st.subheader("Monthly Revenue Trend")
        # Generate monthly data
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        revenue = [45000, 52000, 48000, 61000, 58000, 67000]
        
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(months, revenue, marker='o', linewidth=2, markersize=8)
        ax.set_title('Monthly Revenue Trend')
        ax.set_ylabel('Revenue ($)')
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    
    # Recent activities
    st.subheader("Recent Activities")
    activities = [
        {"time": "2 hours ago", "action": "Invoice INV-2024-1018 sent to TechCorp Inc.", "type": "invoice"},
        {"time": "5 hours ago", "action": "Payment received for INV-2024-1015 ($2,500)", "type": "payment"},
        {"time": "1 day ago", "action": "AI reminder sent to Digital Solutions Ltd. (overdue)", "type": "reminder"},
        {"time": "2 days ago", "action": "Invoice INV-2024-1017 automatically generated", "type": "automation"},
        {"time": "3 days ago", "action": "Payment processed via PayPal ($1,800)", "type": "payment"}
    ]
    
    for activity in activities:
        icon = "📄" if activity["type"] == "invoice" else "💰" if activity["type"] == "payment" else "🔔" if activity["type"] == "reminder" else "🤖"
        st.write(f"{icon} **{activity['time']}** - {activity['action']}")
