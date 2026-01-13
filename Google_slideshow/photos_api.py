"""
Google Photos API Module
Handles interactions with Google Photos Library API
"""

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import io
from PIL import Image
import requests


class GooglePhotosAPI:
    """Handles Google Photos API interactions"""
    
    def __init__(self, authenticator):
        """
        Initialize Google Photos API client
        
        Args:
            authenticator: GoogleAuthenticator instance
        """
        self.authenticator = authenticator
        self.service = None
    
    def _get_service(self):
        """Get or create the Google Photos API service"""
        if not self.service:
            creds = self.authenticator.get_credentials()
            self.service = build('photoslibrary', 'v1', credentials=creds)
        return self.service
    
    def get_albums(self):
        """
        Fetch all albums from Google Photos
        
        Returns:
            list: List of albums with 'id' and 'title' keys
            
        Raises:
            HttpError: If API request fails
        """
        try:
            service = self._get_service()
            albums = []
            page_token = None
            
            while True:
                results = service.albums().list(
                    pageSize=50,
                    pageToken=page_token
                ).execute()
                
                items = results.get('albums', [])
                for item in items:
                    albums.append({
                        'id': item['id'],
                        'title': item['title'],
                        'mediaItemsCount': item.get('mediaItemsCount', 0)
                    })
                
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
            
            return albums
        
        except HttpError as error:
            print(f'An error occurred: {error}')
            raise
    
    def get_photos_from_albums(self, album_ids):
        """
        Fetch photos from selected albums
        
        Args:
            album_ids (list): List of album IDs to fetch photos from
            
        Returns:
            list: List of media items with 'id', 'filename', and 'baseUrl' keys
            
        Raises:
            HttpError: If API request fails
        """
        try:
            service = self._get_service()
            media_items = []
            page_token = None
            
            for album_id in album_ids:
                while True:
                    results = service.mediaItems().search(
                        body={
                            'albumId': album_id,
                            'pageSize': 100
                        },
                        pageToken=page_token
                    ).execute()
                    
                    items = results.get('mediaItems', [])
                    for item in items:
                        # Only include photos, skip videos
                        if 'photo' in item['mediaMetadata']['photo']:
                            media_items.append({
                                'id': item['id'],
                                'filename': item['filename'],
                                'baseUrl': item['baseUrl'],
                                'mimeType': item['mimeType']
                            })
                    
                    page_token = results.get('nextPageToken')
                    if not page_token:
                        break
                
                page_token = None  # Reset for next album
            
            return media_items
        
        except HttpError as error:
            print(f'An error occurred: {error}')
            raise
    
    def download_photo(self, base_url, max_width=None, max_height=None):
        """
        Download a photo from its base URL
        
        Args:
            base_url (str): Base URL of the photo
            max_width (int): Maximum width for the photo
            max_height (int): Maximum height for the photo
            
        Returns:
            PIL.Image: Downloaded photo as PIL Image object
            
        Raises:
            Exception: If download fails
        """
        try:
            # Add width and height parameters if specified
            url = base_url
            if max_width and max_height:
                url = f"{base_url}=w{max_width}-h{max_height}"
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Open image from response
            image = Image.open(io.BytesIO(response.content))
            return image
        
        except Exception as error:
            print(f'Failed to download photo: {error}')
            raise
