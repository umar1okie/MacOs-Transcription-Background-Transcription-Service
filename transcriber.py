#D:\echomind\echomind\echomind_app\transcriber.py
import os
import io
from openai import OpenAI


class Transcriber:
    def __init__(self, api_key=None, model="gpt-4o-mini-transcribe"):
        """
        Simple wrapper around OpenAI's transcription API.
        """
        if api_key is None:
            api_key = os.environ.get("OPENAI_API_KEY")

        if not api_key:
            raise ValueError(
                "No OpenAI API key provided. "
                "Set OPENAI_API_KEY env var or add 'openai_api_key' in config.json."
            )

        self.client = OpenAI(api_key=api_key)
        self.model = model

    def transcribe_bytes(self, wav_bytes: bytes) -> str:
        """
        Takes raw WAV bytes and returns transcription text.
        """
        try:
            audio_file = io.BytesIO(wav_bytes)
            audio_file.name = "audio.wav"  # required by API

            response = self.client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                language="en",
                temperature=0.0,
            )

            return (response.text or "").strip()
        except Exception as e:
            print("Transcription error:", e)
            return ""








# import os
# import io
# from openai import OpenAI


# class Transcriber:
#     def __init__(self, api_key=None, model="gpt-4o-mini-transcribe"):
#         """
#         Simple wrapper around OpenAI's transcription API.
#         """
#         if api_key is None:
#             api_key = os.environ.get("OPENAI_API_KEY")

#         if not api_key:
#             raise ValueError(
#                 "No OpenAI API key provided. "
#                 "Set OPENAI_API_KEY env var or add 'openai_api_key' in ~/.echomind/config.json."
#             )

#         self.client = OpenAI(api_key=api_key)
#         self.model = model

#     def transcribe_bytes(self, wav_bytes: bytes) -> str:
#         """
#         Takes raw WAV bytes and returns transcription text.
#         """
#         try:
#             audio_file = io.BytesIO(wav_bytes)
#             audio_file.name = "audio.wav"  # required by API

#             response = self.client.audio.transcriptions.create(
#                 model=self.model,
#                 file=audio_file,
#                 language="en",
#                 temperature=0.0,
#             )

#             return (response.text or "").strip()
#         except Exception as e:
#             print("Transcription error:", e)
#             return ""