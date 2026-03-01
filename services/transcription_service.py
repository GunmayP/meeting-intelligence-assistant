import whisper
import datetime
import os


class TranscriptionService:
    def __init__(self, model_size="base"):
        self.model_size = model_size
        self.model = None

    def load_model(self):
        if self.model is None:
            print("Loading Whisper model...")
            self.model = whisper.load_model(self.model_size)
            print("Model loaded.")

    def transcribe(self, audio_path):
        self.load_model()

        print("Transcribing...")

        result = self.model.transcribe(audio_path)
        full_text = result["text"]

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        transcript_path = f"transcripts/transcript_{timestamp}.txt"

        with open(transcript_path, "w", encoding="utf-8") as f:
            f.write(full_text)

        print("Transcription complete.")
        print(f"Saved to {transcript_path}")

        return full_text, transcript_path