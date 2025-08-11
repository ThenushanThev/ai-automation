import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime, timedelta
import random
import tempfile
import sys
import os

# Add the current directory to the path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

# Try relative imports first, fallback to direct imports
try:
    from .data_sources import DataSource, SQLiteDataSource, CSVDataSource, APIDataSource, ExcelDataSource, JSONDataSource
    from .visualization import ChartGenerator, DashboardUtils, ReportStyling
    from .export_utils import ReportExporter, PDFReportGenerator
except ImportError:
    # Fallback to direct imports when running the file directly
    from data_sources import DataSource, SQLiteDataSource, CSVDataSource, APIDataSource, ExcelDataSource, JSONDataSource
    from visualization import ChartGenerator, DashboardUtils, ReportStyling
    from export_utils import ReportExporter, PDFReportGenerator

# Configure Streamlit page
st.set_page_config(page_title="AI Report Generator", layout="wide", initial_sidebar_state="expanded")

# Apply report styling
ReportStyling.apply_report_styling()

class ReportGenerator:
    """Main report generator class"""
    def __init__(self):
        self.data_sources = {}
        self.reports = {}
    
    def add_data_source(self, data_source):
        self.data_sources[data_source.name] = data_source
    
    def generate_sample_data(self):
        """Generate sample business data for demonstration"""
        np.random.seed(42)
        
        # Generate sales data
        dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
        sales_data = []
        
        for date in dates:
            # Simulate seasonal trends
            base_sales = 1000 + np.sin(date.timetuple().tm_yday / 365 * 2 * np.pi) * 200
            daily_sales = max(0, np.random.normal(base_sales, 150))
            
            sales_data.append({
                'date': date,
                'sales_amount': round(daily_sales, 2),
                'region': np.random.choice(['North', 'South', 'East', 'West']),
                'product_category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Books', 'Sports']),
                'salesperson': np.random.choice(['Alice', 'Bob', 'Charlie', 'Diana', 'Eve']),
                'units_sold': np.random.randint(1, 50),
                'customer_satisfaction': np.random.uniform(3.0, 5.0)
            })
        
        sales_df = pd.DataFrame(sales_data)
        
        # Generate financial data
        months = pd.date_range(start='2024-01-01', end='2024-12-31', freq='M')
        financial_data = []
        
        for month in months:
            revenue = np.random.uniform(50000, 150000)
            expenses = revenue * np.random.uniform(0.6, 0.8)
            
            financial_data.append({
                'month': month,
                'revenue': round(revenue, 2),
                'expenses': round(expenses, 2),
                'profit': round(revenue - expenses, 2),
                'operating_margin': round((revenue - expenses) / revenue * 100, 2)
            })
        
        financial_df = pd.DataFrame(financial_data)
        
        # Generate operational data
        operational_data = []
        for i in range(100):
            operational_data.append({
                'department': np.random.choice(['Sales', 'Marketing', 'HR', 'IT', 'Finance']),
                'efficiency_score': np.random.uniform(70, 100),
                'employee_count': np.random.randint(5, 50),
                'budget_utilization': np.random.uniform(60, 95),
                'project_completion_rate': np.random.uniform(80, 100)
            })
        
        operational_df = pd.DataFrame(operational_data)
        
        return sales_df, financial_df, operational_df
    
    def create_sales_report(self, sales_data):
        """Generate comprehensive sales performance report"""
        st.markdown('<div class="report-header"><h2>📊 Sales Performance Report</h2></div>', unsafe_allow_html=True)
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        total_sales = sales_data['sales_amount'].sum()
        avg_daily_sales = sales_data['sales_amount'].mean()
        total_units = sales_data['units_sold'].sum()
        avg_satisfaction = sales_data['customer_satisfaction'].mean()
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">${total_sales:,.0f}</p>
                <p class="metric-label">Total Sales</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">${avg_daily_sales:,.0f}</p>
                <p class="metric-label">Avg Daily Sales</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">{total_units:,}</p>
                <p class="metric-label">Units Sold</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">{avg_satisfaction:.1f}/5.0</p>
                <p class="metric-label">Customer Satisfaction</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Sales trend over time
            sales_monthly = sales_data.groupby(sales_data['date'].dt.to_period('M'))['sales_amount'].sum().reset_index()
            sales_monthly['date'] = sales_monthly['date'].astype(str)
            
            fig_trend = px.line(sales_monthly, x='date', y='sales_amount',
                              title='Monthly Sales Trend',
                              labels={'sales_amount': 'Sales Amount ($)', 'date': 'Month'})
            fig_trend.update_layout(height=400)
            st.plotly_chart(fig_trend, use_container_width=True)
        
        with col2:
            # Sales by region
            region_sales = sales_data.groupby('region')['sales_amount'].sum().reset_index()
            fig_region = px.pie(region_sales, values='sales_amount', names='region',
                              title='Sales Distribution by Region')
            fig_region.update_layout(height=400)
            st.plotly_chart(fig_region, use_container_width=True)
        
        col3, col4 = st.columns(2)
        
        with col3:
            # Top performing products
            product_sales = sales_data.groupby('product_category')['sales_amount'].sum().sort_values(ascending=True)
            fig_products = px.bar(x=product_sales.values, y=product_sales.index,
                                orientation='h', title='Sales by Product Category',
                                labels={'x': 'Sales Amount ($)', 'y': 'Product Category'})
            fig_products.update_layout(height=400)
            st.plotly_chart(fig_products, use_container_width=True)
        
        with col4:
            # Salesperson performance
            salesperson_perf = sales_data.groupby('salesperson').agg({
                'sales_amount': 'sum',
                'customer_satisfaction': 'mean'
            }).reset_index()
            
            fig_perf = px.scatter(salesperson_perf, x='sales_amount', y='customer_satisfaction',
                                size='sales_amount', hover_name='salesperson',
                                title='Salesperson Performance',
                                labels={'sales_amount': 'Total Sales ($)', 
                                       'customer_satisfaction': 'Avg Customer Satisfaction'})
            fig_perf.update_layout(height=400)
            st.plotly_chart(fig_perf, use_container_width=True)
    
    def create_financial_report(self, financial_data):
        """Generate financial performance report"""
        st.markdown('<div class="report-header"><h2>💰 Financial Performance Report</h2></div>', unsafe_allow_html=True)
        
        # Financial metrics
        col1, col2, col3, col4 = st.columns(4)
        
        total_revenue = financial_data['revenue'].sum()
        total_expenses = financial_data['expenses'].sum()
        total_profit = financial_data['profit'].sum()
        avg_margin = financial_data['operating_margin'].mean()
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">${total_revenue:,.0f}</p>
                <p class="metric-label">Total Revenue</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">${total_expenses:,.0f}</p>
                <p class="metric-label">Total Expenses</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">${total_profit:,.0f}</p>
                <p class="metric-label">Net Profit</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">{avg_margin:.1f}%</p>
                <p class="metric-label">Avg Operating Margin</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Financial charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Revenue vs Expenses trend
            financial_data['month_str'] = financial_data['month'].dt.strftime('%Y-%m')
            
            fig_fin = go.Figure()
            fig_fin.add_trace(go.Scatter(x=financial_data['month_str'], y=financial_data['revenue'],
                                       mode='lines+markers', name='Revenue', line=dict(color='green')))
            fig_fin.add_trace(go.Scatter(x=financial_data['month_str'], y=financial_data['expenses'],
                                       mode='lines+markers', name='Expenses', line=dict(color='red')))
            fig_fin.add_trace(go.Scatter(x=financial_data['month_str'], y=financial_data['profit'],
                                       mode='lines+markers', name='Profit', line=dict(color='blue')))
            
            fig_fin.update_layout(title='Financial Performance Trend', xaxis_title='Month',
                                yaxis_title='Amount ($)', height=400)
            st.plotly_chart(fig_fin, use_container_width=True)
        
        with col2:
            # Operating margin trend
            fig_margin = px.line(financial_data, x='month_str', y='operating_margin',
                               title='Operating Margin Trend',
                               labels={'operating_margin': 'Operating Margin (%)', 'month_str': 'Month'})
            fig_margin.update_layout(height=400)
            st.plotly_chart(fig_margin, use_container_width=True)
    
    def create_operational_report(self, operational_data):
        """Generate operational dashboard"""
        st.markdown('<div class="report-header"><h2>⚙️ Operational Dashboard</h2></div>', unsafe_allow_html=True)
        
        # Operational metrics
        col1, col2, col3, col4 = st.columns(4)
        
        avg_efficiency = operational_data['efficiency_score'].mean()
        total_employees = operational_data['employee_count'].sum()
        avg_budget_util = operational_data['budget_utilization'].mean()
        avg_completion = operational_data['project_completion_rate'].mean()
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">{avg_efficiency:.1f}%</p>
                <p class="metric-label">Avg Efficiency Score</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">{total_employees}</p>
                <p class="metric-label">Total Employees</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">{avg_budget_util:.1f}%</p>
                <p class="metric-label">Avg Budget Utilization</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <p class="metric-value">{avg_completion:.1f}%</p>
                <p class="metric-label">Avg Project Completion</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Operational charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Department efficiency comparison
            dept_metrics = operational_data.groupby('department').agg({
                'efficiency_score': 'mean',
                'budget_utilization': 'mean',
                'project_completion_rate': 'mean'
            }).reset_index()
            
            fig_dept = px.bar(dept_metrics, x='department', y='efficiency_score',
                            title='Department Efficiency Scores',
                            labels={'efficiency_score': 'Efficiency Score (%)', 'department': 'Department'})
            fig_dept.update_layout(height=400)
            st.plotly_chart(fig_dept, use_container_width=True)
        
        with col2:
            # Budget utilization vs Project completion
            fig_scatter = px.scatter(operational_data, x='budget_utilization', y='project_completion_rate',
                                   color='department', size='employee_count',
                                   title='Budget Utilization vs Project Completion',
                                   labels={'budget_utilization': 'Budget Utilization (%)',
                                          'project_completion_rate': 'Project Completion Rate (%)'})
            fig_scatter.update_layout(height=400)
            st.plotly_chart(fig_scatter, use_container_width=True)

