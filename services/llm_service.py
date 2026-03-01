import ollama
import datetime
import os


class LLMService:

    def __init__(self, model="mistral"):
        self.model = model

        # Ensure knowledge folder exists
        os.makedirs("knowledge", exist_ok=True)
        os.makedirs("mom", exist_ok=True)

    def generate_mom(self, transcript_text):
        print("Generating MOM using local LLM...")

        prompt = f"""
You are a professional meeting assistant.

Generate a structured Minutes of Meeting document from the transcript below.

Include:

1. Executive Summary
2. Key Discussion Points
3. Decisions Made
4. Action Items (clearly written)
5. Next Steps

Be concise but professional.

Transcript:
{transcript_text}
"""

        response = ollama.chat(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a professional meeting summarizer."},
                {"role": "user", "content": prompt}
            ]
        )

        mom_text = response["message"]["content"]

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        mom_path = f"mom/mom_{timestamp}.txt"

        with open(mom_path, "w", encoding="utf-8") as f:
            f.write(mom_text)

        print(f"MOM saved at {mom_path}")

        return mom_text, mom_path

    def store_transcript(self, transcript_text):
        """Append transcript to long-term memory."""
        with open("knowledge/meeting_memory.txt", "a", encoding="utf-8") as f:
            f.write("\n\n====================\n")
            f.write(transcript_text)

    def chat(self, user_query):
        """Chat using entire meeting memory."""
        try:
            with open("knowledge/meeting_memory.txt", "r", encoding="utf-8") as f:
                context = f.read()
        except:
            context = "No previous meeting memory."

        prompt = f"""
You are a meeting intelligence assistant.

Here is the history of previous meetings:
{context}

User question:
{user_query}

Answer clearly and concisely.
"""

        response = ollama.chat(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful meeting assistant."},
                {"role": "user", "content": prompt}
            ]
        )

        return response["message"]["content"]