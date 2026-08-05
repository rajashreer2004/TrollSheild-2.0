from transformers import pipeline

print("Loading emotion detection model...")

emotion_classifier = pipeline(
    task="text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    top_k=None
)

print("Emotion model loaded successfully!")


def detect_emotion(text):
    """Detect the dominant emotion and return all emotion scores."""

    text = text.strip()

    if not text:
        raise ValueError("Comment cannot be empty.")

    results = emotion_classifier(
        text,
        truncation=True
    )

    # Handle different Transformers output formats
    if results and isinstance(results[0], list):
        results = results[0]

    scores = {}

    for result in results:
        label = result["label"].lower()
        score = float(result["score"])
        scores[label] = round(score, 4)

    dominant_emotion = max(
        scores,
        key=scores.get,
        default="unknown"
    )

    dominant_score = scores.get(
        dominant_emotion,
        0
    )

    return {
        "dominant_emotion": dominant_emotion,
        "confidence": dominant_score,
        "scores": scores
    }


if __name__ == "__main__":
    while True:
        comment = input(
            "\nEnter a comment or type 'exit': "
        ).strip()

        if comment.lower() == "exit":
            print("Exiting emotion detector...")
            break

        try:
            result = detect_emotion(comment)

            print("\nEmotion Analysis:")
            print(
                f"Dominant Emotion: "
                f"{result['dominant_emotion'].title()}"
            )
            print(
                f"Confidence: "
                f"{result['confidence'] * 100:.2f}%"
            )

            print("\nEmotion Scores:")

            sorted_emotions = sorted(
                result["scores"].items(),
                key=lambda item: item[1],
                reverse=True
            )

            for emotion, score in sorted_emotions:
                print(
                    f"{emotion.title()}: "
                    f"{score * 100:.2f}%"
                )

        except ValueError as error:
            print(f"Error: {error}")