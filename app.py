#!/usr/bin/env python3
"""GUI for extracting audio from video files."""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from extract_audio import FORMAT_SETTINGS, default_output_path, extract_audio

VIDEO_TYPES = [
    ("Video files", "*.mp4 *.mkv *.avi *.mov *.wmv *.webm *.flv *.m4v"),
    ("All files", "*.*"),
]

AUDIO_TYPES = [
    ("MP3", "*.mp3"),
    ("WAV", "*.wav"),
    ("AAC", "*.aac"),
    ("M4A", "*.m4a"),
    ("OGG", "*.ogg"),
    ("All files", "*.*"),
]

BITRATES = ["128k", "192k", "256k", "320k"]


class VideoToAudioApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Video to Audio Extractor")
        self.geometry("620x420")
        self.minsize(560, 380)
        self.resizable(True, False)

        self.video_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.format_var = tk.StringVar(value="mp3")
        self.bitrate_var = tk.StringVar(value="192k")
        self.status_var = tk.StringVar(value="Select a video file to get started.")
        self.last_output: Path | None = None
        self._worker: threading.Thread | None = None

        self._configure_style()
        self._build_ui()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        if sys.platform == "win32":
            style.theme_use("vista")
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("Status.TLabel", font=("Segoe UI", 10))
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=8)

    def _build_ui(self) -> None:
        padding = {"padx": 16, "pady": 6}
        main = ttk.Frame(self, padding=16)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Video to Audio Extractor", style="Title.TLabel").pack(
            anchor="w", pady=(0, 12)
        )

        self._add_path_row(main, "Video file", self.video_path, self._browse_video)
        self._add_path_row(main, "Save as (optional)", self.output_path, self._browse_output)

        options = ttk.Frame(main)
        options.pack(fill="x", **padding)

        ttk.Label(options, text="Format").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Combobox(
            options,
            textvariable=self.format_var,
            values=sorted(FORMAT_SETTINGS),
            state="readonly",
            width=10,
        ).grid(row=0, column=1, sticky="w")

        ttk.Label(options, text="Bitrate").grid(row=0, column=2, sticky="w", padx=(24, 8))
        ttk.Combobox(
            options,
            textvariable=self.bitrate_var,
            values=BITRATES,
            state="readonly",
            width=10,
        ).grid(row=0, column=3, sticky="w")

        self.extract_btn = ttk.Button(
            main,
            text="Extract Audio",
            style="Action.TButton",
            command=self._start_extraction,
        )
        self.extract_btn.pack(fill="x", pady=(8, 12))

        self.progress = ttk.Progressbar(main, mode="indeterminate")
        self.progress.pack(fill="x", pady=(0, 8))

        ttk.Label(main, textvariable=self.status_var, style="Status.TLabel", wraplength=560).pack(
            anchor="w", pady=(0, 12)
        )

        actions = ttk.Frame(main)
        actions.pack(fill="x")
        self.open_file_btn = ttk.Button(
            actions, text="Open Audio File", command=self._open_output_file, state="disabled"
        )
        self.open_file_btn.pack(side="left", padx=(0, 8))
        self.open_folder_btn = ttk.Button(
            actions, text="Open Folder", command=self._open_output_folder, state="disabled"
        )
        self.open_folder_btn.pack(side="left")

    def _add_path_row(
        self,
        parent: ttk.Frame,
        label: str,
        variable: tk.StringVar,
        browse_command,
    ) -> None:
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=6)
        ttk.Label(row, text=label, width=16).pack(side="left")
        ttk.Entry(row, textvariable=variable).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(row, text="Browse...", command=browse_command, width=12).pack(side="left")

    def _browse_video(self) -> None:
        path = filedialog.askopenfilename(title="Select video file", filetypes=VIDEO_TYPES)
        if path:
            self.video_path.set(path)
            if not self.output_path.get().strip():
                fmt = self.format_var.get()
                self.output_path.set(str(default_output_path(Path(path), fmt)))

    def _browse_output(self) -> None:
        fmt = self.format_var.get()
        ext = FORMAT_SETTINGS[fmt]["ext"]
        path = filedialog.asksaveasfilename(
            title="Save audio as",
            defaultextension=ext,
            filetypes=AUDIO_TYPES,
        )
        if path:
            self.output_path.set(path)

    def _set_busy(self, busy: bool) -> None:
        state = "disabled" if busy else "normal"
        self.extract_btn.configure(state=state)
        if busy:
            self.progress.start(12)
        else:
            self.progress.stop()

    def _disable_result_actions(self) -> None:
        self.last_output = None
        self.open_file_btn.configure(state="disabled")
        self.open_folder_btn.configure(state="disabled")

    def _start_extraction(self) -> None:
        if self._worker and self._worker.is_alive():
            return

        video = self.video_path.get().strip()
        if not video:
            messagebox.showwarning("Missing video", "Please select a video file first.")
            return

        if not Path(video).is_file():
            messagebox.showerror("File not found", f"Video file not found:\n{video}")
            return

        output_text = self.output_path.get().strip()
        output = Path(output_text) if output_text else None

        self._disable_result_actions()
        self._set_busy(True)
        self.status_var.set("Extracting audio... please wait.")

        self._worker = threading.Thread(
            target=self._run_extraction,
            args=(Path(video), output, self.format_var.get(), self.bitrate_var.get()),
            daemon=True,
        )
        self._worker.start()

    def _run_extraction(
        self,
        video: Path,
        output: Path | None,
        audio_format: str,
        bitrate: str,
    ) -> None:
        try:
            result = extract_audio(
                video_path=video,
                output_path=output,
                audio_format=audio_format,
                bitrate=bitrate,
                quiet=True,
            )
        except Exception as exc:
            self.after(0, lambda: self._on_extraction_failed(str(exc)))
            return

        size_kb = result.stat().st_size / 1024
        self.after(0, lambda: self._on_extraction_success(result, size_kb))

    def _on_extraction_success(self, output: Path, size_kb: float) -> None:
        self._set_busy(False)
        self.last_output = output
        self.output_path.set(str(output))
        self.status_var.set(
            f"Done! Saved {output.name} ({size_kb:.1f} KB)\n{output.resolve()}"
        )
        self.open_file_btn.configure(state="normal")
        self.open_folder_btn.configure(state="normal")
        messagebox.showinfo("Success", f"Audio saved to:\n{output.resolve()}")

    def _on_extraction_failed(self, message: str) -> None:
        self._set_busy(False)
        self.status_var.set("Extraction failed.")
        messagebox.showerror("Extraction failed", message)

    def _open_output_file(self) -> None:
        if not self.last_output or not self.last_output.is_file():
            return
        os.startfile(self.last_output)  # type: ignore[attr-defined]

    def _open_output_folder(self) -> None:
        if not self.last_output:
            return
        folder = str(self.last_output.parent.resolve())
        if sys.platform == "win32":
            subprocess.run(["explorer", folder], check=False)
        else:
            subprocess.run(["xdg-open", folder], check=False)


def main() -> None:
    app = VideoToAudioApp()
    app.mainloop()


if __name__ == "__main__":
    main()
