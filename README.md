# SFM Auto-Encoder

**A reconstructed, open-source desktop utility for automatically encoding Source Filmmaker render folders into MP4 videos.**

> This repository is a clean-room reconstruction based on inspection of a compiled Windows executable and the accompanying UI reference. It is not the original source code and is not guaranteed to be byte-for-byte or behaviorally identical to the original application. Some implementation details have been re-created from observable features and embedded module metadata.

## Features

- Watch one or more Source Filmmaker render folders for newly completed image sequences.
- Encode PNG, TGA, JPEG, BMP, TIFF and EXR image sequences to MP4 with FFmpeg.
- Configure output FPS, video encoder and quality (CRF for x264).
- Optionally add the first WAV file found in the render folder.
- Choose an output directory or write the MP4 beside the frames.
- Manually encode a folder, cancel an active job and open the latest output.
- Optionally remove source frames after a successful encode.
- Save application settings between launches.
- No third-party Python packages are required by the reconstructed implementation.

## Requirements

- Windows 10/11 (the original executable was a Windows x64 application; the Python source is intended to be portable where Tkinter and FFmpeg are available).
- Python 3.10 or newer.
- FFmpeg available on `PATH`, or select `ffmpeg.exe` in the application.

## Run from source

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
python src/sfm_encoder.py
```

Tkinter is included with most standard Windows Python installations. On some Linux distributions it is provided by a separate `python3-tk` package.

## Build a Windows executable

Install PyInstaller, then run:

```bash
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed \
  --name "SFM Auto-Encoder" \
  --paths src src/sfm_encoder.py
```

The executable will be written to `dist/SFM Auto-Encoder.exe`. FFmpeg is intentionally not bundled; users select their own FFmpeg binary or install it separately.

## How automatic watching works

The watcher polls configured folders. When the number of frames and the newest frame modification time stop changing for the configured quiet period, the folder is queued for encoding. This is a conservative heuristic: it cannot know with certainty whether SFM has finished rendering. Increase the wait period for slow machines or large renders. Existing folders may be detected after watching starts; test with a disposable render directory before enabling automatic deletion.

## Configuration

Settings are stored in `%APPDATA%/SFM-Auto-Encoder/config.json` on Windows. The file is created automatically.

## Safety notes

- **Delete frames is destructive.** Keep it disabled until you have verified the resulting MP4 and your backup workflow.
- FFmpeg arguments are passed as an argument list, not through a shell.
- Automatic watching is best-effort and should be tested with the user's SFM export settings.
- The current reconstructed watcher does not persist a database of completed jobs across application restarts.

## Project layout

```text
src/
  sfm_encoder.py   Tkinter desktop UI and job worker
  sfm_core.py      FFmpeg, sequence handling and folder watcher
 tests/            Unit tests
```

## License

MIT. See [LICENSE](LICENSE).

## Credits

- [Source Filmmaker](https://www.sourcefilmmaker.com/) by Valve.
- [FFmpeg](https://ffmpeg.org/) for video encoding.
- This project is an independent community reconstruction and is not affiliated with or endorsed by Valve.
