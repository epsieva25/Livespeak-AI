import threading
import time
import numpy as np
from .audio_capture import AudioCapture
from .edge_asr import EdgeASR
from .cloud_asr import CloudASR

class Orchestrator:
    def __init__(self, callback):
        self.callback = callback # Function to call with results
        self.audio_capture = AudioCapture()
        self.edge_asr = EdgeASR()
        self.cloud_asr = CloudASR()
        
        self.running = False
        self.audio_buffer = bytearray()
        self.last_transcribe_time = 0
        self.transcribe_interval = 0.5 # Transcribe every 500ms
        self.silence_threshold_ms = 1000 # Finalize if 1s of silence (approx)
        self.silence_counter = 0
        
        # Routing Logic
        self.confidence_threshold = 0.6

    def start(self):
        self.running = True
        self.audio_capture.start()
        self.thread = threading.Thread(target=self._pcess_loop)
        self.thread.start()

    def stop(self):
        self.running = False
        self.audio_capture.stop()
        if self.thread and self.thread.is_alive():
            self.thread.join()

    def _pcess_loop(self):
        last_speech_time = time.time()
        
        while self.running:
            # Try to get data with a small timeout to allow checking loop condition
            chunk = self.audio_capture.get_audio_chunk()
            
            if chunk:
                self.audio_buffer.extend(chunk)
                last_speech_time = time.time()
            
            current_time = time.time()
            time_since_speech = current_time - last_speech_time
            
            # 1. Interim Transcription: Every `transcribe_interval` if we have data
            if len(self.audio_buffer) > 0 and (current_time - self.last_transcribe_time > self.transcribe_interval):
                self._process_buffer(is_final=False)
                self.last_transcribe_time = current_time
            
            # 2. Finalize: If silence > threshold and we have data
            if len(self.audio_buffer) > 0 and time_since_speech > (self.silence_threshold_ms / 1000.0):
                self._process_buffer(is_final=True)
                # Ensure we don't spam final empty buffers
                last_speech_time = current_time 
            
            # Small sleep to prevent tight loop if queue is empty
            if not chunk:
                time.sleep(0.01)

    def _process_buffer(self, is_final=False):
        # Transcribe with Edge
        results = self.edge_asr.transcribe(self.audio_buffer)
        
        text = " ".join([r['text'] for r in results]).strip()
        avg_conf = np.mean([r['confidence'] for r in results]) if results else 0
        
        source = "edge"
        
        # Decision Logic: If Finalizing and confidence is low -> Cloud
        if is_final and text and avg_conf < self.confidence_threshold:
            print(f"Low confidence ({avg_conf:.2f}), routing to Cloud...")
            cloud_res = self.cloud_asr.transcribe(self.audio_buffer)
            if cloud_res['text']:
                text = cloud_res['text']
                source = "cloud"
        
        # Hallucination Filter
        HALLUCINATIONS = ["you", "thank you", "thanks", "bye", ".", "?", "you."]
        if text.lower().strip() in HALLUCINATIONS and avg_conf < 0.8:
            text = ""

        # Send to UI
        if text:
            self.callback({
                "text": text,
                "is_final": is_final,
                "source": source,
                "confidence": float(avg_conf)
            })

        if is_final:
            self.audio_buffer = bytearray()
