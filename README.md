# Local Video Transcriber

Transcribe a folder of videos (or audio files) locally with [faster-whisper](https://github.com/SYSTRAN/faster-whisper). CPU only, int8. No API, no cost, nothing leaves your machine.

## What it does

- Processes videos one by one, including subfolders.
- After each video it prints `done: <name>` and appends the relative path to `FOLDER/done.txt`.
- On every run it reads `done.txt` first and only processes videos that are not in it, so you can stop and resume.
- Output goes to `FOLDER/transcripts/` as `.txt` and `.srt` per video. Files are written as `.part` and renamed at the end, so there are no half-written outputs.
- If a video fails, it is NOT added to `done.txt`. The relative path, time, exact error (type and message) and full traceback are appended to `FOLDER/failed.txt`. The run continues with the next video. Failed videos are retried on the next run.
- Supported: mp4, mkv, mov, avi, webm, m4v, flv, wmv, mp3, wav, m4a.

## Setup on Linux

```bash
git clone https://github.com/Nouran99/local-video-transcriber.git
cd local-video-transcriber
bash setup_linux.sh
```

The script installs python3, venv, pip and ffmpeg (apt, dnf, pacman or zypper), creates `.venv`, installs faster-whisper, pre-downloads the medium model (~1.5GB), and creates `run.sh`. Use `bash setup_linux.sh --no-model` to skip the model download (it then downloads on first run).

## Usage

```bash
./run.sh "/path/to/videos"
./run.sh "/path/to/videos" --language ar
./run.sh "/path/to/videos" --model small
```

Options:

| Option | Default | Meaning |
| --- | --- | --- |
| `--model` | `medium` | `medium` or `small` (any faster-whisper model name also works) |
| `--language` | auto-detect | e.g. `ar`, `en` |
| `--done-file` | `FOLDER/done.txt` | where finished videos are tracked |

## Manual setup (Windows or macOS)

```bash
pip install faster-whisper
python transcribe.py "PATH_TO_FOLDER"
```

On Windows and macOS, install ffmpeg yourself first.

## Notes

- The done list uses relative paths. Renaming or moving a video makes it count as new.
- To redo a video, delete its line from `done.txt`.
- medium is more accurate (better for Arabic) but slow on CPU. small is roughly near real time.
- Tested with a stub model (skip, resume, failure logging, `.srt` format). Real Whisper decoding was not tested by the author, so try one short video first.
