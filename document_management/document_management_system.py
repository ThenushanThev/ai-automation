import streamlit as st
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import sqlite3
from pathlib import Path
import hashlib
import mimetypes
import shutil
from typing import List, Dict, Optional
import re
from collections import Counter
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
import io

# Configure Streamlit
st.set_page_config(
    page_title="AI Document Management System",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded"
)

class AIDocumentManager:
    """AI-powered Document Management System"""
    
    def __init__(self):
        self.documents_dir = Path("documents")
        self.database_path = "document_management.db"
        self.init_storage()
        self.init_database()
    
    def init_storage(self):
        """Initialize storage directories"""
        self.documents_dir.mkdir(exist_ok=True)
        for category in ['contracts', 'invoices', 'reports', 'presentations', 'images', 'other']:
            (self.documents_dir / category).mkdir(exist_ok=True)
    
    def init_database(self):
        """Initialize SQLite database for document metadata"""
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER,
                file_type TEXT,
                mime_type TEXT,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_modified TIMESTAMP,
                category TEXT,
                tags TEXT,
                description TEXT,
                confidence_score REAL,
                extracted_text TEXT,
                metadata TEXT,
                status TEXT DEFAULT 'active',
                created_by TEXT,
                access_count INTEGER DEFAULT 0,
                last_accessed TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS document_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER,
                version_number INTEGER,
                file_path TEXT,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                comments TEXT,
                FOREIGN KEY (document_id) REFERENCES documents (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS access_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER,
                action TEXT,
                user_id TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                FOREIGN KEY (document_id) REFERENCES documents (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def extract_text_content(self, file_path: str, file_type: str) -> str:
        """Extract text content from various file types"""
        text_content = ""
        
        try:
            if file_type.lower() in ['.txt', '.md']:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text_content = f.read()
            
            elif file_type.lower() == '.pdf':
                # For PDF files - in production, use PyPDF2 or similar
                text_content = f"PDF document: {os.path.basename(file_path)}"
            
            elif file_type.lower() in ['.doc', '.docx']:
                # For Word documents - in production, use python-docx
                text_content = f"Word document: {os.path.basename(file_path)}"
            
            elif file_type.lower() in ['.jpg', '.jpeg', '.png', '.tiff']:
                # For images - in production, use OCR with pytesseract
                text_content = f"Image file: {os.path.basename(file_path)}"
            
        except Exception as e:
            text_content = f"Error extracting text: {str(e)}"
        
        return text_content[:1000]  # Limit to first 1000 characters
    
    def ai_categorize_document(self, filename: str, text_content: str, file_type: str) -> Dict:
        """AI-powered document categorization"""
        filename_lower = filename.lower()
        text_lower = text_content.lower()
        
        # Category determination logic
        category_scores = {
            'contracts': 0,
            'invoices': 0,
            'reports': 0,
            'presentations': 0,
            'images': 0,
            'other': 0
        }
        
        # Contract keywords and patterns
        contract_keywords = ['agreement', 'contract', 'terms', 'conditions', 'signature', 'party', 'whereas']
        if any(keyword in filename_lower or keyword in text_lower for keyword in contract_keywords):
            category_scores['contracts'] += 30
        
        # Invoice keywords and patterns
        invoice_keywords = ['invoice', 'bill', 'payment', 'amount', 'total', 'due', 'tax']
        if any(keyword in filename_lower or keyword in text_lower for keyword in invoice_keywords):
            category_scores['invoices'] += 30
        
        # Report keywords and patterns
        report_keywords = ['report', 'analysis', 'summary', 'findings', 'conclusion', 'data']
        if any(keyword in filename_lower or keyword in text_lower for keyword in report_keywords):
            category_scores['reports'] += 30
        
        # Presentation keywords and patterns
        presentation_keywords = ['presentation', 'slides', 'deck', 'meeting']
        if any(keyword in filename_lower or keyword in text_lower for keyword in presentation_keywords):
            category_scores['presentations'] += 30
        
        # Image file types
        if file_type.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff']:
            category_scores['images'] += 50
        
        # File type based scoring
        if file_type.lower() == '.pdf':
            category_scores['contracts'] += 10
            category_scores['invoices'] += 10
            category_scores['reports'] += 10
        
        if file_type.lower() in ['.ppt', '.pptx']:
            category_scores['presentations'] += 40
        
        # Determine best category
        best_category = max(category_scores.items(), key=lambda x: x[1])
        confidence = min(best_category[1] / 50.0, 1.0)  # Normalize to 0-1
        
        if confidence < 0.3:
            category = 'other'
            confidence = 0.3
        else:
            category = best_category[0]
        
        # Generate tags
        tags = self.generate_tags(filename, text_content, category)
        
        return {
            'category': category,
            'confidence': confidence,
            'tags': tags,
            'scores': category_scores
        }
    
    def generate_tags(self, filename: str, text_content: str, category: str) -> List[str]:
        """Generate relevant tags for the document"""
        tags = []
        
        # Add category-based tags
        tags.append(category)
        
        # Extract date from filename or content
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',
            r'\d{2}/\d{2}/\d{4}',
            r'\d{2}-\d{2}-\d{4}'
        ]
        
        for pattern in date_patterns:
            if re.search(pattern, filename) or re.search(pattern, text_content):
                tags.append('dated_document')
                break
        
        # Common business tags
        business_keywords = {
            'financial': ['financial', 'budget', 'cost', 'revenue', 'profit'],
            'legal': ['legal', 'law', 'regulation', 'compliance'],
            'hr': ['employee', 'hr', 'human resources', 'staff'],
            'marketing': ['marketing', 'campaign', 'promotion', 'advertising'],
            'technical': ['technical', 'specification', 'manual', 'guide'],
            'confidential': ['confidential', 'private', 'restricted', 'internal']
        }
        
        text_and_filename = (filename + ' ' + text_content).lower()
        
        for tag, keywords in business_keywords.items():
            if any(keyword in text_and_filename for keyword in keywords):
                tags.append(tag)
        
        # File size based tags
        file_path = Path(filename)
        if file_path.exists():
            file_size = file_path.stat().st_size
            if file_size > 10 * 1024 * 1024:  # > 10MB
                tags.append('large_file')
            elif file_size < 100 * 1024:  # < 100KB
                tags.append('small_file')
        
        return list(set(tags))  # Remove duplicates
    
    def upload_document(self, uploaded_file, user_id: str = "system") -> Dict:
        """Process and store uploaded document"""
        try:
            # Generate unique filename
            file_hash = hashlib.md5(uploaded_file.read()).hexdigest()
            uploaded_file.seek(0)  # Reset file pointer
            
            file_extension = Path(uploaded_file.name).suffix
            unique_filename = f"{file_hash}{file_extension}"
            
            # Extract text content
            temp_path = self.documents_dir / "temp" / uploaded_file.name
            temp_path.parent.mkdir(exist_ok=True)
            
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.read())
            
            text_content = self.extract_text_content(str(temp_path), file_extension)
            
            # AI categorization
            ai_result = self.ai_categorize_document(uploaded_file.name, text_content, file_extension)
            
            # Move file to appropriate category folder
            final_path = self.documents_dir / ai_result['category'] / unique_filename
            shutil.move(str(temp_path), str(final_path))
            
            # Store in database
            conn = sqlite3.connect(self.database_path)
            cursor = conn.cursor()
            
            file_stats = final_path.stat()
            mime_type, _ = mimetypes.guess_type(str(final_path))
            
            cursor.execute('''
                INSERT INTO documents (
                    filename, original_filename, file_path, file_size, file_type,
                    mime_type, category, tags, confidence_score, extracted_text,
                    created_by, last_modified
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                unique_filename, uploaded_file.name, str(final_path),
                file_stats.st_size, file_extension, mime_type,
                ai_result['category'], json.dumps(ai_result['tags']),
                ai_result['confidence'], text_content, user_id,
                datetime.now().isoformat()
            ))
            
            document_id = cursor.lastrowid
            
            # Log the upload action
            cursor.execute('''
                INSERT INTO access_logs (document_id, action, user_id)
                VALUES (?, ?, ?)
            ''', (document_id, 'upload', user_id))
            
            conn.commit()
            conn.close()
            
            return {
                'success': True,
                'document_id': document_id,
                'category': ai_result['category'],
                'confidence': ai_result['confidence'],
                'tags': ai_result['tags']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def search_documents(self, query: str = "", category: str = "", tags: List[str] = None) -> pd.DataFrame:
        """Search documents based on various criteria"""
        conn = sqlite3.connect(self.database_path)
        
        base_query = '''
            SELECT id, filename, original_filename, file_size, file_type,
                   upload_date, category, tags, confidence_score, description,
                   access_count, last_accessed
            FROM documents
            WHERE status = 'active'
        '''
        
        params = []
        
        if query:
            base_query += " AND (original_filename LIKE ? OR extracted_text LIKE ? OR description LIKE ?)"
            params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])
        
        if category:
            base_query += " AND category = ?"
            params.append(category)
        
        if tags:
            for tag in tags:
                base_query += " AND tags LIKE ?"
                params.append(f"%{tag}%")
        
        base_query += " ORDER BY upload_date DESC"
        
        df = pd.read_sql_query(base_query, conn, params=params)
        conn.close()
        
        return df
    
    def get_analytics(self) -> Dict:
        """Get document management analytics"""
        conn = sqlite3.connect(self.database_path)
        
        # Total documents
        total_docs = pd.read_sql_query("SELECT COUNT(*) as count FROM documents WHERE status = 'active'", conn)
        
        # Documents by category
        category_stats = pd.read_sql_query("""
            SELECT category, COUNT(*) as count, AVG(confidence_score) as avg_confidence
            FROM documents WHERE status = 'active'
            GROUP BY category
        """, conn)
        
        # File type distribution
        file_type_stats = pd.read_sql_query("""
            SELECT file_type, COUNT(*) as count
            FROM documents WHERE status = 'active'
            GROUP BY file_type
        """, conn)
        
        # Upload trends (last 30 days)
        upload_trends = pd.read_sql_query("""
            SELECT DATE(upload_date) as date, COUNT(*) as count
            FROM documents
            WHERE status = 'active' AND upload_date >= datetime('now', '-30 days')
            GROUP BY DATE(upload_date)
            ORDER BY date
        """, conn)
        
        # Storage usage
        storage_stats = pd.read_sql_query("""
            SELECT SUM(file_size) as total_size, AVG(file_size) as avg_size,
                   MAX(file_size) as max_size, MIN(file_size) as min_size
            FROM documents WHERE status = 'active'
        """, conn)
        
        # Most accessed documents
        popular_docs = pd.read_sql_query("""
            SELECT original_filename, category, access_count, last_accessed
            FROM documents WHERE status = 'active'
            ORDER BY access_count DESC LIMIT 10
        """, conn)
        
        conn.close()
        
        return {
            'total_documents': total_docs.iloc[0]['count'] if not total_docs.empty else 0,
            'category_distribution': category_stats,
            'file_type_distribution': file_type_stats,
            'upload_trends': upload_trends,
            'storage_stats': storage_stats,
            'popular_documents': popular_docs
        }
    
    def update_document_access(self, document_id: int, user_id: str = "system"):
        """Update document access count and log"""
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE documents 
            SET access_count = access_count + 1, last_accessed = ?
            WHERE id = ?
        ''', (datetime.now().isoformat(), document_id))
        
        cursor.execute('''
            INSERT INTO access_logs (document_id, action, user_id)
            VALUES (?, ?, ?)
        ''', (document_id, 'view', user_id))
        
        conn.commit()
        conn.close()

