"""
Slideshow Display Module
Handles full-screen slideshow display of photos
"""

import tkinter as tk
from tkinter import Label
from PIL import Image, ImageTk
import threading
import time


class Slideshow:
    """Full-screen slideshow display"""
    
    SLIDESHOW_INTERVAL = 3  # Seconds between photos
    
    def __init__(self, photos_api, album_ids):
        """
        Initialize slideshow
        
        Args:
            photos_api: GooglePhotosAPI instance
            album_ids: List of album IDs to display
        """
        self.photos_api = photos_api
        self.album_ids = album_ids
        self.media_items = []
        self.current_index = 0
        
        self.root = None
        self.image_label = None
        self.photo_image = None
        self.is_running = False
        self.slideshow_thread = None
    
    def _load_photos(self):
        """Load photos from selected albums"""
        try:
            self.media_items = self.photos_api.get_photos_from_albums(
                self.album_ids
            )
            return len(self.media_items) > 0
        except Exception as e:
            print(f"Error loading photos: {e}")
            return False
    
    def _create_window(self):
        """Create and configure full-screen window"""
        self.root = tk.Tk()
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg='black')
        
        # Create image label
        self.image_label = Label(
            self.root,
            bg='black',
            fg='white'
        )
        self.image_label.pack(fill=tk.BOTH, expand=True)
        
        # Bind click to exit slideshow
        self.root.bind('<Button-1>', lambda e: self._on_click())
        self.root.bind('<Escape>', lambda e: self._on_click())
        
        # Display initial photo
        self._display_photo()
    
    def _on_click(self):
        """Handle click to exit slideshow"""
        self.is_running = False
        self.root.quit()
    
    def _display_photo(self):
        """Display current photo"""
        if not self.media_items:
            self._show_message("No photos available")
            return
        
        try:
            media_item = self.media_items[self.current_index]
            
            # Download photo
            image = self.photos_api.download_photo(
                media_item['baseUrl'],
                max_width=1920,
                max_height=1080
            )
            
            # Resize to fit window
            window_width = self.root.winfo_screenwidth()
            window_height = self.root.winfo_screenheight()
            
            # Maintain aspect ratio
            image.thumbnail((window_width, window_height), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            self.photo_image = ImageTk.PhotoImage(image)
            
            # Display image
            self.image_label.config(image=self.photo_image, text='')
            self.image_label.image = self.photo_image
            
        except Exception as e:
            print(f"Error displaying photo: {e}")
            self._show_message(f"Error loading photo\n{str(e)}")
    
    def _show_message(self, message):
        """Show a message on the slideshow"""
        self.image_label.config(
            text=message,
            font=('Arial', 24),
            fg='white'
        )
    
    def _slideshow_loop(self):
        """Main slideshow loop"""
        while self.is_running:
            try:
                # Display current photo
                self.root.after(0, self._display_photo)
                
                # Wait for interval
                time.sleep(self.SLIDESHOW_INTERVAL)
                
                # Move to next photo
                self.current_index = (self.current_index + 1) % len(self.media_items)
            
            except Exception as e:
                print(f"Error in slideshow loop: {e}")
                break
    
    def run(self):
        """Run the slideshow"""
        # Load photos
        if not self._load_photos():
            print("Failed to load photos")
            return
        
        if not self.media_items:
            print("No photos found in selected albums")
            return
        
        # Create window
        self._create_window()
        
        # Start slideshow thread
        self.is_running = True
        self.slideshow_thread = threading.Thread(
            target=self._slideshow_loop,
            daemon=True
        )
        self.slideshow_thread.start()
        
        # Run GUI
        self.root.mainloop()
