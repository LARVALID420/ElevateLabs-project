# PDF to Audiobook Converter

A desktop application that converts PDF documents into spoken audio. Built with Python, it uses PyMuPDF for text extraction, pyttsx3 for offline playback, and gTTS for MP3 export.

---

## Features

- **PDF Upload** — Load any text-based PDF file via a simple file browser.
- **Offline Playback** — Listen to the PDF immediately without an internet connection (pyttsx3).
- **MP3 Export** — Save the audio as an MP3 file using Google Text-to-Speech (gTTS).
- **Chunked Processing** — Large PDFs are automatically split into manageable chunks to prevent crashes or freezing.
- **Playback Controls** — Adjustable speech rate (WPM) and volume before playback.
- **Stop Anytime** — Cancel playback mid-way without closing the application.
- **Progress Tracking** — Progress bar shows how much of the document has been spoken.

---

## Project Structure

```
pdf_audiobook/
├── main.py               # Application entry point and GUI
├── utils/
│   ├── __init__.py
│   ├── pdf_reader.py     # PDF text extraction (PyMuPDF)
│   ├── text_cleaner.py   # Text preprocessing and chunking
│   └── tts_engine.py     # TTS playback and MP3 export
├── assets/               # Place sample PDFs here (optional)
├── output/               # Generated MP3 files are saved here
├── requirements.txt
└── README.md
```

---

## Requirements

| Library    | Purpose                            |
|------------|------------------------------------|
| pymupdf    | Extract text from PDF files        |
| pyttsx3    | Offline text-to-speech playback    |
| gtts       | Google TTS for MP3 export          |
| pydub      | Concatenate audio chunks into MP3  |

> **Note:** `pydub` requires FFmpeg for MP3 operations.  
> Install FFmpeg: https://ffmpeg.org/download.html  
> On Ubuntu/Debian: `sudo apt install ffmpeg`  
> On macOS (Homebrew): `brew install ffmpeg`  
> On Windows: Download from the FFmpeg website and add to PATH.

---

## Installation

### 1. Clone or download the project

```bash
git clone <your-repo-url>
cd pdf_audiobook
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg (for MP3 export only)

- **Ubuntu/Debian:** `sudo apt install ffmpeg`
- **macOS:** `brew install ffmpeg`
- **Windows:** [Download FFmpeg](https://ffmpeg.org/download.html) and add to PATH.

> FFmpeg is only required for the "Save as MP3" feature. Offline playback works without it.

---

## How to Run

```bash
python main.py
```

The GUI window will open. No additional configuration is needed.

---

## Example Usage

1. Launch the app: `python main.py`
2. Click **Browse** and select any `.pdf` file.
3. The app extracts and processes the text automatically.
4. Adjust **Speed** and **Volume** sliders to your preference.
5. Click **▶ Play Audio** to hear the PDF read aloud (offline).
6. Click **💾 Save as MP3** to export the audio (requires internet for gTTS).
7. Click **■ Stop** at any time to cancel playback.

Saved MP3 files are stored in the `output/` folder by default, but you can choose any location via the save dialog.

---

## Notes & Limitations

- **Scanned PDFs** (image-based) cannot be processed. Only PDFs with selectable/copyable text are supported.
- **MP3 export** uses gTTS, which requires an active internet connection and sends text to Google's servers.
- **Large PDFs** are chunked into segments of ~800 characters each to prevent pyttsx3 from hanging. This is handled automatically.
- **Audio quality** for offline playback depends on the system TTS voices installed. On Windows, SAPI5 voices are used; on Linux, espeak; on macOS, NSSpeech.
- **pydub + FFmpeg** is required to merge audio chunks into a single MP3. Without FFmpeg, only a simplified single-chunk MP3 export is available.
- The application window is not resizable to maintain a consistent layout.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `No module named 'fitz'` | Run `pip install pymupdf` |
| `No module named 'pyttsx3'` | Run `pip install pyttsx3` |
| MP3 export fails | Install FFmpeg and ensure it is in your PATH |
| No audio on Linux | Install espeak: `sudo apt install espeak` |
| PDF shows "No text found" | The PDF is likely scanned; use a text-based PDF |
