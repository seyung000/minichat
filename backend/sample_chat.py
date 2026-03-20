import os
import requests
from dotenv import load_dotenv
from lingua import LanguageDetectorBuilder
from backend.memory import save, search

load_dotenv(override=True)

SIMSIMI_URL = "https://wsapi.simsimi.com/190410/talk"
MAX_UTEXT = 256

_detector = None


def _get_detector():
    global _detector
    if _detector is None:
        _detector = LanguageDetectorBuilder.from_all_languages().build()
    return _detector


def _detect_language(text: str) -> str:
    detector = _get_detector()
    language = detector.detect_language_of(text)
    if language is None:
        return "ko"
    return language.iso_code_639_1.name.lower()


def _build_utext(user_input: str, past_exchanges: list[dict]) -> str:
    if not past_exchanges:
        return user_input[:MAX_UTEXT]

    context_parts = []
    for ex in past_exchanges:
        context_parts.append(f"나:{ex['user_text']} 심:{ex['simsimi_text']}")

    context = " ".join(context_parts)
    separator = " "
    full = context + separator + user_input

    if len(full) <= MAX_UTEXT:
        return full

    available = MAX_UTEXT - len(separator) - len(user_input)
    if available <= 0:
        return user_input[:MAX_UTEXT]

    return context[:available] + separator + user_input


def chat(user_input: str) -> str:
    api_key = os.getenv("X_API_KEY")
    if not api_key:
        raise ValueError("X_API_KEY environment variable is not set.")

    language = _detect_language(user_input)
    past = search(user_input, k=5)
    utext = _build_utext(user_input, past)

    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
    }
    payload = {
        "utext": utext,
        "lang": language,
    }

    r = requests.post(SIMSIMI_URL, headers=headers, json=payload)
    r.raise_for_status()
    data = r.json()
    simsimi_reply = data.get("atext", "")

    save(user_input, simsimi_reply, language)

    return simsimi_reply


def main():
    print("SimsimiChat CLI (Ctrl+C to exit)")
    while True:
        try:
            print("You: ", end="")
            user_input = input()
            if not user_input.strip():
                continue
            reply = chat(user_input)
            print(f"SimSimi: {reply}")
        except KeyboardInterrupt:
            print("\nBye!")
            break


if __name__ == "__main__":
    main()
