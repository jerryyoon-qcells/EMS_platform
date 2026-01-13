"""
Google Photos Slideshow Application
Main entry point for the application
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from ui import MenuWindow
from auth import GoogleAuthenticator
from photos_api import GooglePhotosAPI


def main():
    """Main application entry point"""
    try:
        # Initialize authenticator
        authenticator = GoogleAuthenticator()
        
        # Initialize Google Photos API
        photos_api = GooglePhotosAPI(authenticator)
        
        # Start the menu UI
        menu = MenuWindow(authenticator, photos_api)
        menu.run()
        
    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
