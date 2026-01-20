from faster_whisper import WhisperModel
import numpy as np
import time

class EdgeASR:
    def __init__(self, model_size="base.en", device="cpu", compute_type="int8"):
        print(f"Loading Edge ASR Model: {model_size}...")
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        print("Edge ASR Model Loaded.")

    def transcribe(self, audio_data):
        """
        Transcribes raw audio bytes.
        Expects 16kHz mono 16-bit PCM audio.
        """
        # Convert raw bytes to float32 numpy array
        audio_np = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0

        segments, info = self.model.transcribe(
            audio_np, 
            beam_size=5, 
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=500),
            condition_on_previous_text=False
        )
        
        results = []
        for segment in segments:
            # info.language_probability could be useful too
            confidence = np.exp(segment.avg_logprob)
            results.append({
                "text": segment.text,
                "start": segment.start,
                "end": segment.end,
                "confidence": confidence
            })
            
        return results
