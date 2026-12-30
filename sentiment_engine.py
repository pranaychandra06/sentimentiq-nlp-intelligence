
from textblob import TextBlob


def analyze_sentiment(text):

    text = text.strip()

    if not text:
        raise ValueError("Text cannot be empty.")

    blob = TextBlob(text)

    polarity = float(blob.sentiment.polarity)
    subjectivity = float(blob.sentiment.subjectivity)

    if polarity > 0:
        sentiment = "Positive"

    elif polarity < 0:
        sentiment = "Negative"

    else:
        sentiment = "Neutral"

    if abs(polarity) >= 0.6:
        intensity = "Strong"

    elif abs(polarity) >= 0.3:
        intensity = "Moderate"

    elif polarity != 0:
        intensity = "Mild"

    else:
        intensity = "Neutral"

    return {
        "text": text,
        "sentiment": sentiment,
        "polarity": round(polarity, 4),
        "subjectivity": round(subjectivity, 4),
        "intensity": intensity,
        "word_count": len(text.split()),
        "character_count": len(text)
    }
