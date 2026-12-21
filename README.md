# Distributed ColdFusion Documentary Render Farm

This repository is the **Master Orchestrator** for a 70-repository GitHub Actions farm. Each worker pulls the latest Blender engine and episode JSON from this repository; worker repositories contain only the reusable workflow, not a duplicate engine.

## Exact frame allocation
- 60 active workers × 30 frames = 1,800 frames / 60 seconds.
- 10 standby workers are reserved for failover.
- worker-01: frames 1–30; worker-02: 31–60; … worker-60: 1771–1800.
- Output: 1920×1080, 16:9, exactly 30 FPS, H.264, yuv420p.

## Three setup steps

1. **Add the secret.** In the Master Repo, open Settings → Secrets and variables → Actions → New repository secret. Name it `GH_FARM_PAT`. The token needs permission to dispatch repository events in every worker repo, read the master repository, and create/update Release assets in the master repository. Add the same secret to all 70 worker repos.
2. **Fill in all 70 repository names.** Edit `config/workers.json`. Replace the example `Seykoko/worker-XX` values with the exact existing `owner/repo` names. Keep exactly 60 `active` and 10 `standby` entries. All repositories must exist and have Actions enabled.
3. **Install the worker workflow.** Copy `worker_template/.github/workflows/worker_render.yml` to `.github/workflows/worker_render.yml` in each of the 70 worker repositories. Ensure each worker has the `GH_FARM_PAT` secret.

## Run the farm
1. Finalize the selected episode's JSON and 140–150-word narration in `scripts/episodes/ep_01_script.md`.
2. In Master Repo → Actions, run **Master Dispatch — 60 Active Render Workers**.
3. The master prepares voiceover/subtitles/SFX and an asset bundle, creates the Release, and dispatches 60 active workers.
4. The monitor checks Release assets, assigns missing chunks to standby repositories, then triggers assembly when all 60 ZIPs exist.
5. **Master Assemble** downloads all chunks, verifies every frame from 000001 through 001800, encodes the MP4 and uploads it to the same Release.

## Main files
- `config/workers.json`: exact 70-worker registry and frame map.
- `.github/workflows/master_dispatch.yml`: preparation, Release creation, dispatch and monitoring.
- `worker_template/.github/workflows/worker_render.yml`: workflow template for each worker.
- `scripts/dispatch_workers.py`: dispatches active chunks.
- `scripts/monitor_and_failover.py`: polls assets and assigns standby workers.
- `.github/workflows/master_assemble.yml`: validates 1,800 frames and publishes MP4.
- `scripts/generate_audio.py`: edge-tts narration, subtitles and generated SFX.
- `scripts/fetch_assets.py`: optional rembg cutouts; otherwise the scene engine uses procedural 3D visuals.

## Important limitations
- The 70 worker repositories are **not created automatically**. They must exist before dispatch.
- This master cannot install workflows or secrets in other repositories; complete the three setup steps first.
- GitHub-hosted runners are not guaranteed to have a GPU. The worker workflow uses headless Blender with xvfb/Mesa software OpenGL.
- GitHub account/org concurrency limits, Actions minutes, API rate limits and Release asset limits still apply. 70 repositories do not guarantee 70 simultaneous runners.
- The narration file is currently a placeholder. Audio generation intentionally stops until a real 140–150-word script is added.
- A PAT is never hardcoded; workflows access it only through `${{ secrets.GH_FARM_PAT }}`.
