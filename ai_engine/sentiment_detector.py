from transformers import pipeline

print("Loading sentiment detection model...")

sentiment_classifier = pipeline(
    task="text-classification",
    model="cardiffnlp/twitter-roberta-base-sentiment-latest"
)

print("Sentiment model loaded successfully!")


def detect_sentiment(text):
    """Analyze the sentiment of a comment."""

    text = text.strip()

    if not text:
        raise ValueError("Comment cannot be empty.")

    result = sentiment_classifier(
        text,
        truncation=True
    )[0]

    return {
        "label": result["label"],
        "score": round(result["score"], 4)
    }


if __name__ == "__main__":
    while True:
        comment = input(
            "\nEnter a comment or type 'exit': "
        ).strip()

        if comment.lower() == "exit":
            print("Exiting sentiment detector...")
            break

        try:
            result = detect_sentiment(comment)

            print("\nSentiment Analysis:")
            print(f"Label: {result['label']}")
            print(f"Confidence: {result['score'] * 100:.2f}%")

        except ValueError as error:
            print(f"Error: {error}")