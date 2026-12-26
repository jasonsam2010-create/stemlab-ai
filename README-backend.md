# STEMLAB AI — Streamlit backend

This is an experimental CPU-based Demucs backend for four-stem separation.

## Files
- `app.py`: Streamlit interface and Demucs processing
- `requirements.txt`: Python dependencies
- `packages.txt`: system package for FFmpeg

## Streamlit Community Cloud setup
- Repository: your `stemlab-ai` GitHub repository
- Branch: `main`
- Main file path: `app.py`

## Important limitations
Demucs is computationally intensive. Streamlit Community Cloud's free CPU/memory/time limits may be insufficient for some audio files. This prototype caps uploads at 15 MB and processing at 15 minutes, but those limits do not guarantee successful processing. It is not an unlimited free service.

Audio is processed in a temporary directory and is not intentionally persisted by this app.
Only process audio you own or have permission to use.
