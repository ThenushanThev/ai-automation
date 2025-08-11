"""
Reports Package

This package contains all the components for the AI-powered report generation system:
- report_generator.py: Main report generator with Streamlit UI
- advanced_analytics.py: Advanced analytics and data processing
- data_sources.py: Data source management utilities  
- visualization.py: Chart and graph utilities
- export_utils.py: PDF and CSV export functionality
"""

from .data_sources import DataSource, SQLiteDataSource, CSVDataSource, APIDataSource, ExcelDataSource, JSONDataSource
from .visualization import ChartGenerator, DashboardUtils, ReportStyling
from .export_utils import ReportExporter, PDFReportGenerator

__version__ = "1.0.0"
__author__ = "Task Automation System"

__all__ = [
    'DataSource',
    'SQLiteDataSource',
    'CSVDataSource', 
    'APIDataSource',
    'ExcelDataSource',
    'JSONDataSource',
    'ChartGenerator',
    'DashboardUtils', 
    'ReportStyling',
    'ReportExporter',
    'PDFReportGenerator'
]
