"""
Document Management System Package

This package contains all the components for the AI-powered document management system:
- document_ai_processor.py: Advanced AI processing and categorization engine
- document_management_system.py: Core document management functionality
- document_management_demo.py: Streamlit demo interface
- document_management.db: SQLite database for document storage
- documents/: Directory for storing uploaded documents
"""

from .document_ai_processor import DocumentProcessor, create_document_processor, process_uploaded_document

__version__ = "1.0.0"
__author__ = "Task Automation System"

__all__ = [
    'DocumentProcessor',
    'create_document_processor', 
    'process_uploaded_document'
]
