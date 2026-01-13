"""
Google Authentication Module
Handles OAuth 2.0 authentication with Google Photos API
"""

import os
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials


class GoogleAuthenticator:
    """Handles Google OAuth authentication"""
    
    SCOPES = ['https://www.googleapis.com/auth/photoslibrary.readonly']
    CREDENTIALS_FILE = 'credentials.json'
    TOKEN_FILE = 'token.pickle'
    
    def __init__(self):
        """Initialize authenticator"""
        self.creds = None
        self._load_token()
    
    def _load_token(self):
        """Load cached token from pickle file"""
        if os.path.exists(self.TOKEN_FILE):
            with open(self.TOKEN_FILE, 'rb') as token:
                self.creds = pickle.load(token)
    
    def _save_token(self):
        """Save token to pickle file for future use"""
        with open(self.TOKEN_FILE, 'wb') as token:
            pickle.dump(self.creds, token)
    
    def authenticate(self):
        """
        Authenticate with Google and obtain credentials
        
        Returns:
            google.oauth2.credentials.Credentials: Authenticated credentials
            
        Raises:
            FileNotFoundError: If credentials.json is not found
        """
        if not os.path.exists(self.CREDENTIALS_FILE):
            raise FileNotFoundError(
                f"{self.CREDENTIALS_FILE} not found. "
                "Please download OAuth credentials from Google Cloud Console "
                "and save them as credentials.json in the project root."
            )
        
        # Load existing credentials if still valid
        if self.creds and self.creds.valid:
            return self.creds
        
        # Refresh credentials if expired
        if self.creds and self.creds.expired and self.creds.refresh_token:
            self.creds.refresh(Request())
            self._save_token()
            return self.creds
        
        # Perform new authentication flow
        flow = InstalledAppFlow.from_client_secrets_file(
            self.CREDENTIALS_FILE, 
            self.SCOPES
        )
        
        self.creds = flow.run_local_server(port=0)
        self._save_token()
        
        return self.creds
    
    def get_credentials(self):
        """
        Get current credentials, authenticating if necessary
        
        Returns:
            google.oauth2.credentials.Credentials: Authenticated credentials
        """
        if not self.creds or not self.creds.valid:
            self.authenticate()
        return self.creds
    
    def is_authenticated(self):
        """Check if currently authenticated"""
        return self.creds is not None and self.creds.valid
