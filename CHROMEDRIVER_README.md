# ChromeDriver Management

This application now includes automatic ChromeDriver version checking and updating functionality to ensure compatibility with your Chrome browser.

## Features

### 🔍 Automatic Version Detection
- Detects your Chrome browser version automatically
- Checks if ChromeDriver is installed and compatible
- Shows version compatibility status in real-time

### 🔄 One-Click Updates
- Automatically downloads the correct ChromeDriver version
- Updates ChromeDriver to match your Chrome browser version
- Handles Windows, macOS, and Linux platforms

### 🧹 Chrome Cleanup
- Cleans up Chrome driver processes to prevent memory leaks
- Frees up system resources after scraping operations

## How It Works

### Version Compatibility
ChromeDriver and Chrome browser versions must have matching major version numbers:
- Chrome 120.x.x → ChromeDriver 120.x.x ✅
- Chrome 119.x.x → ChromeDriver 119.x.x ✅
- Chrome 120.x.x → ChromeDriver 119.x.x ❌ (Incompatible)

### Automatic Detection
The application automatically detects your Chrome version using:
- **Windows**: Registry lookup + command line fallback
- **macOS**: Application bundle version check
- **Linux**: Command line version check

### Update Process
1. Checks your Chrome browser version
2. Finds the compatible ChromeDriver version
3. Downloads the appropriate platform-specific binary
4. Extracts and installs ChromeDriver
5. Verifies the installation

## Usage

### Web Interface
1. **Status Display**: ChromeDriver status is shown in the debug section
2. **Update Button**: Click "🔄 Update ChromeDriver" when versions don't match
3. **Cleanup**: Use "🧹 Cleanup Chrome" to free up resources

### Standalone Script
Run the standalone update script:
```bash
python update_chromedriver.py
```

### Testing
Test the functionality with:
```bash
python test_chromedriver.py
```

## File Locations

- **ChromeDriver**: `./chromedriver/` directory
- **Update Script**: `update_chromedriver.py`
- **Test Script**: `test_chromedriver.py`

## Troubleshooting

### Common Issues

1. **Chrome Not Found**
   - Ensure Google Chrome is installed
   - Check if Chrome is in your system PATH

2. **Permission Errors**
   - Run as administrator (Windows)
   - Check file permissions (macOS/Linux)

3. **Download Failures**
   - Check internet connection
   - Verify firewall settings
   - Try running the standalone script

### Manual Installation

If automatic updates fail, manually download ChromeDriver:
1. Check your Chrome version: `chrome --version`
2. Visit: https://chromedriver.chromium.org/
3. Download the matching version for your platform
4. Extract to the `./chromedriver/` directory

## API Endpoints

The application provides these endpoints for ChromeDriver management:

- `GET /check-chromedriver-version` - Check version compatibility
- `POST /update-chromedriver` - Update ChromeDriver
- `POST /cleanup-chrome` - Clean up Chrome processes

## Platform Support

- ✅ **Windows**: Registry + command line detection
- ✅ **macOS**: Application bundle detection
- ✅ **Linux**: Command line detection
- ✅ **ARM64**: Native support for Apple Silicon

## Security Notes

- ChromeDriver is downloaded from official Google servers
- All downloads are verified for integrity
- No external scripts are executed
- Temporary files are automatically cleaned up

## Performance

- Version checks are fast and non-blocking
- Updates run in background threads
- Minimal impact on application performance
- Automatic cleanup prevents resource leaks
