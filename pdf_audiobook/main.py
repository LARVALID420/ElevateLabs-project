"""
main.py
-------
PDF to Audiobook Converter — Main Application Entry Point.

Launches a Tkinter-based desktop GUI that allows users to:
  - Upload a PDF file
  - Extract and clean the text
  - Play audio using pyttsx3 (offline, no internet required)
  - Save audio as MP3 using gTTS (requires internet)

Run with:
    python main.py
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Ensure utils package is importable when running from any working directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from utils.pdf_reader import extract_text_from_pdf, get_pdf_metadata
from utils.text_cleaner import clean_text, combine_pages, split_into_chunks
from utils.tts_engine import play_text_chunks, save_as_mp3_simple

# Output directory for saved audio files
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


class PDFAudiobookApp:
    """Main application window for the PDF to Audiobook Converter."""

    # ------------------------------------------------------------------ #
    #  Initialisation                                                      #
    # ------------------------------------------------------------------ #

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PDF to Audiobook Converter")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        # State variables
        self.pdf_path: str = ""
        self.text_chunks: list = []
        self.stop_event = threading.Event()
        self.is_playing = False
        self.speech_rate = tk.IntVar(value=160)
        self.volume_level = tk.DoubleVar(value=1.0)

        self._build_ui()
        self._center_window(580, 520)

    # ------------------------------------------------------------------ #
    #  UI Construction                                                     #
    # ------------------------------------------------------------------ #

    def _build_ui(self):
        """Construct all UI widgets."""

        # ── Colour palette ──────────────────────────────────────────────
        BG       = "#1e1e2e"
        PANEL    = "#2a2a3e"
        ACCENT   = "#7c6af7"
        ACCENT2  = "#5c9cf5"
        TEXT     = "#cdd6f4"
        SUBTEXT  = "#9399b2"
        SUCCESS  = "#a6e3a1"
        WARNING  = "#f38ba8"
        BORDER   = "#45475a"

        # ── Header ──────────────────────────────────────────────────────
        header_frame = tk.Frame(self.root, bg=ACCENT, pady=18)
        header_frame.pack(fill="x")

        tk.Label(
            header_frame,
            text="📖  PDF to Audiobook Converter",
            font=("Georgia", 17, "bold"),
            bg=ACCENT,
            fg="#ffffff",
        ).pack()

        tk.Label(
            header_frame,
            text="Convert any PDF into spoken audio",
            font=("Georgia", 9),
            bg=ACCENT,
            fg="#e0dcff",
        ).pack()

        # ── Main content frame ───────────────────────────────────────────
        content = tk.Frame(self.root, bg=BG, padx=30, pady=20)
        content.pack(fill="both", expand=True)

        # ── File selection panel ─────────────────────────────────────────
        file_panel = tk.Frame(content, bg=PANEL, bd=0, relief="flat",
                              pady=14, padx=16)
        file_panel.pack(fill="x", pady=(0, 12))

        tk.Label(
            file_panel,
            text="PDF File",
            font=("Helvetica", 10, "bold"),
            bg=PANEL,
            fg=TEXT,
        ).pack(anchor="w")

        file_row = tk.Frame(file_panel, bg=PANEL)
        file_row.pack(fill="x", pady=(6, 0))

        self.file_label = tk.Label(
            file_row,
            text="No file selected",
            font=("Helvetica", 9),
            bg=PANEL,
            fg=SUBTEXT,
            anchor="w",
            width=44,
            relief="flat",
        )
        self.file_label.pack(side="left", fill="x", expand=True)

        self._make_button(
            file_row,
            text="Browse",
            command=self._browse_file,
            bg=ACCENT,
            fg="#ffffff",
            width=9,
        ).pack(side="right")

        # File metadata label
        self.meta_label = tk.Label(
            file_panel,
            text="",
            font=("Helvetica", 8),
            bg=PANEL,
            fg=SUBTEXT,
        )
        self.meta_label.pack(anchor="w", pady=(4, 0))

        # ── Controls panel ───────────────────────────────────────────────
        ctrl_panel = tk.Frame(content, bg=PANEL, pady=14, padx=16)
        ctrl_panel.pack(fill="x", pady=(0, 12))

        tk.Label(
            ctrl_panel,
            text="Playback Settings",
            font=("Helvetica", 10, "bold"),
            bg=PANEL,
            fg=TEXT,
        ).pack(anchor="w")

        sliders_row = tk.Frame(ctrl_panel, bg=PANEL)
        sliders_row.pack(fill="x", pady=(8, 0))

        # Speech rate slider
        rate_col = tk.Frame(sliders_row, bg=PANEL)
        rate_col.pack(side="left", fill="x", expand=True, padx=(0, 10))

        tk.Label(
            rate_col,
            text="Speed (WPM)",
            font=("Helvetica", 8),
            bg=PANEL,
            fg=SUBTEXT,
        ).pack(anchor="w")

        self.rate_slider = tk.Scale(
            rate_col,
            from_=80,
            to=250,
            orient="horizontal",
            variable=self.speech_rate,
            bg=PANEL,
            fg=TEXT,
            troughcolor=BORDER,
            highlightthickness=0,
            activebackground=ACCENT,
            sliderrelief="flat",
            length=200,
            showvalue=True,
        )
        self.rate_slider.pack(fill="x")

        # Volume slider
        vol_col = tk.Frame(sliders_row, bg=PANEL)
        vol_col.pack(side="right", fill="x", expand=True)

        tk.Label(
            vol_col,
            text="Volume",
            font=("Helvetica", 8),
            bg=PANEL,
            fg=SUBTEXT,
        ).pack(anchor="w")

        self.vol_slider = tk.Scale(
            vol_col,
            from_=0.0,
            to=1.0,
            resolution=0.05,
            orient="horizontal",
            variable=self.volume_level,
            bg=PANEL,
            fg=TEXT,
            troughcolor=BORDER,
            highlightthickness=0,
            activebackground=ACCENT2,
            sliderrelief="flat",
            length=200,
            showvalue=True,
        )
        self.vol_slider.pack(fill="x")

        # ── Action buttons ───────────────────────────────────────────────
        btn_frame = tk.Frame(content, bg=BG)
        btn_frame.pack(fill="x", pady=(0, 12))

        self.play_btn = self._make_button(
            btn_frame,
            text="▶  Play Audio",
            command=self._play_audio,
            bg=SUCCESS,
            fg="#1e1e2e",
            width=16,
            state="disabled",
        )
        self.play_btn.pack(side="left", padx=(0, 10))

        self.stop_btn = self._make_button(
            btn_frame,
            text="■  Stop",
            command=self._stop_audio,
            bg=WARNING,
            fg="#1e1e2e",
            width=10,
            state="disabled",
        )
        self.stop_btn.pack(side="left", padx=(0, 10))

        self.save_btn = self._make_button(
            btn_frame,
            text="💾  Save as MP3",
            command=self._save_mp3,
            bg=ACCENT2,
            fg="#ffffff",
            width=16,
            state="disabled",
        )
        self.save_btn.pack(side="left")

        # ── Progress bar ─────────────────────────────────────────────────
        prog_frame = tk.Frame(content, bg=BG)
        prog_frame.pack(fill="x", pady=(0, 8))

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Custom.Horizontal.TProgressbar",
            troughcolor=PANEL,
            background=ACCENT,
            thickness=8,
        )

        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            prog_frame,
            variable=self.progress_var,
            maximum=100,
            style="Custom.Horizontal.TProgressbar",
            length=520,
        )
        self.progress_bar.pack(fill="x")

        # ── Status label ─────────────────────────────────────────────────
        self.status_var = tk.StringVar(value="Ready. Please select a PDF file.")
        self.status_label = tk.Label(
            content,
            textvariable=self.status_var,
            font=("Helvetica", 9),
            bg=BG,
            fg=SUBTEXT,
            anchor="w",
            wraplength=520,
        )
        self.status_label.pack(fill="x")

        # ── Footer ───────────────────────────────────────────────────────
        footer = tk.Frame(self.root, bg="#161622", pady=6)
        footer.pack(fill="x", side="bottom")
        tk.Label(
            footer,
            text="PDF to Audiobook Converter  •  Offline playback via pyttsx3  •  MP3 export via gTTS",
            font=("Helvetica", 7),
            bg="#161622",
            fg=SUBTEXT,
        ).pack()

    # ------------------------------------------------------------------ #
    #  Helper: styled button                                              #
    # ------------------------------------------------------------------ #

    def _make_button(self, parent, text, command, bg, fg,
                     width=12, state="normal") -> tk.Button:
        """Return a consistently styled flat button."""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            font=("Helvetica", 9, "bold"),
            width=width,
            relief="flat",
            activebackground=bg,
            activeforeground=fg,
            cursor="hand2",
            state=state,
            pady=6,
        )
        return btn

    # ------------------------------------------------------------------ #
    #  Window utilities                                                    #
    # ------------------------------------------------------------------ #

    def _center_window(self, width: int, height: int):
        """Position the window in the centre of the screen."""
        self.root.update_idletasks()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    # ------------------------------------------------------------------ #
    #  File handling                                                       #
    # ------------------------------------------------------------------ #

    def _browse_file(self):
        """Open file dialog and load the selected PDF."""
        path = filedialog.askopenfilename(
            title="Select a PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if not path:
            return

        self.pdf_path = path
        filename = os.path.basename(path)
        self.file_label.config(text=filename)
        self._set_status(f"Loading: {filename} …")
        self.root.update_idletasks()

        # Run extraction in a background thread to keep UI responsive
        threading.Thread(target=self._load_pdf, daemon=True).start()

    def _load_pdf(self):
        """Extract and clean text from the selected PDF (runs in thread)."""
        try:
            meta = get_pdf_metadata(self.pdf_path)
            pages = extract_text_from_pdf(self.pdf_path)
            combined = combine_pages(pages)
            cleaned = clean_text(combined)
            self.text_chunks = split_into_chunks(cleaned)

            # Update UI on main thread
            self.root.after(0, self._on_pdf_loaded, meta, len(self.text_chunks))

        except Exception as exc:
            self.root.after(
                0,
                lambda: self._set_status(f"Error: {exc}", error=True)
            )

    def _on_pdf_loaded(self, meta: dict, chunk_count: int):
        """Called on the main thread once the PDF is fully processed."""
        page_count = meta.get("page_count", "?")
        self.meta_label.config(
            text=f"Pages: {page_count}  |  Text chunks: {chunk_count}"
        )
        self._set_status(
            f"PDF loaded successfully. {chunk_count} chunks ready for playback."
        )
        self.play_btn.config(state="normal")
        self.save_btn.config(state="normal")
        self.progress_var.set(0)

    # ------------------------------------------------------------------ #
    #  Playback                                                            #
    # ------------------------------------------------------------------ #

    def _play_audio(self):
        """Start TTS playback in a background thread."""
        if not self.text_chunks:
            messagebox.showwarning("No Content", "Please load a PDF first.")
            return

        if self.is_playing:
            return

        self.is_playing = True
        self.stop_event.clear()
        self.progress_var.set(0)
        self.play_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self._set_status("Playing … (click Stop to cancel)")

        def run():
            play_text_chunks(
                chunks=self.text_chunks,
                rate=self.speech_rate.get(),
                volume=self.volume_level.get(),
                stop_event=self.stop_event,
                on_chunk_done=self._update_progress,
            )
            self.root.after(0, self._on_playback_done)

        threading.Thread(target=run, daemon=True).start()

    def _stop_audio(self):
        """Signal the background thread to stop playback."""
        self.stop_event.set()
        self._set_status("Stopping playback …")

    def _on_playback_done(self):
        """Reset UI state after playback finishes or is stopped."""
        self.is_playing = False
        self.play_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        if self.stop_event.is_set():
            self._set_status("Playback stopped.")
        else:
            self.progress_var.set(100)
            self._set_status("Playback complete.")

    def _update_progress(self, done: int, total: int):
        """Update the progress bar from a background thread."""
        percent = (done / total) * 100 if total else 0
        self.root.after(
            0,
            lambda: self.progress_var.set(percent)
        )

    # ------------------------------------------------------------------ #
    #  MP3 export                                                          #
    # ------------------------------------------------------------------ #

    def _save_mp3(self):
        """Save the current text chunks as an MP3 file via gTTS."""
        if not self.text_chunks:
            messagebox.showwarning("No Content", "Please load a PDF first.")
            return

        default_name = os.path.splitext(
            os.path.basename(self.pdf_path)
        )[0] + ".mp3"
        default_path = os.path.join(OUTPUT_DIR, default_name)

        save_path = filedialog.asksaveasfilename(
            title="Save Audio As",
            initialdir=OUTPUT_DIR,
            initialfile=default_name,
            defaultextension=".mp3",
            filetypes=[("MP3 Audio", "*.mp3")],
        )
        if not save_path:
            return

        self.save_btn.config(state="disabled")
        self.progress_var.set(0)
        self._set_status("Exporting MP3 … (requires internet for gTTS)")

        def run():
            try:
                save_as_mp3_simple(
                    chunks=self.text_chunks,
                    output_path=save_path,
                    stop_event=self.stop_event,
                    on_chunk_done=self._update_progress,
                )
                self.root.after(
                    0,
                    lambda: self._on_save_done(save_path)
                )
            except Exception as exc:
                self.root.after(
                    0,
                    lambda: self._set_status(f"Export failed: {exc}", error=True)
                )
                self.root.after(0, lambda: self.save_btn.config(state="normal"))

        threading.Thread(target=run, daemon=True).start()

    def _on_save_done(self, path: str):
        """Called after MP3 export completes successfully."""
        self.save_btn.config(state="normal")
        self.progress_var.set(100)
        self._set_status(f"MP3 saved: {path}")
        messagebox.showinfo("Saved", f"Audio saved to:\n{path}")

    # ------------------------------------------------------------------ #
    #  Status helper                                                       #
    # ------------------------------------------------------------------ #

    def _set_status(self, message: str, error: bool = False):
        """Update the status label text."""
        colour = "#f38ba8" if error else "#9399b2"
        self.status_var.set(message)
        self.status_label.config(fg=colour)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    root = tk.Tk()
    app = PDFAudiobookApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
