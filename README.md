# Video to Audio Extractor

A simple desktop tool for extracting audio from video files. It includes a graphical interface and a command-line script, powered by [FFmpeg](https://ffmpeg.org/).

## Features

- Extract audio from common video formats (MP4, MKV, AVI, MOV, WMV, WebM, FLV, M4V)
- Export to **MP3**, **WAV**, **AAC**, **M4A**, or **OGG**
- Adjustable bitrate for compressed formats (128k–320k)
- Optional custom output path (defaults to `<video_name>_audio.<format>`)
- Open the saved file or its folder directly from the GUI
- Standalone Windows `.exe` build support via PyInstaller

## Requirements

- **Python 3.10+** (uses modern type hints)
- **FFmpeg** — either:
  - Installed on your system and available on `PATH`, or
  - Bundled automatically via the `imageio-ffmpeg` Python package

## Installation

1. Clone or download this repository.

2. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   # source venv/bin/activate   # macOS / Linux
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Graphical interface

Launch the app:

```bash
python app.py
```

1. Click **Browse...** to select a video file.
2. Optionally choose a save location, output format, and bitrate.
3. Click **Extract Audio**.
4. When finished, use **Open Audio File** or **Open Folder** to view the result.

### Command line

The core logic lives in `extract_audio.py` and can be run directly:

```bash
python extract_audio.py path\to\video.mp4
```

**Options:**

| Flag | Description | Default |
|------|-------------|---------|
| `-o`, `--output` | Output file path | `<video_name>_audio.<format>` |
| `-f`, `--format` | Output format: `mp3`, `wav`, `aac`, `m4a`, `ogg` | `mp3` |
| `-b`, `--bitrate` | Audio bitrate (compressed formats) | `192k` |

**Examples:**

```bash
# Save as MP3 at 320k bitrate
python extract_audio.py lecture.mp4 -f mp3 -b 320k

# Save as WAV next to the source file
python extract_audio.py clip.mkv -f wav

# Specify a custom output path
python extract_audio.py movie.mp4 -o C:\Music\soundtrack.mp3
```

## Building a standalone executable (Windows)

Run the included build script:

```bash
build.bat
```

This installs dependencies, runs PyInstaller, and produces `dist\VideoToAudio.exe` — a windowed, single-file executable with FFmpeg bundled via `imageio-ffmpeg`.

You can also build manually:

```bash
pip install -r requirements.txt
pyinstaller VideoToAudio.spec
```

## Project structure

```
├── app.py              # Tkinter GUI
├── extract_audio.py    # Audio extraction logic and CLI
├── requirements.txt    # Python dependencies
├── build.bat           # Windows build script
├── VideoToAudio.spec   # PyInstaller configuration
└── README.md
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ffmpeg was not found` | Install FFmpeg system-wide, or run `pip install imageio-ffmpeg` |
| `Video file not found` | Check the path and that the file exists |
| `ffmpeg failed to extract audio` | The video may have no audio track, or the format may be unsupported |
| Empty output file | Try a different output format or verify the source video plays correctly |

## License

This project is provided as-is for personal use. Ensure you have the right to extract audio from any video you process.
