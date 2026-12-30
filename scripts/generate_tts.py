import json
import os
from pathlib import Path

from google.cloud import texttospeech
from google.oauth2 import service_account


def main():
    narration = os.environ.get("NARRATION_TEXT", "").strip()
    voice_name = os.environ.get("TTS_VOICE", "en-US-Neural2-F").strip()
    credentials_json = os.environ.get("GCP_TTS_CREDENTIALS", "").strip()

    if not narration:
        raise SystemExit("NARRATION_TEXT is required.")
    if not credentials_json:
        raise SystemExit(
            "GCP_TTS_CREDENTIALS is missing. Add the Google service-account JSON "
            "as a GitHub Actions repository secret."
        )

    try:
        service_account_info = json.loads(credentials_json)
    except json.JSONDecodeError as exc:
        raise SystemExit("GCP_TTS_CREDENTIALS must contain valid service-account JSON.") from exc

    credentials = service_account.Credentials.from_service_account_info(
        service_account_info
    )
    client = texttospeech.TextToSpeechClient(credentials=credentials)

    synthesis_input = texttospeech.SynthesisInput(text=narration)
    voice = texttospeech.VoiceSelectionParams(
        language_code="en-US",
        name=voice_name,
    )
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
    )

    response = client.synthesize_speech(
        input=synthesis_input,
        voice=voice,
        audio_config=audio_config,
    )

    output = Path("public/narration.mp3")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(response.audio_content)
    print(f"Generated {output} using Google Cloud TTS voice {voice_name}")


if __name__ == "__main__":
    main()
