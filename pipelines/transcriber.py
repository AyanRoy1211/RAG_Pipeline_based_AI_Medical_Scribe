from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcribe audio using Groq Whisper v3 Turbo.

    Returns the full transcript as a plain string.
    NOT a generator — transcription must complete before SOAP generation begins.

    Supported formats: mp3, wav, m4a, flac, ogg, webm
    Max file size: 25MB (Groq limit)
    """
    with open(audio_file_path, "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model="whisper-large-v3-turbo",
            file=audio_file,
            response_format="text",
            language="en"           # Change to "hi" for Hindi etc.
        )

    return str(transcription)