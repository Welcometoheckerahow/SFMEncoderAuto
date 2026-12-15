# SFM Auto-Encoder

An open-source **partial reconstruction** of a Windows utility that watches Source Filmmaker render folders and encodes image sequences to MP4 with FFmpeg.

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
