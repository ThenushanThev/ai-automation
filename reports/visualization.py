"""
Visualization Utilities

This module contains utility functions for creating charts and visualizations
used in the report generation system.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st

class ChartGenerator:
    """Generate various types of charts for reports"""
    
    @staticmethod
    def create_line_chart(data, x_col, y_col, title="", color_col=None):
        """Create a line chart"""
        if color_col:
            fig = px.line(data, x=x_col, y=y_col, color=color_col, title=title)
        else:
            fig = px.line(data, x=x_col, y=y_col, title=title)
        
        fig.update_layout(height=400)
        return fig
    
    @staticmethod
    def create_bar_chart(data, x_col, y_col, title="", orientation='v'):
        """Create a bar chart"""
        if orientation == 'h':
            fig = px.bar(data, x=y_col, y=x_col, orientation='h', title=title)
        else:
            fig = px.bar(data, x=x_col, y=y_col, title=title)
        
        fig.update_layout(height=400)
        return fig
    
    @staticmethod
    def create_pie_chart(data, values_col, names_col, title=""):
        """Create a pie chart"""
        fig = px.pie(data, values=values_col, names=names_col, title=title)
        fig.update_layout(height=400)
        return fig
    
    @staticmethod
    def create_scatter_plot(data, x_col, y_col, title="", size_col=None, color_col=None):
        """Create a scatter plot"""
        fig = px.scatter(data, x=x_col, y=y_col, title=title, 
                        size=size_col, color=color_col)
        fig.update_layout(height=400)
        return fig
    
    @staticmethod
    def create_heatmap(data, title=""):
        """Create a heatmap"""
        fig = px.imshow(data, title=title, aspect="auto")
        fig.update_layout(height=400)
        return fig
    
    @staticmethod
    def create_multi_line_chart(data, x_col, y_cols, title="", colors=None):
        """Create a multi-line chart"""
        fig = go.Figure()
        
        colors = colors or ['blue', 'red', 'green', 'orange', 'purple']
        
        for i, y_col in enumerate(y_cols):
            color = colors[i % len(colors)]
            fig.add_trace(go.Scatter(
                x=data[x_col], 
                y=data[y_col],
                mode='lines+markers', 
                name=y_col,
                line=dict(color=color)
            ))
        
        fig.update_layout(title=title, height=400)
        return fig
    
    @staticmethod
    def create_gauge_chart(value, title="", max_value=100):
        """Create a gauge chart for KPIs"""
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = value,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': title},
            delta = {'reference': max_value * 0.8},
            gauge = {
                'axis': {'range': [None, max_value]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, max_value * 0.5], 'color': "lightgray"},
                    {'range': [max_value * 0.5, max_value * 0.8], 'color': "gray"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': max_value * 0.9
                }
            }
        ))
        
        fig.update_layout(height=300)
        return fig

class DashboardUtils:
    """Utility functions for creating dashboard components"""
    
    @staticmethod
    def create_metric_card(title, value, delta=None, delta_color="normal"):
        """Create a metric card for dashboards"""
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if delta:
                st.metric(label=title, value=value, delta=delta, delta_color=delta_color)
            else:
                st.metric(label=title, value=value)
    
    @staticmethod
    def create_kpi_row(metrics_data):
        """Create a row of KPI metrics"""
        num_metrics = len(metrics_data)
        cols = st.columns(num_metrics)
        
        for i, (title, value, delta) in enumerate(metrics_data):
            with cols[i]:
                if delta:
                    st.metric(label=title, value=value, delta=delta)
                else:
                    st.metric(label=title, value=value)
    
    @staticmethod
    def create_chart_grid(charts_data, cols=2):
        """Create a grid layout for multiple charts"""
        num_charts = len(charts_data)
        rows = (num_charts + cols - 1) // cols  # Calculate number of rows needed
        
        chart_idx = 0
        for row in range(rows):
            chart_cols = st.columns(cols)
            for col in range(cols):
                if chart_idx < num_charts:
                    with chart_cols[col]:
                        chart_data = charts_data[chart_idx]
                        st.plotly_chart(chart_data['chart'], use_container_width=True)
                    chart_idx += 1

class ReportStyling:
    """Styling utilities for reports"""
    
    @staticmethod
    def get_report_css():
        """Get CSS styling for reports"""
        return """
        <style>
        .report-header {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            padding: 1rem;
            border-radius: 10px;
            color: white;
            margin-bottom: 2rem;
            text-align: center;
        }
        
        .metric-card {
            background: white;
            padding: 1rem;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
            margin-bottom: 1rem;
        }
        
        .metric-value {
            font-size: 2rem;
            font-weight: bold;
            color: #2E86AB;
            margin: 0;
        }
        
        .metric-label {
            font-size: 0.9rem;
            color: #666;
            margin: 0;
        }
        
        .data-source-card {
            background: #f8f9fa;
            padding: 1rem;
            border-radius: 8px;
            border-left: 4px solid #007bff;
            margin-bottom: 1rem;
        }
        
        .chart-container {
            background: white;
            padding: 1rem;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 1rem;
        }
        </style>
        """
    
    @staticmethod
    def apply_report_styling():
        """Apply CSS styling to the Streamlit app"""
        st.markdown(ReportStyling.get_report_css(), unsafe_allow_html=True)