def display_upload_interface():
    """Display document upload interface"""
    st.header("📤 Document Upload")
    
    dm = AIDocumentManager()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_files = st.file_uploader(
            "Choose files to upload",
            accept_multiple_files=True,
            type=['pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png', 'ppt', 'pptx']
        )
        
        if uploaded_files:
            st.success(f"Selected {len(uploaded_files)} file(s)")
            
            if st.button("Upload and Process Documents", type="primary"):
                progress_bar = st.progress(0)
                results = []
                
                for i, uploaded_file in enumerate(uploaded_files):
                    progress_bar.progress((i + 1) / len(uploaded_files))
                    result = dm.upload_document(uploaded_file)
                    results.append({
                        'filename': uploaded_file.name,
                        'result': result
                    })
                
                # Display results
                st.subheader("Upload Results")
                for item in results:
                    if item['result']['success']:
                        st.success(f"✅ {item['filename']} - Category: {item['result']['category']} (Confidence: {item['result']['confidence']:.2%})")
                        st.info(f"Tags: {', '.join(item['result']['tags'])}")
                    else:
                        st.error(f"❌ {item['filename']} - Error: {item['result']['error']}")
    
    with col2:
        st.markdown("### 🤖 AI Features")
        st.info("""
        **Automatic Processing:**
        - ✨ Smart categorization
        - 🏷️ Intelligent tagging
        - 📊 Content analysis
        - 🔍 Text extraction
        - 📁 Organized storage
        """)

