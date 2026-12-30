import asyncio
import os
from pathlib import Path

import edge_tts

async def main():
    text = os.environ.get("NARRATION_TEXT", "").strip()
    voice = os.environ.get("TTS_VOICE", "fr-FR-DeniseNeural").strip()
    if not text:
        raise SystemExit("NARRATION_TEXT is required.")
    output = Path("public/narration.mp3")
    output.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(output))
    print(f"Generated {output} using {voice}")

if __name__ == "__main__":
    asyncio.run(main())
