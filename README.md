# 🎵 TIDALYURI - Tidal Album Downloader

A powerful Windows application with a modern GUI for downloading albums from Tidal and converting them to high-quality audio formats. Features queue management, automatic retry logic, and robust error handling.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)

## ✨ Features

- **🎨 Modern GUI** - Clean, user-friendly interface with dark-themed output log
- **📋 Queue Management** - Download multiple albums in sequence
- **🔄 Automatic Retries** - Smart retry logic (3 attempts) for failed downloads
- **🔒 Enhanced Security** - Proper SSL/TLS configuration for secure connections
- **🎧 Format Options**:
  - MP3 320kbps (download + convert)
  - FLAC (original quality)
- **📊 Real-time Progress** - Live status updates and detailed logging
- **⚠️ Clear Error Messages** - Detailed feedback for troubleshooting
- **💾 Portable Executable** - Standalone .exe with NSIS installer included

## 🚀 Quick Start

### Option 1: Standalone Executable (Recommended)
1. Run the installer: `TidalDownloader-Setup.exe`
2. Launch from Start Menu or Desktop shortcut
3. Start downloading!

### Option 2: Run from Source
```powershell
# Setup environment
.\setup-env.ps1

# Launch GUI
python gui.py
```

## 📖 Usage

1. **Get Your Token** (First Time Only)
   - Click "🔑 Need login token? Open Tidal" in the GUI
   - Log into Tidal in your browser
   - Token is automatically configured

2. **Add Albums to Queue**
   - Paste a Tidal album URL (e.g., `https://tidal.com/album/123456789`)
   - Click "➕ Add to Queue"
   - Repeat for multiple albums

3. **Download**
   - Click "⬇ Download & Convert" for MP3 320k
   - OR "⬇ FLAC Only" for original quality
   - Monitor progress in the output log

4. **Access Your Music**
   - Click "📁 Open Folder" to view downloaded albums
   - Default location: `B:\4. MUSIC\NEW DOWNLOADS\Albums`

## 🔧 Requirements

### For Executable
- Windows 7 or later
- Internet connection

### For Source Code
- Python 3.8+
- FFmpeg (included in repository)
- Dependencies (see `requirements.txt`):
  ```
  pyinstaller==6.1.0
  watchdog>=3.0.0
  ```

## 🛠️ Development

### Setup Development Environment
```powershell
# Clone the repository
git clone https://github.com/citi3en3/TIDALYURI.git
cd TIDALYURI

# Install dependencies
pip install -r requirements.txt

# Setup environment
.\setup-env.ps1
```

### Building the Executable
```bash
# Build .exe
build_exe.bat

# Build installer
build_installer.bat
```

### Auto-Rebuild on Changes
```powershell
# Watch for changes and rebuild automatically
.\watch_build.bat
```

## 📁 Project Structure

```
TIDALYURI/
├── gui.py                      # Main GUI application
├── tidal-convert.ps1           # PowerShell download script
├── TidalDownloader.spec        # PyInstaller configuration
├── installer.nsi               # NSIS installer script
├── requirements.txt            # Python dependencies
├── build_exe.bat              # Build executable script
├── build_installer.bat        # Build installer script
├── resources/
│   └── icon.ico               # Application icon
├── scripts/
│   ├── generate_icon.py       # Icon generator
│   └── watch_and_build.py     # Auto-rebuild watcher
├── tiddl/                     # Tidal download library
└── ffmpeg/                    # FFmpeg binaries
```

## 🔍 Troubleshooting

### Authentication Issues
- **401 Error**: Token expired → Click "🔑 Need login token?" to refresh
- **403 Error**: No permission → Check Tidal subscription status

### Download Failures
- **Network Timeouts**: Automatic retry (3 attempts) with 2-second delays
- **SSL Errors**: Fixed with proper SSL configuration
- **Partial Downloads**: Retry logic ensures complete downloads

### Common Issues
- **Token Not Working**: Re-login through the GUI link
- **Downloads Fail**: Check internet connection and retry
- **Missing Tracks**: Some tracks may not be available in your region

See [USAGE_GUIDE.md](USAGE_GUIDE.md) for detailed troubleshooting steps.

## 📝 Recent Fixes

✅ **SSL Connection Errors** - Proper SSL configuration handles secure connections  
✅ **Partial Downloads** - Retry logic with 3 attempts per track  
✅ **Error Visibility** - Clear error messages with status codes  
✅ **Network Resilience** - Timeouts and connection pooling  

See [FIXES_APPLIED.md](FIXES_APPLIED.md) for technical details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [tiddl](https://github.com/oskvr37/tiddl) - Tidal download library
- [FFmpeg](https://ffmpeg.org/) - Audio conversion
- [PyInstaller](https://www.pyinstaller.org/) - Executable packaging
- [NSIS](https://nsis.sourceforge.io/) - Windows installer

## ⚠️ Disclaimer

This tool is for educational purposes only. Users are responsible for complying with Tidal's Terms of Service and copyright laws. Only download content you have the legal right to access.

---

**Made with ❤️ for music lovers**

For detailed setup instructions, see [SETUP.md](SETUP.md)  
For usage guide after fixes, see [USAGE_GUIDE.md](USAGE_GUIDE.md)
