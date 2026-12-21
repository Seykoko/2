# ColdFusion-Style Tech & Business Documentary Engine

JSON-driven Blender Python + FFmpeg pipeline for cinematic 60-second technology, business, AI, finance and science mini-documentaries.

## Exact output contract
- 1920×1080 Full HD, 16:9 landscape
- Exactly 30 FPS
- `duration_minutes: 1` = 60 seconds = exactly 1,800 frames
- Narration target: 140–150 spoken words
- 12 scenes, each exactly 150 frames / 5 seconds
- 5 chapters with explicit contiguous frame ranges
- EEVEE Next default, Bezier camera motion, depth of field, dark studio lighting and floating dust
- Resume-safe PNG rendering: non-empty frames are skipped

## Repository layout
- `config/episode_01.json`: single source of truth, including exact frame ranges
- `scripts/scene_templates.py`: six reusable scene templates
- `scripts/builder.py`: validates timing and builds chapter .blend files
- `scripts/_blender_build.py`: internal Blender scene builder
- `scripts/render.py`: resume-safe chapter frame renderer
- `scripts/_blender_render.py`: Blender-side frame loop
- `scripts/assemble.py`: FFmpeg H.264 encoding and audio mixing
- `scripts/episodes/ep_01_script.md`: narration, SFX, thumbnail and asset checklist
- `assets/characters/`: transparent PNG cutouts (no procedural human-face sculpting)
- `assets/models/`: optional licensed GLB/FBX models
- `assets/audio/`: voiceover.mp3, bgm.mp3 and sfx/

## Commands
Install Blender 4.x, FFmpeg and Python 3.11+.

Validate exact frame math and JSON:
```bash
python scripts/builder.py --config config/episode_01.json --validate-only
```

Build chapter .blend files:
```bash
python scripts/builder.py --config config/episode_01.json --blender blender
```

Build low-resolution preview scenes:
```bash
python scripts/builder.py --config config/episode_01.json --blender blender --preview
python scripts/render.py --chapter 01 --blender blender --preview
```

Render all chapters (each chapter can be resumed independently):
```bash
for chapter in 01 02 03 04 05; do python scripts/render.py --chapter "$chapter" --blender blender; done
```

Assemble final MP4 after all 1,800 frames exist:
```bash
python scripts/assemble.py --config config/episode_01.json
```

## GitHub Actions
Open **Actions → ColdFusion Documentary Engine → Run workflow**. Choose the config, preview mode and optional chapter ID. Preview artifacts are uploaded to the workflow run. A 1080p full render is CPU-intensive; render chapter-by-chapter and keep generated PNG/MP4 files out of Git history.

## Scene templates
`versus_stage`, `hardware_reveal`, `network_3d`, `line_chart_3d`, `bar_chart_3d`, `timeline_3d`.

## 2.5D character workflow
Put licensed transparent PNG cutouts in `assets/characters/` and reference them from a scene's `characters` array:
```json
{"file":"assets/characters/ceo_a.png","motion":"slide_left","location":[-2,0,1.5],"scale":[1.2,1.8,1]}
```
Supported presets: `slide_left`, `slide_right`, `zoom_in`. No human faces are sculpted procedurally. Optional pre-rigged GLB/FBX assets go in `assets/models/`.

## Production integrity
- The starter episode topic and narration remain placeholders until the user selects a story.
- Verify dates, quotes, technical specifications and financial figures against reliable sources.
- Use assets with licenses permitting YouTube use; preserve attribution where required.
- GitHub-hosted runners are not assumed to have a GPU. Preview before full rendering.