# Main application
def main():
    st.title("🤖 AI-Powered Report Generation System")
    st.markdown("### Automatically generate comprehensive business reports from multiple data sources")
    
    # Initialize report generator
    report_gen = ReportGenerator()
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose Report Type", 
                               ["Dashboard Overview", "Sales Performance", "Financial Analysis", 
                                "Operational Metrics", "Custom Reports", "Data Sources"])
    
    # Generate sample data
    if 'sample_data_generated' not in st.session_state:
        with st.spinner("Generating sample business data..."):
            sales_data, financial_data, operational_data = report_gen.generate_sample_data()
            st.session_state.sales_data = sales_data
            st.session_state.financial_data = financial_data
            st.session_state.operational_data = operational_data
            st.session_state.sample_data_generated = True
    
    # Route to different pages
    if page == "Dashboard Overview":
        st.markdown("## 📊 Executive Dashboard")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📈 Generate Sales Report", type="primary"):
                st.session_state.current_report = "sales"
        
        with col2:
            if st.button("💰 Generate Financial Report", type="primary"):
                st.session_state.current_report = "financial"
        
        with col3:
            if st.button("⚙️ Generate Operational Report", type="primary"):
                st.session_state.current_report = "operational"
        
        # Display selected report
        if 'current_report' in st.session_state:
            if st.session_state.current_report == "sales":
                report_gen.create_sales_report(st.session_state.sales_data)
            elif st.session_state.current_report == "financial":
                report_gen.create_financial_report(st.session_state.financial_data)
            elif st.session_state.current_report == "operational":
                report_gen.create_operational_report(st.session_state.operational_data)
    
    elif page == "Sales Performance":
        report_gen.create_sales_report(st.session_state.sales_data)
        
        # Export options
        st.markdown("### Export Options")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Download Sales Data as CSV"):
                csv = st.session_state.sales_data.to_csv(index=False)
                st.download_button("Download CSV", csv, "sales_report.csv", "text/csv")
        
        with col2:
            if st.button("Generate PDF Report"):
                pdf_gen = PDFReportGenerator()
                summary = {
                    "Total Sales": f"${st.session_state.sales_data['sales_amount'].sum():,.0f}",
                    "Average Daily Sales": f"${st.session_state.sales_data['sales_amount'].mean():,.0f}",
                    "Total Units Sold": f"{st.session_state.sales_data['units_sold'].sum():,}",
                    "Customer Satisfaction": f"{st.session_state.sales_data['customer_satisfaction'].mean():.1f}/5.0"
                }
                pdf_path = pdf_gen.create_pdf_report("Sales Performance", summary)
                
                with open(pdf_path, "rb") as pdf_file:
                    st.download_button("Download PDF", pdf_file.read(), "sales_report.pdf", "application/pdf")
    
    elif page == "Financial Analysis":
        report_gen.create_financial_report(st.session_state.financial_data)
        
        # Export options
        st.markdown("### Export Options")
        if st.button("Download Financial Data as CSV"):
            csv = st.session_state.financial_data.to_csv(index=False)
            st.download_button("Download CSV", csv, "financial_report.csv", "text/csv")
    
    elif page == "Operational Metrics":
        report_gen.create_operational_report(st.session_state.operational_data)
        
        # Export options  
        st.markdown("### Export Options")
        if st.button("Download Operational Data as CSV"):
            csv = st.session_state.operational_data.to_csv(index=False)
            st.download_button("Download CSV", csv, "operational_report.csv", "text/csv")
    
    elif page == "Custom Reports":
        st.markdown("## 🛠️ Custom Report Builder")
        
        # Report configuration
        col1, col2 = st.columns(2)
        
        with col1:
            report_name = st.text_input("Report Name", "Custom Business Report")
            date_range = st.date_input("Date Range", 
                                     value=[datetime.now() - timedelta(days=30), datetime.now()])
        
        with col2:
            data_sources = st.multiselect("Select Data Sources", 
                                        ["Sales Data", "Financial Data", "Operational Data"],
                                        default=["Sales Data"])
            chart_types = st.multiselect("Chart Types to Include",
                                       ["Line Chart", "Bar Chart", "Pie Chart", "Scatter Plot"],
                                       default=["Line Chart", "Bar Chart"])
        
        if st.button("Generate Custom Report", type="primary"):
            st.success(f"Generating {report_name}...")
            
            # Show selected data based on user choices
            if "Sales Data" in data_sources:
                st.markdown("### Sales Data Analysis")
                # Filter data by date range if needed
                filtered_sales = st.session_state.sales_data
                st.dataframe(filtered_sales.head())
            
            if "Financial Data" in data_sources:
                st.markdown("### Financial Data Analysis")
                st.dataframe(st.session_state.financial_data.head())
            
            if "Operational Data" in data_sources:
                st.markdown("### Operational Data Analysis")
                st.dataframe(st.session_state.operational_data.head())
    
    elif page == "Data Sources":
        st.markdown("## 🔗 Data Source Management")
        
        # Data source configuration
        st.markdown("### Configure Data Sources")
        
        with st.expander("Add CSV Data Source"):
            csv_name = st.text_input("Data Source Name", "CSV Source")
            uploaded_file = st.file_uploader("Upload CSV File", type=['csv'])
            
            if uploaded_file and st.button("Add CSV Source"):
                # Save uploaded file temporarily
                temp_path = f"temp_{uploaded_file.name}"
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                csv_source = CSVDataSource(csv_name, temp_path)
                report_gen.add_data_source(csv_source)
                st.success(f"Added CSV data source: {csv_name}")
        
        with st.expander("Add API Data Source"):
            api_name = st.text_input("API Source Name", "API Source")
            api_url = st.text_input("API URL", "https://api.example.com/data")
            api_headers = st.text_area("Headers (JSON format)", '{"Authorization": "Bearer your_token"}')
            
            if st.button("Add API Source"):
                try:
                    headers = json.loads(api_headers) if api_headers else {}
                    api_source = APIDataSource(api_name, api_url, headers)
                    report_gen.add_data_source(api_source)
                    st.success(f"Added API data source: {api_name}")
                except json.JSONDecodeError:
                    st.error("Invalid JSON format for headers")
        
        # Display current data sources
        st.markdown("### Current Data Sources")
        if report_gen.data_sources:
            for name, source in report_gen.data_sources.items():
                st.markdown(f"""
                <div class="data-source-card">
                    <strong>{name}</strong> ({source.source_type})
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No additional data sources configured. Using sample data.")
    

if __name__ == "__main__":
    main()
