import whisper
import os
from google.cloud import texttospeech

def create_audio_file(text, filename="output.mp3"):
    # Figure out project root (one level up from src/)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Build the output path inside data/rendered
    output_dir = os.path.join(project_root, "data", "rendered")
    os.makedirs(output_dir, exist_ok=True)  # make sure folder exists

    output_file = os.path.join(output_dir, filename)

    # Create a client
    client = texttospeech.TextToSpeechClient()

    # Set the text input
    synthesis_input = texttospeech.SynthesisInput(text=text)

    # Choose voice
    voice = texttospeech.VoiceSelectionParams(
        language_code="en-US",
        name="en-US-Standard-J"
    )

    # Select output format
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
        speaking_rate = 1.125
    )

    # Perform request
    response = client.synthesize_speech(
        input=synthesis_input,
        voice=voice,
        audio_config=audio_config,
    )

    # Save file
    with open(output_file, "wb") as out:
        out.write(response.audio_content)
        print(f"Audio content written to: {output_file}")

    return output_file


def transcribe_mp3(mp3_file, model_name="base"):

    model = whisper.load_model(model_name)

    # Ensure word-level timestamps are returned
    result = model.transcribe(mp3_file, word_timestamps=True)

    word_segments = []
    for segment in result["segments"]:
        for word_info in segment["words"]:
            start = word_info["start"]
            end = word_info["end"]
            text = word_info["word"].strip()
            word_segments.append({"start": start, "end": end, "text": text})

    print("Transcribed")
    return word_segments
