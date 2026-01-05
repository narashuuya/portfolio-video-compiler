# 🎬 Portfolio Video Compiler

A portable Windows GUI application that creates stunning showreel/portfolio videos from multiple video clips.

![Windows](https://img.shields.io/badge/Platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![License](https://img.shields.io/badge/License-Private-red)

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎲 **Randomness Control** | 0% = keep original order, 100% = fully random shuffle |
| ✂️ **Clip Duration** | Set each clip length (1-15 seconds) |
| 📏 **Long Video Threshold** | Videos longer than this get split into multiple segments |
| 🔢 **Multi-Segment Extraction** | Extract 1-10 clips from long videos |
| ⏱️ **Target Duration** | Limit total video length (or unlimited) |
| 🔊 **Audio Control** | Keep or remove original audio |
| 📺 **Multiple Resolutions** | 1080p, 720p, 4K, Vertical (9:16), Square (1:1) |

## 🚀 Quick Start

### Option 1: Run the Executable (Recommended)
1. Double-click `PortfolioCompiler.exe`
2. Select your input folder containing video files
3. Adjust settings as needed
4. Click "COMPILE VIDEO"

### Option 2: Run with Python
```bash
python portfolio_gui.py
```

## 📋 Requirements

- **FFmpeg** must be installed and available in PATH
  - Download from: https://ffmpeg.org/download.html
  - Or install via: `choco install ffmpeg` (Chocolatey)

## 🛠️ Building from Source

To rebuild the executable:

```bash
# Install PyInstaller
pip install pyinstaller

# Build
pyinstaller --onefile --windowed --name "PortfolioCompiler" portfolio_gui.py
```

Or simply run `build_exe.bat`

## 📁 Supported Video Formats

- MP4, MOV, AVI, MKV, WEBM, M4V

## 🎯 How It Works

1. **Scans** your input folder for video files
2. **Analyzes** each video's duration
3. **Extracts** segments based on your settings:
   - Short videos (≤ clip duration): used entirely
   - Medium videos: one random segment extracted
   - Long videos: multiple segments from different parts
4. **Shuffles** all segments based on randomness setting
5. **Combines** into a single polished portfolio video

## 📝 Usage Tips

- For best results, use videos with similar aspect ratios
- The app automatically adds letterboxing for different aspect ratios
- Set target duration to 60-90 seconds for social media reels
- Use 0% randomness to maintain your original file order

## 🔧 Configuration

All settings are adjustable via the GUI sliders:

| Setting | Range | Default |
|---------|-------|---------|
| Clip Duration | 1-15 sec | 5 sec |
| Long Video Threshold | 10-60 sec | 20 sec |
| Segments per Long Video | 1-10 | 3 |
| Randomness | 0-100% | 100% |
| Target Duration | 0-300 sec | 0 (unlimited) |

## 📄 License

This is a private project. All rights reserved.

---

Made with ❤️ for video creators

