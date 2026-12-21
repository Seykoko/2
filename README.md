# ColdFusion-Style Tech & Business Documentary Engine

JSON-driven Blender Python + FFmpeg pipeline for cinematic 16:9 technology, business, AI, finance and science documentaries.

## Output contract
- 1920×1080, 16:9 landscape
- Exactly 30 FPS
- `duration_minutes` accepts **10** or **15**
- 10 minutes = 18,000 frames; 15 minutes = 27,000 frames
- Target narration: approximately 140–150 words/minute
- Resume-safe PNG frame rendering: existing non-empty frames are skipped
- Chapter-level .blend files and separate chapter frame folders

## Repository layout
- `config/episode_01.json`: episode source of truth
- `scripts/scene_templates.py`: reusable cinematic 3D scene templates
- `scripts/builder.py`: validation, frame allocation and chapter .blend generation
- `scripts/_blender_build.py`: internal Blender build entry point
- `scripts/render.py`: resume-safe chapter frame renderer
- `scripts/assemble.py`: FFmpeg encoding, chapter joining and audio mux
- `scripts/episodes/ep_01_script.md`: narration and production checklist
- `assets/characters/`: transparent PNG character cutouts
- `assets/models/`: optional licensed GLB/FBX models
- `assets/audio/`: voiceover.mp3, bgm.mp3 and sfx/

## Local commands
Install Blender 4.x, FFmpeg and Python 3.11+.

Validate frame math and JSON without rendering:
```bash
python scripts/builder.py --config config/episode_01.json --validate-only
```

Build chapter blend files:
```bash
python scripts/builder.py --config config/episode_01.json --blender blender
```

Fast preview (25% resolution):
```bash
python scripts/builder.py --config config/episode_01.json --blender blender --preview
python scripts/render.py --chapter 01 --blender blender --preview
```

Render one chapter or resume it safely:
```bash
python scripts/render.py --chapter 03 --blender blender
```

Render all chapters (IDs 01–05):
```bash
for chapter in 01 02 03 04 05; do python scripts/render.py --chapter "$chapter" --blender blender; done
```

Assemble final MP4:
```bash
python scripts/assemble.py --config config/episode_01.json
```

## GitHub Actions
Open **Actions → ColdFusion Documentary Engine → Run workflow**. Choose the episode JSON, preview mode, and optionally one chapter. Preview renders are uploaded as a workflow artifact. Render long-form output chapter-by-chapter to stay within hosted-runner time and storage limits.

## Scene templates
`versus_stage`, `hardware_reveal`, `network_3d`, `line_chart_3d`, `bar_chart_3d`, `timeline_3d`.

## Character workflow
Do not procedurally sculpt human faces. Place licensed transparent PNG cutouts in `assets/characters/`, then reference them in a scene's `characters` array:
```json
{"file":"assets/characters/ceo_a.png","motion":"slide_left","location":[-2,0,1.5],"scale":[1.2,1.8,1]}
```
Supported motion presets: `slide_left`, `slide_right`, `zoom_in`. Optional 3D assets belong in `assets/models/`.

## Production notes
- The starter config has a placeholder topic; replace topic, scenes, data and narration after choosing the episode.
- Research and fact-check narration. Never invent financial values, dates, quotes or causal claims.
- Use assets with licenses permitting YouTube use and preserve required attribution.
- GitHub-hosted runners are CPU-based unless a GPU runner is explicitly provisioned. A full 10–15 minute 1080p animation may take many hours and produce very large frame artifacts. Preview first and render chapters separately.
- SFX cues are tracked in the script. The current assembler mixes voiceover and BGM; timed SFX placement is a follow-up extension.
