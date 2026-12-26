import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
import streamlit as st
import sys
import importlib.util

st.set_page_config(page_title="STEMLAB AI — Stem Separator", page_icon="🎧", layout="centered")

st.title("🎧 STEMLAB AI")
st.subheader("One Song. Four Stems.")
st.write("Python executable:", sys.executable)
st.write(
    "Demucs installed:",
    importlib.util.find_spec("demucs") is not None
)
st.write("Separate an audio track into vocals, drums, bass and other instruments.")

st.info(
    "Experimental free-hosted backend. Processing is CPU-intensive and may fail on "
    "free hosting limits, especially for long or high-resolution audio. Your audio is "
    "processed in temporary storage and is not intentionally kept after the session."
)

uploaded = st.file_uploader(
    "Choose an audio file",
    type=["mp3", "wav"],
    accept_multiple_files=False,
    key="audio_upload",
)

if uploaded:
    st.success("Audio uploaded successfully!")
    st.write("Filename:", uploaded.name)
    st.write("File size:", uploaded.size, "bytes")

if uploaded is not None:
    st.success(f"File received: {uploaded.name}")
max_mb = 15

if uploaded:
    size_mb = uploaded.size / (1024 * 1024)
    st.write(f"Selected: **{uploaded.name}** ({size_mb:.1f} MB)")
    if size_mb > max_mb:
        st.error(f"Please choose a file smaller than {max_mb} MB for this experimental demo.")
        uploaded = None

if uploaded and st.button("Separate stems", type="primary", use_container_width=True):
    progress = st.empty()
    try:
        with tempfile.TemporaryDirectory(prefix="stemlab_") as temp_dir:
            root = Path(temp_dir)
            input_path = root / Path(uploaded.name).name
            output_dir = root / "separated"
            input_path.write_bytes(uploaded.getvalue())

            progress.info("Loading the AI model and separating audio. This may take several minutes…")
            command = [
    sys.executable, "-m", "demucs",
                "-n", "htdemucs",
"--shifts", "1",
"--overlap", "0.1",
                "-o", str(output_dir),
                str(input_path),
            ]
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=900,
                check=False,
            )

            if result.returncode != 0:
                details = (result.stderr or result.stdout or "Unknown processing error")[-3500:]
                st.error("The AI separation process could not complete. Free hosting may not have enough memory or processing time.")
                with st.expander("Technical details"):
                    st.code(details)
                st.stop()

            track_name = input_path.stem
            stem_dir = output_dir / "htdemucs" / track_name
            stem_names = ["vocals", "drums", "bass", "other"]
            missing = [name for name in stem_names if not (stem_dir / f"{name}.wav").exists()]
            if missing:
                st.error("The model finished, but some expected output files were missing: " + ", ".join(missing))
                st.stop()

            zip_path = root / "stemlab_stems.zip"
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
                for name in stem_names:
                    archive.write(stem_dir / f"{name}.wav", arcname=f"{name}.wav")

            st.success("Separation completed!")
            st.download_button(
                "⬇️ Download all four stems (ZIP)",
                data=zip_path.read_bytes(),
                file_name=f"{track_name}_stems.zip",
                mime="application/zip",
                use_container_width=True,
            )
            for name in stem_names:
                file_path = stem_dir / f"{name}.wav"
                st.download_button(
                    f"Download {name.title()}.wav",
                    data=file_path.read_bytes(),
                    file_name=f"{name}.wav",
                    mime="audio/wav",
                    key=f"download_{name}",
                    use_container_width=True,
                )
            progress.empty()
    except subprocess.TimeoutExpired:
        st.error("Processing exceeded the 15-minute limit. Try a shorter audio file.")
    except Exception as exc:
        st.error(f"Something went wrong: {exc}")

st.caption("Only upload audio you own or have permission to process. This is an experimental prototype, not a guaranteed unlimited service.")
