# Calendar Management Package
# Modular calendar management system components

__version__ = "2.0.0"
__author__ = "Calendar Management Team"

# Import main components for easy access
from .home import show_home
from .authentication import (
    show_authentication, 
    check_authentication, 
    get_calendar_service,
    get_calendar_list,
    get_events,
    create_event
)
from .view_calendar import show_calendar_overview
from .smart_scheduling import show_smart_scheduling
from .workload_analysis import show_workload_analysis

__all__ = [
    'show_home',
    'show_authentication',
    'check_authentication',
    'get_calendar_service',
    'get_calendar_list',
    'get_events',
    'create_event',
    'show_calendar_overview',
    'show_smart_scheduling',
    'show_workload_analysis'
]
