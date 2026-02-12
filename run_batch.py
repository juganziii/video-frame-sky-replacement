#!/usr/bin/env python3
"""Batch video frame extraction and optional sky-replacement processing."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable


SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}
DEFAULT_PROMPT = (
    "Replace the sky with a cinematic sunset sky, keeping foreground details realistic."
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract frames from videos and optionally run sky-replacement processing."
    )
    parser.add_argument(
        "--videos_dir", default="videos", type=Path, help="Directory containing input videos"
    )
    parser.add_argument(
        "--frames_dir", default="frames", type=Path, help="Directory for extracted frames"
    )
    parser.add_argument(
        "--edited_dir",
        default="edited",
        type=Path,
        help="Directory for edited outputs",
    )
    parser.add_argument(
        "--video",
        type=str,
        help="Single video filename inside --videos_dir to process (e.g. sample.mp4)",
    )
    parser.add_argument(
        "--fps",
        type=float,
        default=1.0,
        help="Frame extraction rate in FPS (default: 1.0)",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default=DEFAULT_PROMPT,
        help="Prompt used for sky replacement",
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Only extract frames and print the prompt; no API calls are made.",
    )
    return parser.parse_args()


def ensure_ffmpeg() -> None:
    missing = [tool for tool in ("ffmpeg", "ffprobe") if shutil.which(tool) is None]
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(
            f"Missing required tool(s): {joined}. Install ffmpeg and ensure these binaries are on PATH."
        )


def list_videos(videos_dir: Path, one_video: str | None) -> list[Path]:
    if one_video:
        video = videos_dir / one_video
        if not video.exists():
            raise FileNotFoundError(f"Video not found: {video}")
        return [video]

    videos = sorted(
        p for p in videos_dir.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    )
    if not videos:
        raise FileNotFoundError(
            f"No videos found in {videos_dir} with extensions: {sorted(SUPPORTED_EXTENSIONS)}"
        )
    return videos


def run_command(cmd: Iterable[str]) -> None:
    subprocess.run(list(cmd), check=True)


def extract_frames(video_path: Path, frames_output_dir: Path, fps: float) -> Path:
    target_dir = frames_output_dir / video_path.stem
    target_dir.mkdir(parents=True, exist_ok=True)
    pattern = target_dir / "frame_%06d.jpg"

    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(video_path),
        "-vf",
        f"fps={fps}",
        str(pattern),
    ]
    run_command(cmd)
    return target_dir


def require_openai_client():
    from openai import OpenAI
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError("OPENAI_API_KEY is not set. Export it before running non-dry mode.")
    return OpenAI(api_key=api_key)


def process_video(video_path: Path, args: argparse.Namespace) -> None:
    print(f"\nProcessing video: {video_path}")
    frames_dir = extract_frames(video_path, args.frames_dir, args.fps)
    print(f"Extracted frames to: {frames_dir}")

    if args.dry_run:
        print("Dry-run mode enabled. No API call will be made.")
        print(f"Prompt: {args.prompt}")
        return

    _ = require_openai_client()
    edited_video_dir = args.edited_dir / video_path.stem
    edited_video_dir.mkdir(parents=True, exist_ok=True)
    print("OpenAI client initialized successfully.")
    print("Sky replacement API integration is not implemented in this starter script yet.")
    print(f"Use this prompt when integrating frame editing: {args.prompt}")
    print(f"Placeholder output folder: {edited_video_dir}")


def main() -> int:
    args = parse_args()
    args.videos_dir.mkdir(parents=True, exist_ok=True)
    args.frames_dir.mkdir(parents=True, exist_ok=True)
    args.edited_dir.mkdir(parents=True, exist_ok=True)

    try:
        ensure_ffmpeg()
        videos = list_videos(args.videos_dir, args.video)
        for video in videos:
            process_video(video, args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
