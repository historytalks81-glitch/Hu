# Rick's-Clips-style 5-second preview

Vertical 1080x1920, 30 fps, 5 s. Built from your 7 reference Shorts: flat cartoon stick figure in an illustrated room,
slow camera push-in, cool vignette, and word-by-word white captions with a black outline.

## Render on GitHub
1. Create a new repo and upload everything in this folder (keep `.github/`).
2. Open the **Actions** tab -> **Render preview** -> **Run workflow** (it also runs on every push).
3. When it finishes, download `preview.mp4` from the run's **Artifacts**.

## Change it
Edit `WORDS` (the narration), the colors, or the character in `render.py`, then push again.
Local test: `pip install -r requirements.txt && python render.py` (needs ffmpeg). `WIDTH=540` gives a fast low-res draft.
