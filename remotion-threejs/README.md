# Remotion + Three.js video generator

This is an isolated Node.js video-rendering project inside the existing Python/Blender master repository. It does not replace or modify the existing Blender render farm.

## Render on GitHub Actions

1. Open the repository's **Actions** tab.
2. Choose **Remotion + Three.js Render**.
3. Press **Run workflow** and provide an MP4 filename.
4. Download the MP4 from the completed run's **Artifacts** section.

The starter composition is 1920×1080, 30 FPS, and 73 seconds. Its 3D animation is deterministic and driven by Remotion's frame number.

## Run locally

```bash
cd remotion-threejs
npm install
npm run dev
npm run render
```

The Remotion packages are pinned to the same exact version to avoid package-version mismatches. Three.js is integrated through React Three Fiber and `@remotion/three`.
