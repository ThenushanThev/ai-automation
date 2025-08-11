import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def show_payment_processing(system):
    st.header("💳 Payment Processing")
    
    # Payment summary
    payments = st.session_state.payments
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        completed_payments = [p for p in payments if p['status'] == 'Completed']
        total_received = sum(p['amount'] for p in completed_payments)
        st.metric("Total Received", f"${total_received:,.2f}")
    
    with col2:
        processing_payments = [p for p in payments if p['status'] == 'Processing']
        st.metric("Processing", len(processing_payments))
    
    with col3:
        failed_payments = [p for p in payments if p['status'] == 'Failed']
        st.metric("Failed Payments", len(failed_payments))
    
    # Payment methods chart
    st.subheader("Payment Methods Distribution")
    payment_methods = pd.Series([p['payment_method'] for p in payments]).value_counts()
    fig, ax = plt.subplots(figsize=(10, 6))
    payment_methods.plot(kind='bar', ax=ax, color=['#007bff', '#28a745', '#ffc107', '#dc3545'])
    ax.set_title('Payment Methods Used')
    ax.set_xlabel('Payment Method')
    ax.set_ylabel('Number of Payments')
    plt.xticks(rotation=45)
    st.pyplot(fig)
    
    # Recent payments
    st.subheader("Recent Payments")
    payments_df = pd.DataFrame(payments)
    payments_df['payment_date'] = pd.to_datetime(payments_df['payment_date']).dt.strftime('%Y-%m-%d')
    payments_df['amount'] = payments_df['amount'].apply(lambda x: f"${x:,.2f}")
    
    st.dataframe(payments_df.sort_values('payment_date', ascending=False), use_container_width=True)
    
    # Payment processing tools
    st.subheader("Payment Processing Tools")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Process Manual Payment")
        invoice_id = st.selectbox("Select Invoice", [inv['invoice_id'] for inv in st.session_state.invoices])
        payment_amount = st.number_input("Payment Amount", min_value=0.0, step=0.01)
        payment_method = st.selectbox("Payment Method", ["Credit Card", "Bank Transfer", "PayPal", "Check", "Cash"])
        
        if st.button("Process Payment"):
            # Add payment to system
            new_payment = {
                "payment_id": f"PAY-{datetime.now().year}-{len(payments) + 2001}",
                "invoice_id": invoice_id,
                "amount": payment_amount,
                "payment_date": datetime.now(),
                "payment_method": payment_method,
                "status": "Completed"
            }
            
            st.session_state.payments.append(new_payment)
            
            # Update invoice status
            for invoice in st.session_state.invoices:
                if invoice['invoice_id'] == invoice_id:
                    invoice['status'] = 'Paid'
                    break
            
            st.success(f"Payment processed successfully! Payment ID: {new_payment['payment_id']}")
    
    with col2:
        st.markdown("### Automated Payment Setup")
        st.write("Configure automatic payment processing:")
        
        auto_payment_enabled = st.checkbox("Enable Auto-Payment Processing")
        retry_failed_payments = st.checkbox("Auto-retry Failed Payments")
        send_payment_confirmations = st.checkbox("Send Payment Confirmations", value=True)
        
        payment_gateway = st.selectbox("Primary Payment Gateway", ["Stripe", "PayPal", "Square", "Authorize.Net"])
        
        if st.button("Save Settings"):
            st.success("Payment settings saved!")
