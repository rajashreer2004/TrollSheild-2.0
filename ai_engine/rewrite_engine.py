import torch
from transformers import AutoTokenizer, BartForConditionalGeneration

from .sentiment_detector import detect_sentiment
from .toxic_detector import detect_toxicity


MODEL_NAME = "s-nlp/bart-base-detox"
TOKENIZER_NAME = "facebook/bart-base"

print("Loading detoxification rewrite model...")

tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_NAME)

rewrite_model = BartForConditionalGeneration.from_pretrained(
    MODEL_NAME
)

rewrite_model.eval()

print("Rewrite model loaded successfully!")


def get_safe_fallback(original_text, original_analysis):
    """
    Create a context-aware safe fallback when the generated
    rewrite does not pass TrollShield's safety validation.
    """

    categories = original_analysis["categories"]
    lowered_text = original_text.lower()

    threat_score = categories.get("threat", 0)

    identity_score = max(
        categories.get("identity_hate", 0),
        categories.get("identity_attack", 0)
    )

    insult_score = categories.get("insult", 0)
    obscene_score = categories.get("obscene", 0)

    appearance_terms = [
        "ugly",
        "fat",
        "skinny",
        "hideous",
        "unattractive",
        "look bad",
        "looks bad",
        "looking bad",
        "appearance",
        "body",
        "weight"
    ]

    work_terms = [
        "work",
        "presentation",
        "content",
        "project",
        "idea",
        "report",
        "assignment",
        "performance",
        "proposal",
        "design"
    ]

    if threat_score >= 0.30:
        return (
            "I am extremely upset, so I need to step away from this "
            "conversation and seek appropriate support."
        )

    if identity_score >= 0.30:
        return (
            "I disagree with this person, but attacking someone's "
            "identity is inappropriate."
        )

    if any(term in lowered_text for term in appearance_terms):
        return (
            "I should avoid personal comments about appearance and "
            "focus on the actual issue respectfully."
        )

    if insult_score >= 0.30:
        if any(term in lowered_text for term in work_terms):
            return (
                "I disagree with this work and would like to explain "
                "which specific parts need improvement."
            )

        return (
            "I am frustrated, but I should explain my concern without "
            "personally attacking anyone."
        )

    if obscene_score >= 0.30:
        return (
            "I am frustrated with this situation, but I will express "
            "my concerns respectfully."
        )

    return (
        "I disagree with this point, but I would like to discuss the "
        "specific issue constructively."
    )


def rewrite_comment(text, risk_score=None):
    """
    Generate a safer version of a comment.

    The BART-generated output is checked using both toxicity and
    sentiment analysis. Unsafe output is rejected and replaced with
    a context-aware fallback.

    Args:
        text: Original comment.
        risk_score: Optional TrollShield risk score between 0 and 1.

    Returns:
        A dictionary containing the original comment, safer rewrite,
        toxicity scores and rewriting method.
    """

    if not isinstance(text, str):
        raise TypeError("Comment must be text.")

    text = " ".join(text.strip().split())

    if not text:
        raise ValueError("Comment cannot be empty.")

    if risk_score is not None:
        if not isinstance(risk_score, (int, float)):
            raise TypeError("Risk score must be a number.")

        if not 0 <= risk_score <= 1:
            raise ValueError("Risk score must be between 0 and 1.")

    # Analyse the original comment.
    original_analysis = detect_toxicity(text)
    original_toxicity = original_analysis["overall_score"]

    # Skip rewriting only when toxicity is low and the optional
    # combined risk score is also low.
    should_skip_rewrite = (
        original_toxicity < 0.30
        and (
            risk_score is None
            or risk_score < 0.30
        )
    )

    if should_skip_rewrite:
        return {
            "original": text,
            "rewritten": text,
            "changed": False,
            "original_toxicity": round(original_toxicity, 4),
            "rewritten_toxicity": round(original_toxicity, 4),
            "method": "No rewrite required"
        }

    encoded_input = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=128
    )

    with torch.no_grad():
        output_ids = rewrite_model.generate(
            **encoded_input,
            max_new_tokens=80,
            num_beams=5,
            early_stopping=True,
            no_repeat_ngram_size=2
        )

    generated_text = tokenizer.decode(
        output_ids[0],
        skip_special_tokens=True
    ).strip()

    # Use a fallback if the model produces an empty response.
    if not generated_text:
        generated_text = get_safe_fallback(
            text,
            original_analysis
        )

    # Analyse the generated rewrite.
    generated_analysis = detect_toxicity(generated_text)
    generated_toxicity = generated_analysis["overall_score"]

    generated_sentiment = detect_sentiment(generated_text)

    generated_word_count = len(
        generated_text.split()
    )

    # Reject short, dismissive responses such as "You are wrong."
    short_negative_response = (
        generated_sentiment["label"].lower() == "negative"
        and generated_sentiment["score"] >= 0.75
        and generated_word_count <= 4
    )

    output_unchanged = (
        generated_text.lower() == text.lower()
    )

    output_is_unsafe = (
        generated_toxicity >= 0.30
        or generated_toxicity >= original_toxicity
        or short_negative_response
        or output_unchanged
    )

    if output_is_unsafe:
        rewritten = get_safe_fallback(
            text,
            original_analysis
        )

        final_analysis = detect_toxicity(rewritten)
        rewritten_toxicity = final_analysis["overall_score"]

        method = (
            "BART rewrite rejected; "
            "context-aware safe fallback applied"
        )

    else:
        rewritten = generated_text
        rewritten_toxicity = generated_toxicity

        method = "Validated BART detoxification rewrite"

    return {
        "original": text,
        "rewritten": rewritten,
        "changed": rewritten.lower() != text.lower(),
        "original_toxicity": round(original_toxicity, 4),
        "rewritten_toxicity": round(rewritten_toxicity, 4),
        "method": method
    }


if __name__ == "__main__":
    while True:
        comment = input(
            "\nEnter a comment or type 'exit': "
        ).strip()

        if comment.lower() == "exit":
            print("Exiting rewrite engine...")
            break

        try:
            result = rewrite_comment(comment)

            print("\n========== Rewrite Result ==========")
            print(f"Original: {result['original']}")
            print(f"Safer Version: {result['rewritten']}")

            print(
                f"Original Toxicity: "
                f"{result['original_toxicity'] * 100:.2f}%"
            )

            print(
                f"Rewritten Toxicity: "
                f"{result['rewritten_toxicity'] * 100:.2f}%"
            )

            if result["changed"]:
                print("Status: Comment was rewritten.")
            else:
                print("Status: No rewrite was necessary.")

            print(f"Method: {result['method']}")
            print("====================================")

        except (ValueError, TypeError) as error:
            print(f"Input Error: {error}")

        except Exception as error:
            print(f"Unexpected Error: {error}")