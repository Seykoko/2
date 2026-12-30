import { Config } from "@remotion/cli/config";

// Use Chromium's ANGLE backend for WebGL rendering on GitHub-hosted Linux runners.
Config.setChromiumOpenGlRenderer("angle");
