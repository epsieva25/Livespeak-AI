import pyaudio
import queue
import threading
import numpy as np
import time

class AudioCapture:
    def __init__(self, rate=16000, chunk_duration_ms=30):
        self.rate = rate
        self.chunk_duration_ms = chunk_duration_ms
        self.chunk_size = int(rate * chunk_duration_ms / 1000)
        self.format = pyaudio.paInt16
        self.channels = 1
        
        self.audio_interface = pyaudio.PyAudio()
        self.audio_queue = queue.Queue()
        self.running = False
        self.stream = None
        # VAD Parameters
        self.energy_threshold = 50  # Lowered threshold to prevent cutting soft speech
        
        self.device_index = None
        self._find_input_device()

    def _find_input_device(self):
        print("Scaning for audio input devices...")
        info = self.audio_interface.get_host_api_info_by_index(0)
        numdevices = info.get('deviceCount')
        found = False
        for i in range(0, numdevices):
            if (self.audio_interface.get_device_info_by_host_api_device_index(0, i).get('maxInputChannels')) > 0:
                name = self.audio_interface.get_device_info_by_host_api_device_index(0, i).get('name')
                print(f"Device {i}: {name}")
                found = True
                # Optional: Logic to prefer 'Microphone'
                # if "Microphone" in name: self.device_index = i
        
        if not found:
            print("No input devices found.")

    def start(self):
        try:
            self.running = True
            self.stream = self.audio_interface.open(
                format=self.format,
                channels=self.channels,
                rate=self.rate,
                input=True,
                input_device_index=self.device_index, # None uses default
                frames_per_buffer=self.chunk_size,
                stream_callback=self._callback
            )
            self.stream.start_stream()
            print("Audio Capture Started")
        except OSError as e:
            print(f"Error starting audio stream: {e}")
            print("Is a microphone connected? Check your system settings.")
            self.running = False

    def _callback(self, in_data, frame_count, time_info, status):
        # Debug: Append to global debug file
        with open("debug_raw.pcm", "ab") as f:
            f.write(in_data)

        if self.running:
            # Simple Energy-based VAD
            try:
                # Convert to numpy array to calculate energy
                audio_data = np.frombuffer(in_data, dtype=np.int16)
                # Calculate Mean Absolute Amplitude
                energy = np.mean(np.abs(audio_data))
                
                # Debug logging
                # print(f"Energy: {energy}")

                if energy > self.energy_threshold:
                    self.audio_queue.put(in_data)
            except Exception:
                pass
            
        return (in_data, pyaudio.paContinue)

    def stop(self):
        self.running = False
        if self.stream:
            if self.stream.is_active():
                self.stream.stop_stream()
            self.stream.close()
        self.audio_interface.terminate()
        print("Audio Capture Stopped")

    def get_audio_chunk(self):
        try:
            return self.audio_queue.get(timeout=1)
        except queue.Empty:
            return None
