# Contributing

Issues and pull requests are welcome. Please include your Windows version, Python version, FFmpeg version, SFM export format and a short reproduction path when reporting a bug. Do not upload private renders or copyrighted assets unless you have permission to share them.

Before opening a pull request:

1. Run `python -m compileall src tests`.
2. Run `python -m pytest` if pytest is installed.
3. Test encoding with a small disposable image sequence.
4. Keep destructive behavior opt-in and document it.
