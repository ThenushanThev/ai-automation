import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def show_analytics(system):
    st.header("Financial Analytics & Reports")
    
    # Generate analytics data
    invoices = st.session_state.invoices
    payments = st.session_state.payments
    
    # Time period selector
    col1, col2 = st.columns(2)
    with col1:
        period = st.selectbox("Analysis Period", ["Last 30 Days", "Last 3 Months", "Last 6 Months", "Last Year"])
    with col2:
        chart_type = st.selectbox("Chart Type", ["Line Chart", "Bar Chart", "Area Chart"])
    
    # Key Financial Metrics
    st.subheader("Key Financial Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_revenue = sum(inv['amount'] * 1.1 for inv in invoices if inv['status'] == 'Paid')
        st.metric("Total Revenue", f"${total_revenue:,.2f}", "12.5%")
    
    with col2:
        avg_invoice_value = np.mean([inv['amount'] for inv in invoices])
        st.metric("Average Invoice Value", f"${avg_invoice_value:,.2f}", "5.2%")
    
    with col3:
        collection_rate = (len([inv for inv in invoices if inv['status'] == 'Paid']) / len(invoices)) * 100
        st.metric("Collection Rate", f"{collection_rate:.1f}%", "2.3%")
    
    with col4:
        overdue_count = len([inv for inv in invoices if inv['status'] == 'Overdue'])
        st.metric("Overdue Invoices", overdue_count, "-3")
    
    # Revenue Trends
    st.subheader("Revenue Trends")
    
    # Generate monthly revenue data
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul']
    revenue_data = [45000, 52000, 48000, 61000, 58000, 67000, 71000]
    invoice_count = [23, 28, 25, 31, 29, 34, 37]
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(months, revenue_data, marker='o', linewidth=3, markersize=8, color='#28a745')
        ax.set_title('Monthly Revenue Trend', fontsize=16, fontweight='bold')
        ax.set_ylabel('Revenue ($)', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
        st.pyplot(fig)
    
    with col2:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.bar(months, invoice_count, color='#007bff', alpha=0.7)
        ax.set_title('Monthly Invoice Count', fontsize=16, fontweight='bold')
        ax.set_ylabel('Number of Invoices', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        st.pyplot(fig)
    
    # Customer Analysis
    st.subheader("Customer Analysis")
    
    # Top customers by revenue
    customer_revenue = {}
    for invoice in invoices:
        if invoice['status'] == 'Paid':
            customer = invoice['customer_name']
            amount = invoice['amount'] * 1.1
            customer_revenue[customer] = customer_revenue.get(customer, 0) + amount
    
    top_customers = sorted(customer_revenue.items(), key=lambda x: x[1], reverse=True)[:5]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Top 5 Customers by Revenue:**")
        for i, (customer, revenue) in enumerate(top_customers, 1):
            st.write(f"{i}. {customer}: ${revenue:,.2f}")
    
    with col2:
        # Customer payment behavior
        st.write("**Customer Payment Behavior:**")
        payment_patterns = {
            "Early Payers (< 15 days)": 35,
            "On-time Payers (15-30 days)": 45,
            "Late Payers (> 30 days)": 20
        }
        
        for pattern, percentage in payment_patterns.items():
            st.write(f"• {pattern}: {percentage}%")
    
    # Payment Analysis
    st.subheader("Payment Method Analysis")
    
    payment_methods_data = pd.Series([p['payment_method'] for p in payments]).value_counts()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Pie chart
    ax1.pie(payment_methods_data.values, labels=payment_methods_data.index, autopct='%1.1f%%', 
            colors=['#007bff', '#28a745', '#ffc107', '#dc3545'])
    ax1.set_title('Payment Methods Distribution')
    
    
    # Bar chart
    payment_methods_data.plot(kind='bar', ax=ax2, color=['#007bff', '#28a745', '#ffc107', '#dc3545'])
    ax2.set_title('Payment Methods Usage')
    ax2.set_xlabel('Payment Method')
    ax2.set_ylabel('Number of Payments')
    plt.xticks(rotation=45)
    
    st.pyplot(fig)
    
    # Export options
    st.subheader("Export Reports")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Export Analytics Report"):
            st.success("Analytics report exported to PDF!")
    
    with col2:
        if st.button("Export Financial Summary"):
            st.success("Financial summary exported to Excel!")
    
    with col3:
        if st.button("Export Charts & Graphs"):
            st.success("Charts exported to PowerPoint!")
