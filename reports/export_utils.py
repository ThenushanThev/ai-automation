"""
Export Utilities

This module contains utilities for exporting reports in various formats
including PDF, CSV, Excel, and more.
"""

import pandas as pd
import tempfile
import base64
from io import BytesIO
import streamlit as st
from datetime import datetime
import json

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False
    st.warning("FPDF not available. PDF export will be limited.")

class PDFReportGenerator:
    """Generate PDF reports"""
    def __init__(self):
        if FPDF_AVAILABLE:
            self.pdf = FPDF()
        else:
            self.pdf = None
    
    def create_pdf_report(self, report_type, data_summary):
        """Create a PDF report"""
        if not FPDF_AVAILABLE:
            st.error("PDF generation not available. Please install fpdf2: pip install fpdf2")
            return None
        
        self.pdf.add_page()
        self.pdf.set_font('Arial', 'B', 16)
        
        # Title
        self.pdf.cell(0, 10, f'{report_type} Report - {datetime.now().strftime("%Y-%m-%d")}', 0, 1, 'C')
        self.pdf.ln(10)
        
        # Add content
        self.pdf.set_font('Arial', '', 12)
        for key, value in data_summary.items():
            self.pdf.cell(0, 10, f'{key}: {value}', 0, 1)
        
        # Save to temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        self.pdf.output(temp_file.name)
        return temp_file.name

class ExcelExporter:
    """Export data to Excel format"""
    
    @staticmethod
    def create_excel_report(data_dict, filename="report.xlsx"):
        """Create an Excel file with multiple sheets"""
        output = BytesIO()
        
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            for sheet_name, data in data_dict.items():
                if isinstance(data, pd.DataFrame):
                    data.to_excel(writer, sheet_name=sheet_name, index=False)
                else:
                    # Convert to DataFrame if it's not already
                    pd.DataFrame(data).to_excel(writer, sheet_name=sheet_name, index=False)
        
        return output.getvalue()
    
    @staticmethod
    def download_excel_button(data_dict, filename="report.xlsx", button_text="Download Excel Report"):
        """Create a download button for Excel file"""
        excel_data = ExcelExporter.create_excel_report(data_dict, filename)
        
        st.download_button(
            label=button_text,
            data=excel_data,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

class CSVExporter:
    """Export data to CSV format"""
    
    @staticmethod
    def create_csv_download(dataframe, filename="data.csv", button_text="Download CSV"):
        """Create a CSV download button"""
        csv = dataframe.to_csv(index=False)
        
        st.download_button(
            label=button_text,
            data=csv,
            file_name=filename,
            mime="text/csv"
        )
    
    @staticmethod
    def create_multiple_csv_download(data_dict):
        """Create download buttons for multiple CSV files"""
        for name, data in data_dict.items():
            if isinstance(data, pd.DataFrame):
                CSVExporter.create_csv_download(
                    data, 
                    f"{name.lower().replace(' ', '_')}.csv",
                    f"Download {name} CSV"
                )

class JSONExporter:
    """Export data to JSON format"""
    
    @staticmethod
    def create_json_download(data, filename="data.json", button_text="Download JSON"):
        """Create a JSON download button"""
        if isinstance(data, pd.DataFrame):
            json_data = data.to_json(orient='records', indent=2)
        else:
            json_data = json.dumps(data, indent=2, default=str)
        
        st.download_button(
            label=button_text,
            data=json_data,
            file_name=filename,
            mime="application/json"
        )

class ReportExporter:
    """Main class for handling report exports"""
    
    def __init__(self):
        self.pdf_generator = PDFReportGenerator()
    
    def export_dashboard_data(self, sales_data=None, financial_data=None, operational_data=None):
        """Export all dashboard data in multiple formats"""
        st.subheader("📥 Export Options")
        
        export_format = st.selectbox(
            "Choose export format:",
            ["CSV", "Excel", "JSON", "PDF Summary"]
        )
        
        col1, col2 = st.columns(2)
        
        if export_format == "CSV":
            with col1:
                if sales_data is not None:
                    CSVExporter.create_csv_download(sales_data, "sales_data.csv", "📊 Download Sales CSV")
                if financial_data is not None:
                    CSVExporter.create_csv_download(financial_data, "financial_data.csv", "💰 Download Financial CSV")
            
            with col2:
                if operational_data is not None:
                    CSVExporter.create_csv_download(operational_data, "operational_data.csv", "⚙️ Download Operational CSV")
        
        elif export_format == "Excel":
            data_dict = {}
            if sales_data is not None:
                data_dict["Sales Data"] = sales_data
            if financial_data is not None:
                data_dict["Financial Data"] = financial_data
            if operational_data is not None:
                data_dict["Operational Data"] = operational_data
            
            if data_dict:
                ExcelExporter.download_excel_button(
                    data_dict, 
                    f"business_report_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    "📊 Download Complete Excel Report"
                )
        
        elif export_format == "JSON":
            with col1:
                if sales_data is not None:
                    JSONExporter.create_json_download(sales_data, "sales_data.json", "📊 Download Sales JSON")
                if financial_data is not None:
                    JSONExporter.create_json_download(financial_data, "financial_data.json", "💰 Download Financial JSON")
            
            with col2:
                if operational_data is not None:
                    JSONExporter.create_json_download(operational_data, "operational_data.json", "⚙️ Download Operational JSON")
        
        elif export_format == "PDF Summary":
            if st.button("📄 Generate PDF Summary Report"):
                summary_data = {}
                
                if sales_data is not None:
                    summary_data.update({
                        "Total Sales": f"${sales_data['sales_amount'].sum():,.0f}",
                        "Average Daily Sales": f"${sales_data['sales_amount'].mean():,.0f}",
                        "Total Units Sold": f"{sales_data['units_sold'].sum():,}",
                    })
                
                if financial_data is not None:
                    summary_data.update({
                        "Total Revenue": f"${financial_data['revenue'].sum():,.0f}",
                        "Total Profit": f"${financial_data['profit'].sum():,.0f}",
                        "Avg Operating Margin": f"{financial_data['operating_margin'].mean():.1f}%",
                    })
                
                if operational_data is not None:
                    summary_data.update({
                        "Avg Efficiency Score": f"{operational_data['efficiency_score'].mean():.1f}%",
                        "Total Employees": f"{operational_data['employee_count'].sum()}",
                        "Avg Budget Utilization": f"{operational_data['budget_utilization'].mean():.1f}%",
                    })
                
                if summary_data:
                    pdf_path = self.pdf_generator.create_pdf_report("Business Summary", summary_data)
                    
                    if pdf_path:
                        with open(pdf_path, "rb") as pdf_file:
                            st.download_button(
                                "📄 Download PDF Report",
                                pdf_file.read(),
                                f"business_summary_{datetime.now().strftime('%Y%m%d')}.pdf",
                                "application/pdf"
                            )
                else:
                    st.warning("No data available to generate PDF summary.")

class EmailReporter:
    """Send reports via email"""
    
    @staticmethod
    def send_report_email(to_email, subject, report_data, smtp_config=None):
        """Send report via email (requires SMTP configuration)"""
        # This would require proper SMTP configuration
        # For now, just show the structure
        st.info("Email functionality requires SMTP server configuration.")
        st.write("Report data prepared for email:", report_data.keys() if isinstance(report_data, dict) else type(report_data))

def get_export_options():
    """Get available export options"""
    return {
        "formats": ["CSV", "Excel", "JSON", "PDF"],
        "features": [
            "Multiple sheet Excel export",
            "Individual CSV downloads", 
            "JSON data export",
            "PDF summary reports",
            "Batch download options"
        ]
    }
