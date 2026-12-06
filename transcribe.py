#!/usr/bin/env python3
"""Transcribe every video in a folder, one by one, locally (faster-whisper, CPU).

Usage:
  pip install faster-whisper
  python transcribe.py "C:\\path\\to\\videos"
  python transcribe.py FOLDER --model medium --language ar

Finished videos are written to done.txt (inside FOLDER, one relative path per line).
On every run the script reads done.txt first and only processes videos NOT in it.
Output: FOLDER/transcripts/<video name>.txt and .srt
If a video fails, it is NOT added to done.txt. Its relative path and the exact error
(type, message and full traceback) are appended to FOLDER/failed.txt, and the run continues
with the next video. Failed videos are tried again on the next run.
"""
import argparse, sys, traceback, datetime
from pathlib import Path

EXTS = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v", ".flv", ".wmv", ".mp3", ".wav", ".m4a"}


def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--model", default="medium", help="medium (default) or small")
    ap.add_argument("--language", default=None, help="e.g. ar, en. Default: auto-detect")
    ap.add_argument("--done-file", default=None, help="default: FOLDER/done.txt")
    a = ap.parse_args()

    folder = Path(a.folder).expanduser().resolve()
    if not folder.is_dir():
        sys.exit(f"Folder not found: {folder}")
    done_file = Path(a.done_file) if a.done_file else folder / "done.txt"
    out_dir = folder / "transcripts"
    failed_file = folder / "failed.txt"

    done = set()
    if done_file.exists():
        done = {l.strip() for l in done_file.read_text(encoding="utf-8").splitlines() if l.strip()}

    videos = sorted(p for p in folder.rglob("*")
                    if p.is_file() and p.suffix.lower() in EXTS and out_dir not in p.parents)
    todo = [p for p in videos if p.relative_to(folder).as_posix() not in done]
    print(f"Found {len(videos)} videos, {len(done)} already done, {len(todo)} to do.")
    if not todo:
        return

    from faster_whisper import WhisperModel
    print(f"Loading model '{a.model}' (CPU, int8)...")
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    out_dir.mkdir(exist_ok=True)

    failures = 0
    for i, v in enumerate(todo, 1):
        rel = v.relative_to(folder).as_posix()
        print(f"[{i}/{len(todo)}] {rel} ...", flush=True)
        try:
            segs, info = model.transcribe(str(v), language=a.language, vad_filter=True)
            stem = rel.replace("/", "__")
            srt_tmp = out_dir / (stem + ".srt.part")
            txt_tmp = out_dir / (stem + ".txt.part")
            with open(srt_tmp, "w", encoding="utf-8") as srt, open(txt_tmp, "w", encoding="utf-8") as txt:
                for n, s in enumerate(segs, 1):
                    text = s.text.strip()
                    srt.write(f"{n}\n{ts(s.start)} --> {ts(s.end)}\n{text}\n\n")
                    txt.write(text + "\n")
            srt_tmp.replace(out_dir / (stem + ".srt"))
            txt_tmp.replace(out_dir / (stem + ".txt"))
        except Exception as e:
            err = f"{type(e).__name__}: {e}"
            print(f"FAILED: {rel} -> {err}", flush=True)
            with open(failed_file, "a", encoding="utf-8") as f:
                f.write(f"=== {rel} | {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n{err}\n{traceback.format_exc()}\n")
            failures += 1
            for p in out_dir.glob("*.part"):
                p.unlink()
            continue
        with open(done_file, "a", encoding="utf-8") as f:
            f.write(rel + "\n")
        print(f"done: {rel} (language: {info.language})", flush=True)
    print(f"Finished. {failures} failed (see failed.txt)." if failures else "All videos finished.")


if __name__ == "__main__":
    main()
