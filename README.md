# Video Frame Sky Replacement (Batch Script)

This repo contains a starter script, `run_batch.py`, for extracting video frames and preparing a sky-replacement workflow.

## 1) Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) Set your OpenAI API key

```bash
export OPENAI_API_KEY="your_api_key_here"
```

> `OPENAI_API_KEY` is only required for non-dry mode. You can run extraction-only dry-runs without it.

## 3) Install FFmpeg

`run_batch.py` requires `ffmpeg` and `ffprobe` to be available on your PATH.

- Ubuntu/Debian:
  ```bash
  sudo apt-get update
  sudo apt-get install -y ffmpeg
  ```
- macOS (Homebrew):
  ```bash
  brew install ffmpeg
  ```
- Windows (Chocolatey):
  ```powershell
  choco install ffmpeg
  ```

Validate install:

```bash
ffmpeg -version
ffprobe -version
```

## 4) Place videos

Put one or more source videos in `./videos`.

## 5) Run in dry-run mode first (no API calls)

```bash
python run_batch.py --dry_run
```

Dry-run behavior:
- Extracts frames into `./frames/<video_name>/`
- Prints the prompt that will be used for sky replacement
- Does **not** call the OpenAI API

You can also run one specific video:

```bash
python run_batch.py --dry_run --video sample.mp4
```

## 6) Run normal mode

```bash
python run_batch.py --video sample.mp4
```

Current normal mode validates `OPENAI_API_KEY` and prepares output directories in `./edited/<video_name>/`. API-based frame editing is left as a clear integration point in the script.

## Script options

```bash
python run_batch.py --help
```

Key options:
- `--videos_dir` (default: `videos`)
- `--frames_dir` (default: `frames`)
- `--edited_dir` (default: `edited`)
- `--video` to process one file
- `--fps` to control extraction rate
- `--prompt` for sky-replacement prompt text
- `--dry_run` for extraction-only validation
