from transformers import pipeline

print("Loading toxicity detection model...")

toxicity_classifier = pipeline(
    task="text-classification",
    model="unitary/toxic-bert",
    top_k=None
)

print("Toxicity model loaded successfully!")


def detect_toxicity(text):
    """Analyze toxicity and return all harmful-language scores."""

    text = text.strip()

    if not text:
        raise ValueError("Comment cannot be empty.")

    results = toxicity_classifier(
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

    overall_score = max(scores.values(), default=0)

    if overall_score >= 0.80:
        risk_level = "Critical"
    elif overall_score >= 0.60:
        risk_level = "High"
    elif overall_score >= 0.30:
        risk_level = "Moderate"
    else:
        risk_level = "Low"

    return {
        "overall_score": round(overall_score, 4),
        "risk_level": risk_level,
        "categories": scores
    }


if __name__ == "__main__":
    while True:
        comment = input(
            "\nEnter a comment or type 'exit': "
        ).strip()

        if comment.lower() == "exit":
            print("Exiting toxicity detector...")
            break

        try:
            result = detect_toxicity(comment)

            print("\nToxicity Analysis:")
            print(
                f"Overall Toxicity: "
                f"{result['overall_score'] * 100:.2f}%"
            )
            print(f"Risk Level: {result['risk_level']}")

            print("\nCategory Scores:")

            sorted_categories = sorted(
                result["categories"].items(),
                key=lambda item: item[1],
                reverse=True
            )

            for label, score in sorted_categories:
                print(
                    f"{label.replace('_', ' ').title()}: "
                    f"{score * 100:.2f}%"
                )

        except ValueError as error:
            print(f"Error: {error}")