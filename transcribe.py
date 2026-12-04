"""Urdu voice note ko text mein badalna: Groq Whisper API.

Model: whisper-large-v3, language "ur".
Key .env file se aati hai (GROQ_API_KEY), code mein kabhi nahi.
Key na ho to saaf error milta hai, aur app demo/fallback mode mein
sample transcripts se chalti rehti hai.
"""

import os

from dotenv import load_dotenv

load_dotenv()

MODEL = "whisper-large-v3"


def transcribe(audio_path):
    """Ek audio file ka Urdu transcript (str) return karta hai.

    Raises:
        RuntimeError: agar GROQ_API_KEY .env mein na ho.
        ImportError: agar groq package install na ho.
    """
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise RuntimeError(
            "GROQ_API_KEY nahi mili. Project folder mein .env file banao "
            "aur us mein apni Groq key likho (dekho .env.example). "
            "Bina key ke app sample transcripts wale demo mode mein chalegi."
        )
    try:
        from groq import Groq
    except ImportError:
        raise ImportError(
            "groq package install nahi hai. Chalao: pip install -r requirements.txt"
        )

    client = Groq(api_key=key)
    with open(audio_path, "rb") as f:
        result = client.audio.transcriptions.create(
            file=(os.path.basename(audio_path), f.read()),
            model=MODEL,
            language="ur",
        )
    return result.text.strip()


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python transcribe.py <audio-file>")
    else:
        print(transcribe(sys.argv[1]))
