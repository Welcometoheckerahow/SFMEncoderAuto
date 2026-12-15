"""Core services for SFM Auto-Encoder (clean-room reconstruction).

This module intentionally uses only the Python standard library. It provides
folder watching, FFmpeg discovery/probing, image-sequence selection and MP4
encoding. It is a reconstructed implementation, not the original source.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Optional

IMAGE_EXTENSIONS = {".png", ".tga", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".exr"}

@dataclass
class FFmpegInfo:
    path: str
    version: str
    encoders: tuple[str, ...]

@dataclass
class EncodeResult:
    output: str
    frame_count: int
    duration: float

class EncodeCancelled(Exception):
    """Raised when an encoding operation is cancelled by the user."""


def find_ffmpeg(explicit_path: str = "") -> str:
    """Find ffmpeg.exe, preferring an explicitly configured executable."""
    candidates = [explicit_path, shutil.which("ffmpeg"), shutil.which("ffmpeg.exe")]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(Path(candidate).resolve())
    raise FileNotFoundError("FFmpeg was not found. Select ffmpeg.exe manually.")


def probe_ffmpeg(path: str) -> FFmpegInfo:
    exe = find_ffmpeg(path)
    version_run = subprocess.run([exe, "-version"], capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=15)
    if version_run.returncode != 0:
        raise RuntimeError(version_run.stderr.strip() or "FFmpeg could not be started")
    first_line = (version_run.stdout or "").splitlines()
    version = first_line[0] if first_line else "FFmpeg (version unknown)"
    enc_run = subprocess.run([exe, "-hide_banner", "-encoders"], capture_output=True,
                             text=True, encoding="utf-8", errors="replace", timeout=20)
    encoders = tuple(sorted(set(re.findall(r"\b(libx264|h264_nvenc|h264_amf|h264_qsv|mpeg4)\b", enc_run.stdout))))
    return FFmpegInfo(exe, version, encoders)


def natural_key(path: Path):
    """Sort frame names naturally: frame2.png before frame10.png."""
    return [int(part) if part.isdigit() else part.lower()
            for part in re.split(r"(\d+)", path.name)]


def pick_sequence(folder: str | Path) -> list[Path]:
    root = Path(folder)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    files = [p for p in root.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS]
    return sorted(files, key=natural_key)


def _sequence_pattern(files: list[Path]) -> tuple[str, int]:
    """Return an FFmpeg %0Nd pattern and first frame index when possible."""
    if not files:
        raise ValueError("No supported image frames were found")
    # SFM renders normally use a common basename and a numbered suffix.
    parsed = []
    for file in files:
        match = re.match(r"^(.*?)(\d+)$", file.stem)
        if not match:
            parsed = []
            break
        parsed.append((match.group(1), int(match.group(2)), len(match.group(2)), file.suffix))
    if parsed and len({(x[0], x[2], x[3]) for x in parsed}) == 1:
        prefix, first, width, ext = parsed[0]
        numbers = [x[1] for x in parsed]
        if numbers == list(range(numbers[0], numbers[0] + len(numbers))):
            return str(files[0].parent / f"{prefix}%0{width}d{ext}"), first
    # A concat manifest is used for irregular filenames/gaps.
    return "", 0


def encode_sequence(folder: str | Path, ffmpeg_path: str, output_path: str,
                    fps: float = 24.0, encoder: str = "libx264", crf: int = 16,
                    audio: bool = True, cancel_event: Optional[threading.Event] = None,
                    progress: Optional[Callable[[int, int], None]] = None,
                    log: Optional[Callable[[str], None]] = None) -> EncodeResult:
    """Encode a rendered image sequence to MP4 using FFmpeg."""
    files = pick_sequence(folder)
    if not files:
        raise ValueError(f"No image frames found in: {folder}")
    if fps <= 0:
        raise ValueError("FPS must be greater than zero")
    exe = find_ffmpeg(ffmpeg_path)
    output = Path(output_path).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    pattern, start_number = _sequence_pattern(files)
    manifest = None
    if pattern:
        input_args = ["-framerate", str(fps), "-start_number", str(start_number), "-i", pattern]
    else:
        manifest = output.parent / f".{output.stem}_frames.txt"
        with manifest.open("w", encoding="utf-8", newline="\n") as stream:
            for file in files:
                escaped = str(file.resolve()).replace("'", "'\\''")
                stream.write(f"file '{escaped}'\n")
                stream.write(f"duration {1.0 / fps:.9f}\n")
            stream.write(f"file '{str(files[-1].resolve()).replace(chr(39), chr(39)+chr(92)+chr(39)+chr(39))}'\n")
        input_args = ["-f", "concat", "-safe", "0", "-i", str(manifest)]

    args = [exe, "-hide_banner", "-y", *input_args]
    wav_files = sorted(Path(folder).glob("*.wav")) if audio else []
    if wav_files:
        args += ["-i", str(wav_files[0])]
    args += ["-c:v", encoder]
    if encoder == "libx264":
        args += ["-preset", "medium", "-crf", str(max(0, min(51, int(crf))))]
    elif encoder == "mpeg4":
        args += ["-q:v", str(max(1, min(31, round(int(crf) / 2))))]
    args += ["-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    if wav_files:
        args += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    else:
        args += ["-an"]
    args += [str(output)]

    if log:
        log(f"Кадров найдено: {len(files)}")
        log("Запуск FFmpeg: " + " ".join(args[1:]))
    started = time.monotonic()
    process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding="utf-8", errors="replace", bufsize=1)
    try:
        while process.poll() is None:
            if cancel_event and cancel_event.is_set():
                process.terminate()
                try: process.wait(timeout=3)
                except subprocess.TimeoutExpired: process.kill()
                raise EncodeCancelled("Encoding was cancelled")
            time.sleep(0.15)
        _, stderr = process.communicate()
        if process.returncode != 0:
            raise RuntimeError(stderr[-5000:] or f"FFmpeg exited with code {process.returncode}")
        if progress:
            progress(len(files), len(files))
        return EncodeResult(str(output), len(files), time.monotonic() - started)
    finally:
        if manifest and manifest.exists():
            try: manifest.unlink()
            except OSError: pass


class Watcher:
    """Small polling watcher that reports newly completed frame batches."""
    def __init__(self, folders: Iterable[str], callback: Callable[[str], None],
                 interval: float = 2.0, quiet_seconds: int = 45):
        self.folders = [str(Path(p)) for p in folders]
        self.callback = callback
        self.interval = max(0.5, interval)
        self.quiet_seconds = max(1, int(quiet_seconds))
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._seen: dict[str, tuple[int, float, float]] = {}
        self._sent: set[str] = set()

    def start(self):
        if self._thread and self._thread.is_alive(): return
        self._stop.clear()
        # Establish a baseline so frames already present when watching starts
        # are not mistaken for a newly completed render.
        for folder in self.folders:
            try:
                frames = pick_sequence(folder)
                if frames:
                    key = str(Path(folder).resolve())
                    self._seen[key] = (len(frames), max(p.stat().st_mtime for p in frames), time.time())
                    self._sent.add(key)
            except OSError:
                pass
        self._thread = threading.Thread(target=self._run, name="SFM-folder-watcher", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _run(self):
        while not self._stop.wait(self.interval):
            for folder in self.folders:
                try: frames = pick_sequence(folder)
                except (OSError, NotADirectoryError): continue
                if not frames: continue
                key = str(Path(folder).resolve())
                signature = (len(frames), max(p.stat().st_mtime for p in frames))
                previous = self._seen.get(key)
                now = time.time()
                if previous is None or previous[0] != signature[0] or previous[1] != signature[1]:
                    self._seen[key] = (signature[0], signature[1], now)
                    self._sent.discard(key)
                elif now - previous[2] >= self.quiet_seconds and key not in self._sent:
                    self._sent.add(key)
                    self.callback(folder)

# Additional APIs identified in the original sfm_core bytecode. These are
# reconstructed implementations; exact original semantics are not yet proven.
from dataclasses import field
from fractions import Fraction

FPS_RE = re.compile(r"^\d+(?:\.\d+)?(?:/\d+)?$")
FRAME_RE = re.compile(r"^(?P<prefix>.*?)(?P<num>\d+)(?P<ext>\.[A-Za-z0-9]+)$")


def parse_fps(value: str | int | float) -> float:
    """Parse an FPS value such as 24, 23.976 or 24000/1001."""
    text = str(value).strip()
    if not FPS_RE.fullmatch(text):
        raise ValueError(f"Invalid FPS value: {value!r}")
    try:
        fps = float(Fraction(text))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"Invalid FPS value: {value!r}") from exc
    if not (0 < fps <= 1000):
        raise ValueError("FPS must be greater than 0 and no more than 1000")
    return fps


def iter_dirs(root: str | Path, max_depth: int = 4):
    """Yield directories below root, bounded to avoid unbounded SFM scans."""
    base = Path(root)
    if not base.is_dir():
        return
    base_depth = len(base.resolve().parts)
    for current, dirs, _files in os.walk(base):
        current_path = Path(current)
        depth = len(current_path.resolve().parts) - base_depth
        dirs[:] = [d for d in dirs if not (current_path / d).is_symlink()]
        if depth >= max(0, int(max_depth)):
            dirs[:] = []
        yield current_path


def pick_audio(folder: str | Path) -> Path | None:
    """Choose a WAV soundtrack from a render folder.

    Matching basename is preferred; otherwise the most recently modified WAV
    is selected. This is a safe, deterministic reconstruction of the original
    audio-selection helper, whose exact tie-breaking rules remain unverified.
    """
    root = Path(folder)
    wavs = [p for p in root.iterdir() if p.is_file() and p.suffix.lower() == ".wav"]
    if not wavs:
        return None
    frames = pick_sequence(root)
    if frames:
        prefix_match = FRAME_RE.match(frames[0].name)
        if prefix_match:
            prefix = prefix_match.group("prefix").lower()
            matching = [p for p in wavs if p.stem.lower() == prefix.rstrip("_-. ")]
            if matching:
                wavs = matching
    return max(wavs, key=lambda p: (p.stat().st_mtime, p.name.lower()))


def unique_path(path: str | Path) -> Path:
    """Return a non-existing output path by adding a numbered suffix."""
    target = Path(path)
    if not target.exists():
        return target
    for number in range(1, 100_000):
        candidate = target.with_name(f"{target.stem} ({number}){target.suffix}")
        if not candidate.exists():
            return candidate
    raise RuntimeError(f"Could not find a free output name for {target}")


@dataclass
class FolderState:
    """State used to decide whether a render folder has become quiet."""
    last_change: float = 0.0
    last_count: int = 0
    max_gap: float = 0.0
    done_sig: tuple[int, int, int] | None = None
    queued: bool = False


class Job:
    """Small cancellable FFmpeg job state holder."""
    def __init__(self):
        self.cancel = threading.Event()
        self.proc: subprocess.Popen | None = None

    def request_cancel(self):
        self.cancel.set()
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
