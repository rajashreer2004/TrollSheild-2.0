import os
from flask import Flask, jsonify, render_template, request

from ai_engine.risk_engine import analyze_comment
from ai_engine.rewrite_engine import rewrite_comment


app = Flask(
    __name__,
    static_folder="static",
    template_folder="templates"
)

app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0


@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({
        "project": "TrollShield 2.0",
        "status": "running",
        "version": "2.0"
    })



@app.post("/analyze")
def analyze():
    try:
        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "error": "A JSON request body is required."
            }), 400

        text = data.get("text", "")

        if not isinstance(text, str):
            return jsonify({
                "error": "The text field must contain a string."
            }), 400

        text = " ".join(text.strip().split())

        if not text:
            return jsonify({
                "error": "Please enter a comment."
            }), 400

        # Run toxicity, sentiment, emotion and risk analysis.
        analysis = analyze_comment(text)

        # Use the combined risk score when deciding whether to rewrite.
        rewrite_result = rewrite_comment(
            text,
            risk_score=analysis["risk_score"]
        )

        return jsonify({
            "success": True,
            "original_text": text,

            "toxicity": {
                "score": analysis["toxicity"]["overall_score"],
                "percentage": round(
                    analysis["toxicity"]["overall_score"] * 100,
                    2
                ),
                "risk_level": analysis["toxicity"]["risk_level"],
                "categories": analysis["toxicity"]["categories"]
            },

            "sentiment": {
                "label": analysis["sentiment"]["label"],
                "confidence": analysis["sentiment"]["score"],
                "percentage": round(
                    analysis["sentiment"]["score"] * 100,
                    2
                )
            },

            "emotion": {
                "label": analysis["emotion"]["dominant_emotion"],
                "confidence": analysis["emotion"]["confidence"],
                "percentage": round(
                    analysis["emotion"]["confidence"] * 100,
                    2
                ),
                "scores": analysis["emotion"]["scores"]
            },

            "overall_risk": {
                "score": analysis["risk_score"],
                "percentage": round(
                    analysis["risk_score"] * 100,
                    2
                ),
                "level": analysis["risk_level"],
                "concerns": analysis["concerns"]
            },

            "rewrite": rewrite_result,

            "disclaimer": (
                "This is a prototype. Important moderation decisions "
                "should include human review."
            )
        }), 200

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception as error:
        print(f"Analysis error: {error}")

        return jsonify({
            "success": False,
            "error": "The comment could not be analyzed."
        }), 500

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False,
        use_reloader=False
    )