"""
Vercel serverless function entry point for AgenticSentryKit
"""
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from web_ui.app import app

def handler(request):
    """Vercel serverless function handler"""
    def start_response(status, headers):
        pass
    return app(request.environ, start_response)
