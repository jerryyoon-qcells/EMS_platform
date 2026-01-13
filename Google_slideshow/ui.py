"""
GUI Menu Interface Module
Handles the tkinter menu for authentication and album selection
"""

import tkinter as tk
from tkinter import ttk, messagebox
from slideshow import Slideshow


class MenuWindow:
    """Main menu window for album selection and slideshow control"""
    
    def __init__(self, authenticator, photos_api):
        """
        Initialize menu window
        
        Args:
            authenticator: GoogleAuthenticator instance
            photos_api: GooglePhotosAPI instance
        """
        self.authenticator = authenticator
        self.photos_api = photos_api
        self.albums = []
        self.album_checkboxes = {}
        self.root = None
        self.status_var = None
    
    def _authenticate_and_load_albums(self):
        """Authenticate with Google and load albums"""
        try:
            # Authenticate
            if not self.authenticator.is_authenticated():
                self.authenticator.authenticate()
            
            # Load albums
            self.albums = self.photos_api.get_albums()
            
            if not self.albums:
                messagebox.showwarning(
                    'No albums found',
                    'Your Google Photos account does not have any albums.'
                )
                return False
            
            return True
        
        except FileNotFoundError as e:
            messagebox.showerror(
                'Credentials Error',
                str(e)
            )
            return False
        
        except Exception as e:
            messagebox.showerror(
                'Error',
                f'Failed to authenticate or load albums:\n{str(e)}'
            )
            return False
    
    def _create_widgets(self, parent):
        """Create the menu widgets"""
        # Main frame
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text='Google Photos Slideshow',
            font=('Arial', 16, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # Instructions
        instr_label = ttk.Label(
            main_frame,
            text='Select albums to include in slideshow:',
            font=('Arial', 10)
        )
        instr_label.grid(row=1, column=0, columnspan=2, sticky=tk.W)
        
        default_label = ttk.Label(
            main_frame,
            text='(Default: All selected)',
            font=('Arial', 8),
            foreground='gray'
        )
        default_label.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        # Separator
        separator1 = ttk.Separator(main_frame, orient='horizontal')
        separator1.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Albums frame with scrollbar
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        canvas = tk.Canvas(canvas_frame, height=200, bg='white')
        scrollbar = ttk.Scrollbar(canvas_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Add album checkboxes
        self.album_checkboxes = {}
        for album in self.albums:
            key = f"album_{album['id']}"
            
            label = f"{album['title']} ({album.get('mediaItemsCount', 0)} photos)"
            
            var = tk.BooleanVar(value=True)
            checkbox = ttk.Checkbutton(
                scrollable_frame,
                text=label,
                variable=var
            )
            checkbox.pack(anchor=tk.W, pady=2)
            self.album_checkboxes[key] = (album['id'], var)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Separator
        separator2 = ttk.Separator(main_frame, orient='horizontal')
        separator2.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        start_btn = ttk.Button(
            button_frame,
            text='Start Slideshow',
            command=self._on_start_slideshow
        )
        start_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_btn = ttk.Button(
            button_frame,
            text='Refresh Albums',
            command=self._on_refresh_albums
        )
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        exit_btn = ttk.Button(
            button_frame,
            text='Exit',
            command=self.root.quit
        )
        exit_btn.pack(side=tk.LEFT, padx=5)
        
        # Status bar
        self.status_var = tk.StringVar(value='Status: Ready')
        status_label = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            font=('Arial', 9),
            foreground='gray'
        )
        status_label.grid(row=7, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))
        
        # Configure grid weights
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
    
    def _on_start_slideshow(self):
        """Handle start slideshow button"""
        selected_album_ids = [
            album_id
            for key, (album_id, var) in self.album_checkboxes.items()
            if var.get()
        ]
        
        if not selected_album_ids:
            messagebox.showwarning(
                'No albums selected',
                'Please select at least one album'
            )
            return
        
        self.status_var.set('Status: Loading photos...')
        self.root.update()
        
        try:
            slideshow = Slideshow(self.photos_api, selected_album_ids)
            slideshow.run()
            self.status_var.set('Status: Back to menu')
        except Exception as e:
            messagebox.showerror('Error', f'Slideshow error: {str(e)}')
            self.status_var.set('Status: Error')
    
    def _on_refresh_albums(self):
        """Handle refresh albums button"""
        self.status_var.set('Status: Refreshing albums...')
        self.root.update()
        
        if self._authenticate_and_load_albums():
            # Recreate the window
            for widget in self.root.winfo_children():
                widget.destroy()
            self._create_widgets(self.root)
            self.status_var.set('Status: Albums refreshed')
        else:
            self.status_var.set('Status: Refresh failed')
    
    def run(self):
        """Run the menu window"""
        # Authenticate and load albums
        if not self._authenticate_and_load_albums():
            return
        
        # Create tkinter window
        self.root = tk.Tk()
        self.root.title('Google Photos Slideshow Manager')
        self.root.geometry('500x600')
        
        # Create widgets
        self._create_widgets(self.root)
        
        # Run the GUI
        self.root.mainloop()
