"""Catch speech-to-text that stopped early without saying so."""

ENDINGS = (".", "?", "!", "।", "…", '"', "”")


def warnings(text, speech_seconds=None, min_chars_per_second=None):
    """Reasons to read the transcript back before acting on it. An empty list is not proof."""
    text = text.strip()
    out = []
    if not text:
        return ["the transcript is empty"]
    if not text.endswith(ENDINGS):
        out.append("the transcript stops without finishing a sentence")
    if speech_seconds and min_chars_per_second and len(text) / speech_seconds < min_chars_per_second:
        out.append("the transcript is short for the length of the speech")
    return out
