import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

def show_invoice_management(system):
    st.header("Invoice Management")
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("➕ Create New Invoice", type="primary"):
            st.session_state.show_create_invoice = True
    
    with col2:
        if st.button("Bulk Send Invoices"):
            st.success("Bulk send feature activated! (Demo)")
    
    with col3:
        if st.button("Generate Report"):
            st.info("Invoice report generated! (Demo)")
    
    with col4:
        if st.button("Sync with Accounting"):
            st.success("Synced with QuickBooks! (Demo)")
    
    # Create new invoice form
    if st.session_state.get('show_create_invoice', False):
        with st.expander("Create New Invoice", expanded=True):
            create_invoice_form(system)
    
    # Invoice filters
    st.subheader("Filter Invoices")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox("Status", ["All", "Pending", "Paid", "Overdue", "Draft"])
    
    with col2:
        customer_filter = st.selectbox("Customer", ["All"] + [inv['customer_name'] for inv in st.session_state.invoices])
    
    with col3:
        date_range = st.date_input("Date Range", [datetime.now() - timedelta(days=30), datetime.now()])
    
    # Display invoices
    st.subheader("Invoice List")
    invoices_df = pd.DataFrame(st.session_state.invoices)
    invoices_df['total_amount'] = invoices_df['amount'] * 1.1  # Including tax
    invoices_df['created_date'] = pd.to_datetime(invoices_df['created_date']).dt.strftime('%Y-%m-%d')
    invoices_df['due_date'] = pd.to_datetime(invoices_df['due_date']).dt.strftime('%Y-%m-%d')
    
    # Apply filters
    if status_filter != "All":
        invoices_df = invoices_df[invoices_df['status'] == status_filter]
    
    if customer_filter != "All":
        invoices_df = invoices_df[invoices_df['customer_name'] == customer_filter]
    
    # Display dataframe with actions
    display_df = invoices_df[['invoice_id', 'customer_name', 'total_amount', 'status', 'created_date', 'due_date']].copy()
    display_df['total_amount'] = display_df['total_amount'].apply(lambda x: f"${x:,.2f}")
    
    st.dataframe(display_df, use_container_width=True)
    
    # Invoice actions
    if not display_df.empty:
        selected_invoice = st.selectbox("Select Invoice for Actions", display_df['invoice_id'].tolist())
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("View Details"):
                show_invoice_details(selected_invoice, system)
        
        with col2:
            if st.button("Send Invoice"):
                st.success(f"Invoice {selected_invoice} sent! (Demo)")
        
        with col3:
            if st.button("Edit Invoice"):
                st.info(f"Editing {selected_invoice}... (Demo)")
        
        with col4:
            if st.button("Delete Invoice"):
                st.error(f"Invoice {selected_invoice} deleted! (Demo)")

def create_invoice_form(system):
    st.subheader("Create New Invoice")
    
    col1, col2 = st.columns(2)
    
    with col1:
        customer_name = st.selectbox("Customer", [c['name'] for c in st.session_state.customers])
        invoice_date = st.date_input("Invoice Date", datetime.now())
        due_date = st.date_input("Due Date", datetime.now() + timedelta(days=30))
        
    with col2:
        customer_email = st.text_input("Customer Email", 
                                     next((c['email'] for c in st.session_state.customers if c['name'] == customer_name), ""))
        tax_rate = st.number_input("Tax Rate (%)", min_value=0.0, max_value=30.0, value=10.0, step=0.5)
        currency = st.selectbox("Currency", ["USD", "EUR", "GBP", "CAD"])
    
    # Invoice items
    st.subheader("Invoice Items")
    
    if 'invoice_items' not in st.session_state:
        st.session_state.invoice_items = []
    
    # Add item form
    with st.expander("Add New Item"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            item_desc = st.text_input("Description")
        with col2:
            item_qty = st.number_input("Quantity", min_value=1, value=1)
        with col3:
            item_rate = st.number_input("Rate", min_value=0.0, value=0.0, step=0.01)
        with col4:
            if st.button("Add Item"):
                if item_desc and item_rate > 0:
                    st.session_state.invoice_items.append({
                        "description": item_desc,
                        "quantity": item_qty,
                        "rate": item_rate,
                        "amount": item_qty * item_rate
                    })
                    st.success("Item added!")
    
    # Display current items
    if st.session_state.invoice_items:
        items_df = pd.DataFrame(st.session_state.invoice_items)
        items_df['amount'] = items_df['amount'].apply(lambda x: f"${x:,.2f}")
        st.dataframe(items_df, use_container_width=True)
        
        subtotal = sum(item['quantity'] * item['rate'] for item in st.session_state.invoice_items)
        tax_amount = subtotal * (tax_rate / 100)
        total = subtotal + tax_amount
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col2:
            st.write(f"**Subtotal:** ${subtotal:,.2f}")
            st.write(f"**Tax ({tax_rate}%):** ${tax_amount:,.2f}")
        with col3:
            st.write(f"**Total:** ${total:,.2f}")
    
    # Create invoice button
    if st.button("Create Invoice", type="primary"):
        if st.session_state.invoice_items:
            new_invoice_id = f"INV-{datetime.now().year}-{len(st.session_state.invoices) + 1001}"
            
            new_invoice = {
                "invoice_id": new_invoice_id,
                "customer_name": customer_name,
                "customer_email": customer_email,
                "amount": sum(item['quantity'] * item['rate'] for item in st.session_state.invoice_items),
                "due_date": due_date,
                "status": "Draft",
                "created_date": invoice_date,
                "items": st.session_state.invoice_items.copy(),
                "tax_rate": tax_rate / 100
            }
            
            st.session_state.invoices.append(new_invoice)
            st.session_state.invoice_items = []
            st.session_state.show_create_invoice = False
            
            st.success(f"Invoice {new_invoice_id} created successfully!")
            st.balloons()
        else:
            st.error("Please add at least one item to the invoice.")

def show_invoice_details(invoice_id, system):
    invoice = next((inv for inv in st.session_state.invoices if inv['invoice_id'] == invoice_id), None)
    
    if invoice:
        with st.expander(f"Invoice Details - {invoice_id}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Customer:** {invoice['customer_name']}")
                st.write(f"**Email:** {invoice['customer_email']}")
                st.write(f"**Status:** {invoice['status']}")
                st.write(f"**Created:** {invoice['created_date'].strftime('%Y-%m-%d')}")
                
            with col2:
                st.write(f"**Due Date:** {invoice['due_date'].strftime('%Y-%m-%d')}")
                st.write(f"**Subtotal:** ${invoice['amount']:,.2f}")
                st.write(f"**Tax:** ${invoice['amount'] * invoice['tax_rate']:,.2f}")
                st.write(f"**Total:** ${invoice['amount'] * (1 + invoice['tax_rate']):,.2f}")
            
            # Items
            st.subheader("Items")
            if invoice['items']:
                items_df = pd.DataFrame(invoice['items'])
                st.dataframe(items_df, use_container_width=True)
