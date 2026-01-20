from openai import OpenAI
import os
import io
import wave

class CloudASR:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.client = None
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            print("Warning: No OpenAI API Key provided. Cloud ASR will be disabled/mocked.")

    def transcribe(self, audio_data, sample_rate=16000):
        if not self.client:
            return {"text": "[Cloud ASR Unavailable]", "confidence": 0.0}

        # OpenAI Whisper API expects a file-like object
        # We need to wrap the raw PCM data into a WAV in memory
        byte_io = io.BytesIO()
        with wave.open(byte_io, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2) # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_data)
        byte_io.seek(0)
        byte_io.name = "audio.wav" # OpenAI API needs a filename

        try:
            transcript = self.client.audio.transcriptions.create(
                model="whisper-1", 
                file=byte_io
            )
            return {"text": transcript.text, "confidence": 0.99} # API doesn't return confidence usually, assuming high
        except Exception as e:
            print(f"Cloud ASR Error: {e}")
            return {"text": "", "confidence": 0.0}
