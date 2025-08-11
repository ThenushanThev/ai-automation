"""
Data Sources Module

This module contains classes for handling different types of data sources
for the report generation system.
"""

import streamlit as st
import pandas as pd
import sqlite3
import json
import requests
import os

class DataSource:
    """Base class for data sources"""
    def __init__(self, name, source_type):
        self.name = name
        self.source_type = source_type
    
    def connect(self):
        raise NotImplementedError
    
    def get_data(self):
        raise NotImplementedError

class SQLiteDataSource(DataSource):
    """SQLite database data source"""
    def __init__(self, name, db_path):
        super().__init__(name, "SQLite")
        self.db_path = db_path
        self.connection = None
    
    def connect(self):
        try:
            self.connection = sqlite3.connect(self.db_path)
            return True
        except Exception as e:
            st.error(f"Failed to connect to SQLite database: {e}")
            return False
    
    def get_data(self, query):
        if not self.connection:
            if not self.connect():
                return None
        
        try:
            return pd.read_sql_query(query, self.connection)
        except Exception as e:
            st.error(f"Failed to execute query: {e}")
            return None

class CSVDataSource(DataSource):
    """CSV file data source"""
    def __init__(self, name, file_path):
        super().__init__(name, "CSV")
        self.file_path = file_path
    
    def connect(self):
        return os.path.exists(self.file_path)
    
    def get_data(self):
        try:
            return pd.read_csv(self.file_path)
        except Exception as e:
            st.error(f"Failed to read CSV file: {e}")
            return None

class APIDataSource(DataSource):
    """API data source"""
    def __init__(self, name, api_url, headers=None):
        super().__init__(name, "API")
        self.api_url = api_url
        self.headers = headers or {}
    
    def connect(self):
        try:
            response = requests.get(self.api_url, headers=self.headers, timeout=10)
            return response.status_code == 200
        except Exception:
            return False
    
    def get_data(self):
        try:
            response = requests.get(self.api_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Convert to DataFrame based on structure
            if isinstance(data, list):
                return pd.DataFrame(data)
            elif isinstance(data, dict) and 'data' in data:
                return pd.DataFrame(data['data'])
            else:
                return pd.DataFrame([data])
        except Exception as e:
            st.error(f"Failed to fetch data from API: {e}")
            return None

class ExcelDataSource(DataSource):
    """Excel file data source"""
    def __init__(self, name, file_path, sheet_name=0):
        super().__init__(name, "Excel")
        self.file_path = file_path
        self.sheet_name = sheet_name
    
    def connect(self):
        return os.path.exists(self.file_path)
    
    def get_data(self):
        try:
            return pd.read_excel(self.file_path, sheet_name=self.sheet_name)
        except Exception as e:
            st.error(f"Failed to read Excel file: {e}")
            return None

class JSONDataSource(DataSource):
    """JSON file data source"""
    def __init__(self, name, file_path):
        super().__init__(name, "JSON")
        self.file_path = file_path
    
    def connect(self):
        return os.path.exists(self.file_path)
    
    def get_data(self):
        try:
            with open(self.file_path, 'r') as f:
                data = json.load(f)
            
            # Convert to DataFrame based on structure
            if isinstance(data, list):
                return pd.DataFrame(data)
            elif isinstance(data, dict):
                # If it's a dict with a single key containing a list, use that
                if len(data) == 1 and isinstance(list(data.values())[0], list):
                    return pd.DataFrame(list(data.values())[0])
                else:
                    return pd.DataFrame([data])
            else:
                return pd.DataFrame([data])
        except Exception as e:
            st.error(f"Failed to read JSON file: {e}")
            return None
