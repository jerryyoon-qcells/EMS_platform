# Google Photos Slideshow - Setup Instructions

## Project Setup Complete ✓

Your Google Photos Slideshow application is now set up with all dependencies installed.

## Getting Started

### 1. Set Up Google OAuth Credentials

**Required**: Before running the application, you must set up Google OAuth credentials.

#### Steps:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing one)
3. Search for and enable the **Google Photos Library API**
4. Navigate to **Credentials** section
5. Create new credentials:
   - Type: OAuth 2.0 Client ID
   - Application type: Desktop application
6. Download the JSON file
7. **Important**: Place it in the project root directory as `credentials.json`

```
Google_slideshow/
├── credentials.json  ← Place your OAuth credentials here
├── main.py
├── auth.py
├── ...
```

### 2. Run the Application

#### Using VS Code Task (Recommended):

1. Open Command Palette: `Ctrl+Shift+P`
2. Select "Tasks: Run Task"
3. Choose "Run Google Photos Slideshow"
4. Or press `Ctrl+Shift+B` (run default task)

#### Using Terminal:

```bash
cd c:\Users\jerry\my-project\Google_slideshow
python main.py
```

### 3. First Run Authentication

On first run, the application will:

1. Open a browser window for Google authentication
2. Ask you to sign in with your Google account
3. Request permission to access Google Photos
4. Automatically save your authentication token locally

### 4. Using the Application

#### Menu Screen:

1. **View Albums**: All your Google Photos albums are listed
2. **Select Albums**: 
   - Each album has a checkbox
   - **Default**: All albums are automatically selected
   - Uncheck any albums you want to exclude
3. **Photo Count**: Shows number of photos in each album
4. **Start Slideshow**: Click to begin viewing photos

#### Slideshow Screen:

1. **View Photos**: 
   - Photos display in full-screen/maximized window
   - Photos auto-advance every 3 seconds
   - Black background for better viewing
2. **Return to Menu**: Click anywhere on the screen to return to the menu
3. **Keyboard Controls**:
   - Press `ESC` or click to exit slideshow

## Application Features

✓ **Secure Authentication**: OAuth 2.0 with token caching  
✓ **Album Management**: Browse and select albums  
✓ **Default Selection**: All albums selected by default  
✓ **Full-Screen Slideshow**: Maximized window display  
✓ **Auto-Advance**: 3-second intervals between photos  
✓ **Easy Navigation**: Click to return to menu  

## File Structure

```
Google_slideshow/
├── main.py              # Main application entry point
├── auth.py              # Google OAuth authentication
├── photos_api.py        # Google Photos API client
├── ui.py                # Menu GUI using PySimpleGUI
├── slideshow.py         # Full-screen slideshow display
├── requirements.txt     # Python dependencies
├── README.md            # Project documentation
├── credentials.json     # (Auto-created) OAuth credentials
├── token.pickle         # (Auto-created) Cached auth token
└── .vscode/
    └── tasks.json       # VS Code run tasks
```

## Dependencies Installed

- `google-auth-oauthlib` - OAuth 2.0 authentication
- `google-api-python-client` - Google API client library
- `Pillow` - Image processing
- `PySimpleGUI` - Menu GUI interface
- `requests` - HTTP requests for photo downloads

## Troubleshooting

### "credentials.json not found"

**Solution**: Download OAuth credentials from Google Cloud Console and place as `credentials.json` in project root.

### "No albums found"

**Solution**: 
- Ensure your Google account has at least one album in Google Photos
- Check permissions were granted during authentication
- Refresh albums with "Refresh Albums" button

### "Failed to download photo"

**Solution**:
- Check internet connection
- Photos may have been deleted from Google Photos
- Try re-authenticating with "Refresh Albums"

### "PySimpleGUI window issues"

**Solution**:
- Ensure no other instances are running
- Try fullscreen mode with different display settings

## Advanced Configuration

### Change Slideshow Interval

Edit [slideshow.py](slideshow.py) - modify `SLIDESHOW_INTERVAL`:

```python
SLIDESHOW_INTERVAL = 3  # Seconds between photos (change this value)
```

### Filter Photos by Type

The application only shows photos (not videos). To modify this behavior, edit [photos_api.py](photos_api.py) in the `get_photos_from_albums` method.

## Documentation

- [README.md](README.md) - Project overview and features
- [auth.py](auth.py) - Authentication implementation details
- [photos_api.py](photos_api.py) - API interaction details
- [ui.py](ui.py) - Menu interface implementation
- [slideshow.py](slideshow.py) - Slideshow display implementation

## Next Steps

1. ✓ Download OAuth credentials from Google Cloud Console
2. ✓ Place `credentials.json` in project root
3. ✓ Run the application using VS Code task or terminal
4. ✓ Authenticate with your Google account
5. ✓ Select albums and enjoy your slideshow!

---

**Ready to go!** Your application is fully set up. Just add the `credentials.json` file and you're ready to start viewing your Google Photos.