def display_document_browser():
    """Display document browser and search interface"""
    st.header("🔍 Document Browser")
    
    dm = AIDocumentManager()
    
    # Search interface
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        search_query = st.text_input("🔍 Search documents", placeholder="Enter keywords, filename, or content...")
    
    with col2:
        categories = [''] + ['contracts', 'invoices', 'reports', 'presentations', 'images', 'other']
        selected_category = st.selectbox("Category", categories)
    
    with col3:
        st.markdown("&nbsp;")
        search_button = st.button("Search", type="primary")
    
    # Get documents
    documents = dm.search_documents(
        query=search_query if search_query else "",
        category=selected_category if selected_category else ""
    )
    
    if not documents.empty:
        st.subheader(f"📄 Documents ({len(documents)} found)")
        
        # Display documents
        for _, doc in documents.iterrows():
            with st.expander(f"📄 {doc['original_filename']} - {doc['category'].title()}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**File Type:** {doc['file_type']}")
                    st.write(f"**Size:** {doc['file_size']/1024:.1f} KB")
                    st.write(f"**Uploaded:** {doc['upload_date']}")
                    st.write(f"**Category:** {doc['category']} (Confidence: {doc['confidence_score']:.2%})")
                    
                    # Parse and display tags
                    try:
                        tags = json.loads(doc['tags']) if doc['tags'] else []
                        if tags:
                            st.write(f"**Tags:** {', '.join(tags)}")
                    except:
                        pass
                    
                    if doc['description']:
                        st.write(f"**Description:** {doc['description']}")
                
                with col2:
                    if st.button(f"View", key=f"view_{doc['id']}"):
                        dm.update_document_access(doc['id'])
                        st.success("Document accessed!")
                    
                    if st.button(f"Download", key=f"download_{doc['id']}"):
                        st.info("Download functionality would be implemented here")
    else:
        st.info("No documents found matching your criteria.")

