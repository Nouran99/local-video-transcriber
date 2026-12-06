#!/usr/bin/env bash
# Linux setup for transcribe.py: system packages, a Python venv, faster-whisper.
# Usage: bash setup_linux.sh [--no-model]   (--no-model skips pre-downloading the medium model)
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="${VENV_DIR:-$DIR/.venv}"
PRELOAD=1
[ "${1:-}" = "--no-model" ] && PRELOAD=0

log() { printf '\n==> %s\n' "$*"; }
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"

log "Installing system packages (python3, venv, pip, ffmpeg)"
if command -v apt-get >/dev/null; then
  $SUDO apt-get update
  $SUDO apt-get install -y python3 python3-venv python3-pip ffmpeg
elif command -v dnf >/dev/null; then
  $SUDO dnf install -y python3 python3-pip ffmpeg-free || $SUDO dnf install -y python3 python3-pip ffmpeg
elif command -v pacman >/dev/null; then
  $SUDO pacman -S --needed --noconfirm python python-pip ffmpeg
elif command -v zypper >/dev/null; then
  $SUDO zypper install -y python3 python3-pip ffmpeg
else
  echo "Unsupported package manager. Install python3, python3-venv, pip and ffmpeg yourself, then re-run." >&2
  exit 1
fi

log "Creating virtualenv at $VENV"
python3 -m venv "$VENV"
"$VENV/bin/pip" install --upgrade pip
"$VENV/bin/pip" install faster-whisper

if [ "$PRELOAD" -eq 1 ]; then
  log "Downloading the medium model (~1.5GB, one time)"
  "$VENV/bin/python" -c "from faster_whisper import WhisperModel; WhisperModel('medium', device='cpu', compute_type='int8'); print('model ready')"
fi

cat > "$DIR/run.sh" <<RUN
#!/usr/bin/env bash
exec "$VENV/bin/python" "$DIR/transcribe.py" "\$@"
RUN
chmod +x "$DIR/run.sh"

log "Done. Run:  $DIR/run.sh \"/path/to/videos\""
