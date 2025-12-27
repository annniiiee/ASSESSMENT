import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app
from dotenv import load_dotenv

# Load environment variables from .env file (development only)
load_dotenv()

# Create and export Flask app
app = create_app()

# Vercel requires the app to be available as 'app'
# This will be called by Vercel's Python runtime as a WSGI application
