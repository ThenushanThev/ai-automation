# 📊 Reports Package

An organized, modular report generation system with AI-powered analytics and multi-format export capabilities.

## 🏗️ Package Structure

```
reports/
├── __init__.py              # Package initialization and exports
├── report_generator.py      # Main Streamlit application
├── data_sources.py          # Data source connectors (CSV, API, Database, etc.)
├── visualization.py         # Chart and visualization utilities
├── export_utils.py          # Export functionality (PDF, Excel, CSV, JSON)
├── advanced_analytics.py    # Advanced analytics and ML functions
├── demo.py                  # Demo script showing package usage
├── sample_reports/          # Sample report templates and examples
└── README.md               # This file
```

## 🚀 Features

### 📊 Data Sources
- **CSV Files**: Read from local or uploaded CSV files
- **Excel Files**: Support for multiple sheets and complex Excel files
- **JSON Files**: Parse JSON data structures
- **SQLite Databases**: Direct database queries
- **REST APIs**: Fetch data from web APIs with authentication
- **Real-time Streams**: Connect to live data sources

### 📈 Visualizations
- **Line Charts**: Time series and trend analysis
- **Bar Charts**: Categorical data comparison
- **Pie Charts**: Distribution visualization
- **Scatter Plots**: Correlation analysis
- **Heatmaps**: Pattern recognition
- **Gauge Charts**: KPI dashboards
- **Multi-line Charts**: Comparative analysis

### 📥 Export Options
- **PDF Reports**: Professional formatted reports
- **Excel Workbooks**: Multi-sheet exports
- **CSV Files**: Raw data exports
- **JSON Data**: Structured data export
- **Email Reports**: Automated report distribution

## 🎯 Quick Start

### 1. Run the Main Application
```bash
cd "c:\Users\Thenu\OneDrive\Desktop\Task Automation"
streamlit run reports/report_generator.py
```

### 2. Use as Python Package
```python
from reports.data_sources import CSVDataSource
from reports.visualization import ChartGenerator
from reports.export_utils import ReportExporter

# Load data
csv_source = CSVDataSource("Sales Data", "data.csv")
data = csv_source.get_data()

# Create visualizations
chart_gen = ChartGenerator()
chart = chart_gen.create_line_chart(data, 'date', 'sales', title="Sales Trend")

# Export reports
exporter = ReportExporter()
exporter.export_dashboard_data(sales_data=data)
```

### 3. Run Demo
```bash
streamlit run reports/demo.py
```

## 📚 Module Documentation

### data_sources.py
Contains classes for connecting to different data sources:
- `DataSource`: Base class for all data sources
- `CSVDataSource`: CSV file connector
- `ExcelDataSource`: Excel file connector
- `SQLiteDataSource`: SQLite database connector
- `APIDataSource`: REST API connector
- `JSONDataSource`: JSON file connector

### visualization.py
Provides visualization utilities:
- `ChartGenerator`: Create various chart types
- `DashboardUtils`: Dashboard layout utilities
- `ReportStyling`: CSS styling for reports

### export_utils.py
Handles report exports:
- `PDFReportGenerator`: Generate PDF reports
- `ExcelExporter`: Create Excel workbooks
- `CSVExporter`: CSV file exports
- `JSONExporter`: JSON data exports
- `ReportExporter`: Main export coordinator

## 🔧 Configuration

### Dependencies
- streamlit
- pandas
- numpy
- plotly
- fpdf2 (for PDF generation)
- xlsxwriter (for Excel export)
- requests (for API sources)

### Installation
```bash
pip install streamlit pandas numpy plotly fpdf2 xlsxwriter requests
```

## 🎨 Customization

### Adding New Data Sources
1. Create a new class inheriting from `DataSource`
2. Implement `connect()` and `get_data()` methods
3. Add to `__init__.py` exports

### Adding New Chart Types
1. Add static methods to `ChartGenerator` class
2. Follow the existing pattern for chart creation
3. Use plotly for interactive charts

### Adding Export Formats
1. Create new exporter class in `export_utils.py`
2. Implement format-specific export logic
3. Add to `ReportExporter` main class

## 📋 Usage Examples

### Sales Report Dashboard
```python
# Load sales data
sales_source = CSVDataSource("Sales", "sales_data.csv")
sales_data = sales_source.get_data()

# Create sales dashboard
chart_gen = ChartGenerator()

# Monthly trend
monthly_chart = chart_gen.create_line_chart(
    sales_data, 'date', 'amount', title="Monthly Sales"
)

# Regional breakdown
regional_chart = chart_gen.create_pie_chart(
    sales_data, 'amount', 'region', title="Sales by Region"
)

# Export to Excel
exporter = ReportExporter()
exporter.export_dashboard_data(sales_data=sales_data)
```

### Financial Analysis
```python
# Connect to database
db_source = SQLiteDataSource("Finance", "finance.db")
financial_data = db_source.get_data("SELECT * FROM transactions")

# Create financial charts
revenue_chart = chart_gen.create_bar_chart(
    financial_data, 'month', 'revenue', title="Monthly Revenue"
)

# Generate PDF report
pdf_gen = PDFReportGenerator()
summary = {
    "Total Revenue": f"${financial_data['revenue'].sum():,.0f}",
    "Average Monthly": f"${financial_data['revenue'].mean():,.0f}"
}
pdf_gen.create_pdf_report("Financial Summary", summary)
```

## 🤝 Contributing

1. Follow the existing code structure
2. Add proper documentation for new features
3. Include examples in the demo script
4. Update this README for new functionality

## 📄 License

Part of the Task Automation System - Built with Streamlit and AI

---

**Author**: Task Automation System  
**Version**: 1.0.0  
**Last Updated**: August 2025
