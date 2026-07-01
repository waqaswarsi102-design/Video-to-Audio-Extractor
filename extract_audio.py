#!/usr/bin/env python3
"""Extract the audio track from a video file and save it as a downloadable audio file."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

FORMAT_SETTINGS: dict[str, dict[str, str]] = {
    "mp3": {"codec": "libmp3lame", "ext": ".mp3"},
    "wav": {"codec": "pcm_s16le", "ext": ".wav"},
    "aac": {"codec": "aac", "ext": ".aac"},
    "m4a": {"codec": "aac", "ext": ".m4a"},
    "ogg": {"codec": "libvorbis", "ext": ".ogg"},
}


def get_ffmpeg() -> str:
    """Return path to an ffmpeg executable (system PATH or imageio-ffmpeg bundle)."""
    if path := shutil.which("ffmpeg"):
        return path

    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return ""


def default_output_path(video_path: Path, audio_format: str) -> Path:
    ext = FORMAT_SETTINGS[audio_format]["ext"]
    return video_path.with_name(f"{video_path.stem}_audio{ext}")


def extract_audio(
    video_path: Path,
    output_path: Path | None = None,
    audio_format: str = "mp3",
    bitrate: str = "192k",
    quiet: bool = False,
) -> Path:
    """Extract audio from *video_path* and write it to *output_path*."""
    if not video_path.is_file():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    if audio_format not in FORMAT_SETTINGS:
        supported = ", ".join(sorted(FORMAT_SETTINGS))
        raise ValueError(f"Unsupported format '{audio_format}'. Choose: {supported}")

    ffmpeg = get_ffmpeg()
    if not ffmpeg:
        raise RuntimeError(
            "ffmpeg was not found. Install it system-wide or run:\n"
            "  pip install imageio-ffmpeg"
        )

    destination = output_path or default_output_path(video_path, audio_format)
    destination.parent.mkdir(parents=True, exist_ok=True)

    settings = FORMAT_SETTINGS[audio_format]
    command = [
        ffmpeg,
        "-y",
        "-i",
        str(video_path.resolve()),
        "-vn",
        "-acodec",
        settings["codec"],
    ]

    if audio_format in {"mp3", "aac", "m4a", "ogg"}:
        command.extend(["-b:a", bitrate])

    command.append(str(destination.resolve()))

    run_kwargs: dict = {
        "capture_output": True,
        "text": True,
    }
    if quiet and sys.platform == "win32":
        run_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW

    result = subprocess.run(command, **run_kwargs)

    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        raise RuntimeError(f"ffmpeg failed to extract audio.\n{stderr}")

    if not destination.is_file() or destination.stat().st_size == 0:
        raise RuntimeError(f"Audio file was not created: {destination}")

    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract audio from a video and save it as a downloadable file.",
    )
    parser.add_argument(
        "video",
        type=Path,
        help="Path to the input video file (e.g. video.mp4)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output audio file path (default: <video_name>_audio.<format>)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=sorted(FORMAT_SETTINGS),
        default="mp3",
        help="Output audio format (default: mp3)",
    )
    parser.add_argument(
        "-b",
        "--bitrate",
        default="192k",
        help="Audio bitrate for compressed formats (default: 192k)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        output = extract_audio(
            video_path=args.video,
            output_path=args.output,
            audio_format=args.format,
            bitrate=args.bitrate,
        )
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    size_kb = output.stat().st_size / 1024
    print(f"Saved audio to: {output.resolve()}")
    print(f"Format: {args.format.upper()}  |  Size: {size_kb:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
