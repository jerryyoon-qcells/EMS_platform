# Google Photos Slideshow

A Python application to browse and view Google Photos albums with a GUI interface and full-screen slideshow functionality.

## Features

- **Authentication**: Save Google credentials securely
- **Album Management**: List all Google Photos albums with checkbox selection
- **Default Selection**: All albums are selected by default
- **Full-Screen Slideshow**: View selected photos in maximized window
- **Easy Navigation**: Click to return to menu from slideshow

## Requirements

- Python 3.8+
- Google account with access to Google Photos
- Internet connection

## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Setup

### Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the Google Photos Library API
4. Create OAuth 2.0 Desktop Application credentials
5. Download the credentials as JSON file
6. Place it in the project root as `credentials.json`

## Usage

```bash
python main.py
```

### First Run

1. Application will prompt you to authenticate with your Google account
2. Grant access to Google Photos Library
3. Credentials will be saved locally for future use

### Album Selection

1. View all available albums in the menu
2. Check/uncheck albums you want to include in the slideshow
3. Default: All albums are selected
4. Click "Start Slideshow" to begin

### Slideshow Controls

- **View Photos**: Photos display in full-screen/maximized window
- **Return to Menu**: Click anywhere on the slideshow window to return to the menu

## File Structure

```
Google_slideshow/
├── main.py                 # Main application entry point
├── auth.py                 # Google authentication and token handling
├── photos_api.py           # Google Photos API interactions
├── ui.py                   # GUI menu interface
├── slideshow.py            # Slideshow display logic
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── credentials.json       # (Auto-generated) Google OAuth credentials
```

## Configuration

Credentials and tokens are saved in:
- `credentials.json` - Initial OAuth credentials
- `token.pickle` - Cached authentication token

These files are created automatically after first authentication.

## Troubleshooting

### "No albums found"
- Ensure your Google Photos account has at least one album
- Check that you granted proper permissions during authentication

### "Failed to download photos"
- Verify internet connection
- Check that photos are still accessible in Google Photos
- Try re-authenticating

## License

MIT License
