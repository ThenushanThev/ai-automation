# Invoice and Payment Processing System Package
# This package contains modular components for AI-powered invoice and payment processing

__version__ = "1.0.0"
__author__ = "Task Automation System"

# Import all modules for easy access
from .dashboard import show_dashboard
from .invoice_management import show_invoice_management
from .payment_processing import show_payment_processing
from .ai_automation import show_ai_automation
from .analytics import show_analytics
from .settings import show_settings

__all__ = [
    'show_dashboard',
    'show_invoice_management', 
    'show_payment_processing',
    'show_ai_automation',
    'show_analytics',
    'show_settings'
]
