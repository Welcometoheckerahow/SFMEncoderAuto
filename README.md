# SFM Auto-Encoder

An open-source **partial reconstruction** of a Windows utility that watches Source Filmmaker render folders and encodes image sequences to MP4 with FFmpeg.

> **Recovery status:** the uploaded executable was inspected and its embedded Python 3.15 bytecode modules were extracted. The original `.py` source was not recovered. Code in `src/` is a clean-room reconstruction based on the visible application, embedded metadata and behavioral clues; it is not guaranteed to match the original program. See [`recovery/RECOVERY_REPORT.md`](recovery/RECOVERY_REPORT.md) before treating this repository as a faithful restoration.

## What is known about the original

The original executable is a 64-bit Windows PyInstaller application bundling `python315.dll` and Tk/Tcl. Its embedded modules expose functionality for FFmpeg discovery, recursive render-folder scanning, image-sequence and WAV selection, FPS parsing, CPU x264 / NVIDIA NVENC / AMD AMF / Intel QSV encoding, unique output naming, cancellable jobs, progress reporting and pre-render checks.

## Current reconstructed implementation

- Tkinter desktop interface based on the supplied screenshot.
- FFmpeg discovery and basic encoder probing.
- Image-sequence selection and MP4 encoding.
- Optional WAV audio, manual encoding and folder watching.
- Cancellation and optional deletion of source frames after successful encoding.

Not all original behavior is implemented yet. Consult the recovery report for known gaps. Do not use automatic deletion on valuable renders until you have tested the application with disposable data.

## Requirements

- Windows 10/11 recommended.
- Python 3.10+ for the reconstructed source (Tkinter must be available).
- FFmpeg installed or selected in the application.

The original executable bundles CPython 3.15; the reconstructed source is not tied to that bytecode runtime.

## Run from source

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src\sfm_encoder.py
```

## Build a Windows executable

```powershell
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed `
  --name "SFM Auto-Encoder" `
  --paths src src\sfm_encoder.py
```

The executable is written to `dist/`. FFmpeg is not bundled; provide your own FFmpeg installation.

## Tests

```powershell
python -m pytest
```

Tests currently cover only a small portion of the reconstructed core. Passing tests do not establish parity with the original executable.

## Repository map

```text
src/                         Reconstructed Python application
  sfm_encoder.py              Tkinter UI and job worker
  sfm_core.py                 FFmpeg and folder-watching logic
 tests/                       Tests for reconstructed code
 recovery/
  RECOVERY_REPORT.md          Evidence, findings and known gaps
  original-bytecode/          Extracted original bytecode artifacts
 README.md                    English documentation
 README_RU.md                 Russian documentation
 CONTRIBUTING.md              Contribution guidelines
 LICENSE                      MIT license for this reconstruction
```

## License and provenance

The reconstructed source is distributed under the MIT License in this repository. The original executable and extracted bytecode are included only as recovery evidence supplied by the project owner; their redistribution rights should be confirmed before publishing those artifacts publicly. If in doubt, remove `recovery/original-bytecode/` from a public release and keep it privately for recovery work.
