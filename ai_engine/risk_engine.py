from .toxic_detector import detect_toxicity
from .sentiment_detector import detect_sentiment
from .emotion_detector import detect_emotion


def get_risk_level(score):
    """Convert the combined score into a risk level."""

    if score >= 0.80:
        return "Critical"
    elif score >= 0.60:
        return "High"
    elif score >= 0.30:
        return "Moderate"
    else:
        return "Low"


def get_emotion_risk(emotion_result):
    """Convert the dominant emotion into a harmful-emotion score."""

    emotion = emotion_result["dominant_emotion"]
    confidence = emotion_result["confidence"]

    if emotion in ["anger", "disgust"]:
        return confidence

    if emotion == "fear":
        return confidence * 0.70

    if emotion == "sadness":
        return confidence * 0.40

    return 0


def get_concerns(toxicity, sentiment, emotion):
    """Generate understandable explanations for the result."""

    concerns = []
    categories = toxicity["categories"]

    if categories.get("threat", 0) >= 0.30:
        concerns.append("Possible threat or intimidation")

    if categories.get("insult", 0) >= 0.30:
        concerns.append("Personal attack or insulting language")

    if categories.get("obscene", 0) >= 0.30:
        concerns.append("Obscene or inappropriate wording")

    if categories.get("identity_hate", 0) >= 0.30:
        concerns.append("Possible identity-based attack")

    if (
        sentiment["label"].lower() == "negative"
        and sentiment["score"] >= 0.70
    ):
        concerns.append("Strong negative sentiment")

    if (
        emotion["dominant_emotion"] in ["anger", "disgust", "fear"]
        and emotion["confidence"] >= 0.60
    ):
        concerns.append(
            f"Strong {emotion['dominant_emotion']} signal"
        )

    if not concerns:
        concerns.append("No major harmful signal detected")

    return concerns


def analyze_comment(text):
    """Run all detectors and calculate TrollShield's overall risk."""

    toxicity = detect_toxicity(text)
    sentiment = detect_sentiment(text)
    emotion = detect_emotion(text)

    toxicity_score = toxicity["overall_score"]

    if sentiment["label"].lower() == "negative":
        negative_sentiment_score = sentiment["score"]
    else:
        negative_sentiment_score = 0

    harmful_emotion_score = get_emotion_risk(emotion)

    combined_score = (
        toxicity_score * 0.70
        + negative_sentiment_score * 0.15
        + harmful_emotion_score * 0.15
    )

    combined_score = min(combined_score, 1.0)

    return {
        "toxicity": toxicity,
        "sentiment": sentiment,
        "emotion": emotion,
        "risk_score": round(combined_score, 4),
        "risk_level": get_risk_level(combined_score),
        "concerns": get_concerns(
            toxicity,
            sentiment,
            emotion
        )
    }


if __name__ == "__main__":
    while True:
        comment = input(
            "\nEnter a comment or type 'exit': "
        ).strip()

        if comment.lower() == "exit":
            print("Exiting TrollShield risk engine...")
            break

        try:
            result = analyze_comment(comment)

            print("\n========== TrollShield Analysis ==========")

            print(
                f"Toxicity: "
                f"{result['toxicity']['overall_score'] * 100:.2f}%"
            )

            print(
                f"Sentiment: "
                f"{result['sentiment']['label'].title()} "
                f"({result['sentiment']['score'] * 100:.2f}%)"
            )

            print(
                f"Emotion: "
                f"{result['emotion']['dominant_emotion'].title()} "
                f"({result['emotion']['confidence'] * 100:.2f}%)"
            )

            print(
                f"Overall Risk: "
                f"{result['risk_score'] * 100:.2f}%"
            )

            print(
                f"Risk Level: "
                f"{result['risk_level']}"
            )

            print("\nDetected Concerns:")

            for concern in result["concerns"]:
                print(f"- {concern}")

            print("==========================================")

        except ValueError as error:
            print(f"Error: {error}")