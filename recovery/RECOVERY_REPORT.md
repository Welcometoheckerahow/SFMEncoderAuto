# Original executable recovery report

This report records facts recovered directly from the uploaded `SFM Auto-Encoder.exe`.
It deliberately separates extracted facts from reconstructed behavior.

## Executable facts

- File format: Windows PE32+ GUI executable, x86-64.
- SHA-256 of the supplied executable: `d260c4df19692e27aeeae69c982faf38edc00e7d1c99890b826ce2be59d99852`.
- The PyInstaller archive contains `python315.dll`; the archive's Python version field is `315`. This identifies the bundled runtime as CPython 3.15.
- The PyInstaller archive contains a top-level `sfm_encoder` module (40,463 bytes after decompression), a `PYZ.pyz` archive (1,954,146 bytes), and the `sfm_core` module inside the PYZ archive (32,245 bytes after decompression).
- The executable embeds Tcl/Tk components and `_tkinter.pyd`, consistent with the Tkinter GUI visible in the supplied screenshot.

## Recovered module metadata

The embedded `sfm_encoder` bytecode contains names and constants for:

- `Switch` and `App` GUI classes.
- Configuration load/save and UI construction.
- FFmpeg selection and probing.
- Watch-folder management and automatic start/stop.
- A worker queue, cancellation, progress reporting and job processing.
- Manual encoding, opening the output, and a pre-render check.
- A Windows process-conflict check (`find_conflicting_processes`).
- Russian UI strings matching the supplied screenshot.

The embedded `sfm_core` bytecode contains names and constants for:

- Configuration defaults, `config_path`, `load_config`, `save_config` and `app_dir`.
- `find_ffmpeg` and `probe_ffmpeg`.
- Recursive directory iteration (`iter_dirs`).
- `pick_sequence` and `pick_audio`.
- `parse_fps`.
- `build_input`, including image-sequence patterns and an FFconcat fallback.
- Encoder argument generation for x264, NVENC, AMF and QSV.
- `build_command`, `unique_path`, a cancellable `Job`, `run_ffmpeg`, `encode_sequence` and `FolderState`.

## Important technical limitation

The original modules were recovered as Python 3.15 marshalled bytecode, not `.py` source files. The current execution environment has Python 3.13. A Python 3.15 runtime could not be installed in this session because the download host was unreachable. Therefore the original bytecode has been preserved for future analysis, but it has **not** been decompiled into verified source code here.

The files in `src/` are a clean-room reconstruction. They are not a literal decompilation and must not be described as the original source. In particular, the current reconstructed core does not yet reproduce every recovered original symbol/behavior (including recursive folder scanning, the original FPS parser, FFconcat input builder, unique output naming, process-conflict checks, and the original progress protocol).

## Preserved evidence

`original-bytecode/` contains the decompressed original application module, the decompressed original core module, and the embedded PYZ archive. These are forensic recovery artifacts, not importable source files. Their hashes should be retained when sharing or continuing the recovery.

## Next recovery steps

1. Obtain a CPython 3.15-compatible marshal/disassembly/decompiler toolchain.
2. Reconstruct `sfm_core` first, comparing every recovered function and constant with the current clean-room implementation.
3. Reconstruct `sfm_encoder` and compare widget layout, defaults, configuration keys, event handling and job lifecycle with the screenshot and bytecode metadata.
4. Add regression tests for image ordering, WAV selection, FPS parsing, output naming, all four hardware/software encoders, cancellation, progress parsing, watcher stability and deletion safety.
5. Only then label a release as a high-fidelity restoration. Until then, label it a partial reconstruction.