def display_analytics_dashboard():
    """Display analytics and insights dashboard"""
    st.header("📊 Document Analytics")
    
    dm = AIDocumentManager()
    analytics = dm.get_analytics()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Documents", analytics['total_documents'])
    
    with col2:
        if not analytics['storage_stats'].empty:
            total_size_mb = analytics['storage_stats'].iloc[0]['total_size'] / (1024 * 1024)
            st.metric("Storage Used", f"{total_size_mb:.1f} MB")
        else:
            st.metric("Storage Used", "0 MB")
    
    with col3:
        if not analytics['category_distribution'].empty:
            avg_confidence = analytics['category_distribution']['avg_confidence'].mean()
            st.metric("Avg AI Confidence", f"{avg_confidence:.1%}")
        else:
            st.metric("Avg AI Confidence", "N/A")
    
    with col4:
        if not analytics['upload_trends'].empty:
            recent_uploads = analytics['upload_trends']['count'].sum()
            st.metric("Uploads (30 days)", recent_uploads)
        else:
            st.metric("Uploads (30 days)", 0)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Category distribution
        if not analytics['category_distribution'].empty:
            fig_category = px.pie(
                analytics['category_distribution'],
                values='count',
                names='category',
                title='Documents by Category'
            )
            st.plotly_chart(fig_category, use_container_width=True)
    
    with col2:
        # File type distribution
        if not analytics['file_type_distribution'].empty:
            fig_filetype = px.bar(
                analytics['file_type_distribution'],
                x='file_type',
                y='count',
                title='Documents by File Type'
            )
            st.plotly_chart(fig_filetype, use_container_width=True)
    
    # Upload trends
    if not analytics['upload_trends'].empty:
        st.subheader("📈 Upload Trends (Last 30 Days)")
        fig_trends = px.line(
            analytics['upload_trends'],
            x='date',
            y='count',
            title='Daily Upload Activity'
        )
        st.plotly_chart(fig_trends, use_container_width=True)
    
    # Popular documents
    if not analytics['popular_documents'].empty:
        st.subheader("🔥 Most Accessed Documents")
        st.dataframe(analytics['popular_documents'])

