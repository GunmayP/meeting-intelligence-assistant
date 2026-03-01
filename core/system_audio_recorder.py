import sounddevice as sd
import numpy as np
import soundfile as sf
import threading
import datetime

class SystemAudioRecorder:
    def __init__(self, samplerate=44100, channels=2):
        self.samplerate = samplerate
        self.channels = channels
        self.recording = []
        self.is_recording = False
        self.stream = None
        self.device_id = self._find_cable_device()

    def _find_cable_device(self):
        devices = sd.query_devices()
        for i, device in enumerate(devices):
            if "CABLE Output" in device["name"] and device["max_input_channels"] > 0:
                return i
        raise Exception("CABLE Output device not found")

    def _callback(self, indata, frames, time, status):
        if self.is_recording:
            self.recording.append(indata.copy())

    def start(self):
        print("Starting recording...")
        self.recording = []
        self.is_recording = True

        self.stream = sd.InputStream(
            samplerate=self.samplerate,
            device=self.device_id,
            channels=self.channels,
            callback=self._callback
        )
        self.stream.start()

    def stop(self):
        print("Stopping recording...")
        self.is_recording = False
        self.stream.stop()
        self.stream.close()

        audio_data = np.concatenate(self.recording)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"recordings/meeting_{timestamp}.wav"

        sf.write(filename, audio_data, self.samplerate)

        print(f"Saved to {filename}")
        return filename