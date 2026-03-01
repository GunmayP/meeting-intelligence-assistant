import datetime
import re
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from collections import Counter


class MOMService:

    def __init__(self):
        pass

    def clean_sentences(self, sentences):
        cleaned = []
        for s in sentences:
            s = s.strip()
            if len(s) > 20 and not s.lower().startswith(("um", "uh", "you know")):
                cleaned.append(s)
        return cleaned

    def score_sentences(self, sentences):
        words = []
        for s in sentences:
            words.extend(word_tokenize(s.lower()))

        word_freq = Counter(words)

        sentence_scores = {}
        for sentence in sentences:
            score = 0
            for word in word_tokenize(sentence.lower()):
                score += word_freq[word]
            sentence_scores[sentence] = score

        return sorted(sentence_scores, key=sentence_scores.get, reverse=True)

    def extract_actions(self, sentences):
        action_patterns = [
            r"\bwill\b",
            r"\bneed to\b",
            r"\bshould\b",
            r"\bmust\b",
            r"\bassign\b",
            r"\bfollow up\b"
        ]

        actions = []
        for s in sentences:
            for pattern in action_patterns:
                if re.search(pattern, s.lower()):
                    actions.append(s)
                    break
        return actions

    def extract_decisions(self, sentences):
        decision_patterns = [
            r"\bagreed\b",
            r"\bdecided\b",
            r"\bconfirmed\b",
            r"\bfinalized\b"
        ]

        decisions = []
        for s in sentences:
            for pattern in decision_patterns:
                if re.search(pattern, s.lower()):
                    decisions.append(s)
                    break
        return decisions

    def generate_mom(self, transcript_text):
        print("Generating improved offline MOM...")

        sentences = sent_tokenize(transcript_text)
        sentences = self.clean_sentences(sentences)

        if not sentences:
            return "No meaningful content detected.", None

        ranked = self.score_sentences(sentences)

        summary_sentences = ranked[:5]
        discussion_points = ranked[:8]

        actions = self.extract_actions(sentences)
        decisions = self.extract_decisions(sentences)

        mom_text = f"""
==============================
        MINUTES OF MEETING
==============================

1. Meeting Summary:
"""

        for s in summary_sentences:
            mom_text += f"- {s}\n"

        mom_text += "\n------------------------------\n"
        mom_text += "2. Key Discussion Points:\n"

        for s in discussion_points:
            mom_text += f"- {s}\n"

        mom_text += "\n------------------------------\n"
        mom_text += "3. Decisions Made:\n"

        if decisions:
            for d in decisions:
                mom_text += f"- {d}\n"
        else:
            mom_text += "- No explicit decisions detected.\n"

        mom_text += "\n------------------------------\n"
        mom_text += "4. Action Items:\n"

        if actions:
            for a in actions:
                mom_text += f"- {a}\n"
        else:
            mom_text += "- No specific action items detected.\n"

        mom_text += "\n------------------------------\n"
        mom_text += "5. Closing Notes:\n"
        mom_text += "Meeting concluded as per discussion.\n"

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        mom_path = f"mom/mom_{timestamp}.txt"

        with open(mom_path, "w", encoding="utf-8") as f:
            f.write(mom_text)

        print(f"MOM saved at {mom_path}")

        return mom_text, mom_path