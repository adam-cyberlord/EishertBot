"""
EISHERT BOT — pytest configuration.
Ensures the backend package is importable when tests run from backend/ or repo root.
"""
import os
import sys

# Add the backend directory to sys.path so `app` is importable
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
