"""
Main application entry point for Social Media Management System
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

from dashboard import SocialMediaDashboard

def main():
    """Main application entry point"""
    dashboard = SocialMediaDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()