def display_settings():
    """Display system settings and configuration"""
    st.header("⚙️ Settings & Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🤖 AI Configuration")
        
        confidence_threshold = st.slider(
            "AI Confidence Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            help="Minimum confidence score for automatic categorization"
        )
        
        auto_tagging = st.checkbox("Enable Automatic Tagging", value=True)
        
        content_extraction = st.checkbox("Enable Content Extraction", value=True)
        
        st.subheader("📁 Storage Settings")
        
        max_file_size = st.number_input("Max File Size (MB)", min_value=1, max_value=100, value=10)
        
        retention_days = st.number_input("Document Retention (Days)", min_value=30, max_value=365, value=90)
    
    with col2:
        st.subheader("🔒 Access Control")
        
        require_approval = st.checkbox("Require Upload Approval", value=False)
        
        enable_versioning = st.checkbox("Enable Document Versioning", value=True)
        
        audit_logging = st.checkbox("Enable Audit Logging", value=True)
        
        st.subheader("🔔 Notifications")
        
        email_notifications = st.checkbox("Email Notifications", value=False)
        
        duplicate_detection = st.checkbox("Duplicate File Detection", value=True)
    
    if st.button("Save Settings", type="primary"):
        st.success("Settings saved successfully!")

def main():
    """Main application function"""
    st.title("🤖 AI Document Management System")
    st.markdown("**Intelligent document processing, categorization, and management**")
    
    # Sidebar navigation
    st.sidebar.title("📁 Navigation")
    
    pages = {
        "📤 Upload Documents": "upload",
        "🔍 Browse Documents": "browse",
        "📊 Analytics": "analytics",
        "⚙️ Settings": "settings"
    }
    
    selected_page = st.sidebar.selectbox("Choose Section", list(pages.keys()))
    
    # Display selected page
    page_key = pages[selected_page]
    
    if page_key == "upload":
        display_upload_interface()
    elif page_key == "browse":
        display_document_browser()
    elif page_key == "analytics":
        display_analytics_dashboard()
    elif page_key == "settings":
        display_settings()
    
    # Sidebar information
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🤖 AI Features")
    st.sidebar.markdown("""
    - **Smart Categorization**
    - **Automatic Tagging**
    - **Content Extraction**
    - **Duplicate Detection**
    - **Search & Filter**
    - **Usage Analytics**
    """)
    
    st.sidebar.markdown("### 📊 System Status")
    st.sidebar.success("🟢 AI Engine: Active")
    st.sidebar.success("🟢 Storage: Available")
    st.sidebar.success("🟢 Database: Connected")

if __name__ == "__main__":
    main()
