import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64
import json
import re
from dataclasses import dataclass
from typing import List, Dict, Optional
import uuid

# Import modular components
from dashboard import show_dashboard
from invoice_management import show_invoice_management
from payment_processing import show_payment_processing
from ai_automation import show_ai_automation
from analytics import show_analytics
from settings import show_settings

# Page configuration
st.set_page_config(page_title="AI Invoice & Payment Processing", layout="wide", page_icon="💰")

@dataclass
class Invoice:
    invoice_id: str
    customer_name: str
    customer_email: str
    amount: float
    due_date: datetime
    status: str
    created_date: datetime
    items: List[Dict]
    tax_rate: float = 0.10
    
    @property
    def total_amount(self):
        return self.amount * (1 + self.tax_rate)

class InvoicePaymentSystem:
    def __init__(self):
        self.initialize_sample_data()
    
    def initialize_sample_data(self):
        """Initialize with sample invoice and payment data"""
        if 'invoices' not in st.session_state:
            st.session_state.invoices = self.generate_sample_invoices()
        
        if 'payments' not in st.session_state:
            st.session_state.payments = self.generate_sample_payments()
        
        if 'customers' not in st.session_state:
            st.session_state.customers = self.generate_sample_customers()
    
    def generate_sample_invoices(self):
        """Generate sample invoice data"""
        invoices = []
        customers = ["TechCorp Inc.", "Digital Solutions Ltd.", "WebDev Agency", "CloudFirst Co.", "DataTech Systems"]
        emails = ["billing@techcorp.com", "accounts@digitalsol.com", "pay@webdev.com", "billing@cloudfirst.com", "invoices@datatech.com"]
        
        for i in range(20):
            invoice_id = f"INV-{2024}-{1000 + i}"
            customer = customers[i % len(customers)]
            email = emails[i % len(emails)]
            
            # Random invoice data
            base_amount = np.random.uniform(500, 5000)
            items = [
                {"description": "Web Development Services", "quantity": 1, "rate": base_amount * 0.6},
                {"description": "UI/UX Design", "quantity": 1, "rate": base_amount * 0.3},
                {"description": "Project Management", "quantity": 1, "rate": base_amount * 0.1}
            ]
            
            status_options = ["Paid", "Pending", "Overdue", "Draft"]
            status_weights = [0.4, 0.3, 0.2, 0.1]
            status = np.random.choice(status_options, p=status_weights)
            
            created_date = datetime.now() - timedelta(days=np.random.randint(1, 90))
            due_date = created_date + timedelta(days=30)
            
            invoices.append({
                "invoice_id": invoice_id,
                "customer_name": customer,
                "customer_email": email,
                "amount": base_amount,
                "due_date": due_date,
                "status": status,
                "created_date": created_date,
                "items": items,
                "tax_rate": 0.10
            })
        
        return invoices
    
    def generate_sample_payments(self):
        """Generate sample payment data"""
        payments = []
        payment_methods = ["Credit Card", "Bank Transfer", "PayPal", "Check"]
        
        for i in range(15):
            payment_id = f"PAY-{2024}-{2000 + i}"
            invoice_id = f"INV-{2024}-{1000 + i}"
            amount = np.random.uniform(500, 5000)
            
            payments.append({
                "payment_id": payment_id,
                "invoice_id": invoice_id,
                "amount": amount,
                "payment_date": datetime.now() - timedelta(days=np.random.randint(1, 60)),
                "payment_method": np.random.choice(payment_methods),
                "status": np.random.choice(["Completed", "Processing", "Failed"], p=[0.8, 0.15, 0.05])
            })
        
        return payments
    
    def generate_sample_customers(self):
        """Generate sample customer data"""
        return [
            {"name": "TechCorp Inc.", "email": "billing@techcorp.com", "phone": "+1-555-0101", "address": "123 Tech St, Silicon Valley, CA"},
            {"name": "Digital Solutions Ltd.", "email": "accounts@digitalsol.com", "phone": "+1-555-0102", "address": "456 Digital Ave, Austin, TX"},
            {"name": "WebDev Agency", "email": "pay@webdev.com", "phone": "+1-555-0103", "address": "789 Code Blvd, Seattle, WA"},
            {"name": "CloudFirst Co.", "email": "billing@cloudfirst.com", "phone": "+1-555-0104", "address": "321 Cloud Dr, Denver, CO"},
            {"name": "DataTech Systems", "email": "invoices@datatech.com", "phone": "+1-555-0105", "address": "654 Data Ln, Boston, MA"}
        ]

def main():
    st.title("🤖 AI Invoice & Payment Processing System")
    st.markdown("Automate invoicing, payment tracking, and customer communication with AI-powered features")
    
    # Initialize the system
    system = InvoicePaymentSystem()
    
    # Create tabs for different functionalities
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "Dashboard", 
        "Invoice Management", 
        "Payment Processing", 
        "AI Automation", 
        "Analytics", 
        "Settings"
    ])
    
    with tab1:
        show_dashboard(system)
    
    with tab2:
        show_invoice_management(system)
    
    with tab3:
        show_payment_processing(system)
    
    with tab4:
        show_ai_automation(system)
    
    with tab5:
        show_analytics(system)
    
    with tab6:
        show_settings(system)










if __name__ == "__main__":
    main()
