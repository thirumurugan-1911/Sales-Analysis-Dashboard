"""
Sales Data Analysis - Backend Modules Package
=============================================

Reusable backend modules for data loading, cleaning, analysis,
visualization, business insights, and report generation.

All modules are designed to work independently and with the Streamlit
frontend (app.py). No module modifies caller-supplied DataFrames in place;
they operate on copies to keep the original uploaded data safe.
"""

from . import data_loader
from . import data_cleaner
from . import sales_analysis
from . import visualizations
from . import business_insights
from . import report_generator

__all__ = [
    "data_loader",
    "data_cleaner",
    "sales_analysis",
    "visualizations",
    "business_insights",
    "report_generator",
]
