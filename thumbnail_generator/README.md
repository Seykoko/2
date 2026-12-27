# TOI-Histoire-inspired Thumbnail Generator

Creates original 1280x720 (16:9) YouTube thumbnails from a short title and visual prompt.
The first version is a free, deterministic Pillow-based illustration/layout generator:
it does not call a paid image API and does not copy another channel's thumbnails or assets.

## Run locally
```bash
python -m pip install -r thumbnail_generator/requirements.txt
python thumbnail_generator/generate.py --input thumbnail_generator/input.json --output thumbnail.png
```

## Run on GitHub
Open Actions → **Generate YouTube Thumbnail** → Run workflow.
Edit `thumbnail_generator/input.json` and push it to run automatically.
The PNG is published as an Actions artifact named `youtube-thumbnail`.

## Customize
Edit `thumbnail_generator/input.json`:
- `title`: short, bold headline (recommended 2–5 words)
- `subtitle`: optional supporting phrase
- `topic`: scene subject used to choose visual elements
- `accent`: hex accent color

Output: `thumbnail.png` (1280×720 PNG).

## Design direction
Original rounded-head characters, expressive faces, strong silhouette, layered scene depth,
high contrast, warm/cool lighting and large readable typography. This is a procedural
illustration starter, not a photorealistic/AI 3D renderer. An image-generation API can be
added later if you provide an API key.
