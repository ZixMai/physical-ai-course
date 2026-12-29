"""Small offline example. The example feed never contacts a weather service."""
from collections import Counter


def weather_summary(payload):
    name = payload.get("city")
    temperature = payload.get("current", {}).get("temperature")
    if not name or temperature is None:
        raise ValueError("Нужны город и температура")
    return f"{name} · {temperature:g} °C"


def frequent_words(text):
    """Split by whitespace, ignore case and punctuation at the edges."""
    return Counter(item for word in text.casefold().split()
                   if (item := word.strip(".,!?…:;—«»()")))


def keyword_report(text, limit=3):
    return "\n".join(f"{word} — {n}" for word, n in frequent_words(text).most_common(limit))


if __name__ == "__main__":
    print(weather_summary({"city": "N", "current": {"temperature": 0}}))
    print(keyword_report("Дождь, снег. Дождь!"))
