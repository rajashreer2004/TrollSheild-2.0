# 🛡️ TrollShield 2.0

### AI-Powered Comment Diagnostics & Moderation Support System

TrollShield 2.0 is an AI-assisted content moderation application designed to analyze user-generated comments, identify potentially harmful language, estimate moderation risk, and generate safer alternatives.

Instead of depending on a single toxicity score, TrollShield combines multiple NLP signals including **toxicity, sentiment, emotion, and contextual risk** to provide moderators with a more comprehensive view of a comment.

> **TrollShield supports human moderation decisions — it does not replace human judgment.**

---

## 🚀 Key Features

- 🧪 **Toxicity Detection**
- 😊 **Sentiment Analysis**
- 😡 **Emotion Recognition**
- ⚠️ **Overall Risk Classification**
- 📊 **Category-Level Toxicity Breakdown**
- ✨ **AI-Generated Safer Rewriting**
- ✅ **Rewrite Safety Validation**
- 📝 **Session-Based Moderation Scan History**
- 📱 **Responsive Moderation Dashboard**
- 🔌 **REST API Integration**

---

## 🧠 How TrollShield Works

```text
User enters a comment
        ↓
JavaScript Frontend
        ↓
POST /analyze
        ↓
Flask Backend
        ↓
┌───────────────────────────────┐
│       NLP Analysis Layer      │
│                               │
│  Toxicity Detection           │
│  Sentiment Analysis           │
│  Emotion Recognition          │
└───────────────────────────────┘
        ↓
Custom Risk Engine
        ↓
Overall Risk Classification
        ↓
AI Detoxification / Rewrite
        ↓
Rewrite Validation
        ↓
JSON Response
        ↓
Interactive TrollShield Dashboard
```

---

## 🤖 AI Models

TrollShield integrates pretrained transformer models through the Hugging Face Transformers ecosystem.

### Toxicity Detection

**Model:** `unitary/toxic-bert`

Used to identify harmful content across categories such as:

- Toxic
- Severe Toxic
- Insult
- Threat
- Obscene
- Identity Hate

### Sentiment Analysis

**Model:** `cardiffnlp/twitter-roberta-base-sentiment-latest`

Classifies comments as:

- Positive
- Neutral
- Negative

### Emotion Recognition

**Model:** `j-hartmann/emotion-english-distilroberta-base`

Identifies the dominant emotional signal within a comment.

### Safer Text Rewriting

**Model:** `s-nlp/bart-base-detox`

**Tokenizer:** `facebook/bart-base`

Used to generate a less hostile alternative while attempting to preserve the original meaning.

Generated text is validated before being presented to the user.

---

## ⚠️ Risk Scoring

TrollShield combines multiple AI signals instead of using toxicity alone.

The current MVP uses:

```text
Overall Risk =
70% Toxicity
+ 15% Negative Sentiment
+ 15% Harmful Emotion
```

The resulting score is converted into an understandable moderation level:

```text
LOW
MODERATE
HIGH
CRITICAL
```

This weighting system is intentionally transparent and can be adjusted or replaced by a learned risk model in future versions.

---

## 🛠️ Technology Stack

### Backend

```text
Python
Flask
PyTorch
Hugging Face Transformers
```

### Frontend

```text
HTML5
CSS3
JavaScript
Fetch API
SVG
```

### AI / NLP

```text
BERT
RoBERTa
DistilRoBERTa
BART
Transformer Pipelines
```

### Development & Deployment

```text
Git
GitHub
Gunicorn
Python Virtual Environment
```

---

## 📁 Project Structure

```text
TrollShield-2.0/
│
├── ai_engine/
│   ├── __init__.py
│   ├── toxic_detector.py
│   ├── sentiment_detector.py
│   ├── emotion_detector.py
│   ├── risk_engine.py
│   └── rewrite_engine.py
│
├── static/
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── script.js
│
├── templates/
│   └── index.html
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/rajashreer2004/TrollShield-2.0.git
```

Move into the project:

```bash
cd TrollShield-2.0
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Running the Application

Run:

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

The first startup may take longer because the transformer models need to be downloaded and loaded.

---

## 🔌 API

### Health Check

```http
GET /health
```

Example response:

```json
{
  "project": "TrollShield 2.0",
  "status": "running",
  "version": "Interview MVP"
}
```

### Analyze Comment

```http
POST /analyze
```

Request:

```json
{
  "text": "You are an idiot."
}
```

The API returns structured information about:

```text
Toxicity
Sentiment
Emotion
Overall Risk
Toxicity Categories
Moderation Concerns
Suggested Rewrite
```

---

## 💡 Example

### Input

```text
You are an idiot and you have no idea what you're talking about.
```

### TrollShield Analysis

```text
Toxicity: High
Sentiment: Negative
Overall Risk: High
Primary Concern: Insult
```

### Suggested Rewrite

```text
I strongly disagree with your point and think some parts may be incorrect.
```

The exact result may vary because predictions are generated by machine-learning models.

---

## 🧩 System Design

TrollShield follows a modular architecture.

```text
Frontend
    ↓
Flask REST API
    ↓
Risk Engine
    ↓
Individual NLP Detectors
    ↓
Rewrite Engine
    ↓
Validation
    ↓
JSON Response
```

Each AI component is separated into its own Python module, making the application easier to maintain, test, replace, and extend.

---

## 🎯 Project Goals

TrollShield was developed to explore how multiple NLP models can work together to support safer online conversations.

The project focuses on:

```text
Multi-model NLP integration
Responsible AI
Human-in-the-loop moderation
AI-assisted text rewriting
REST API development
Frontend/backend integration
Explainable moderation signals
```

---

## ⚠️ Limitations

TrollShield 2.0 is currently a **Minimum Viable Product (MVP)**.

AI moderation systems can produce false positives and false negatives. Sarcasm, cultural context, dialects, conversation history, and ambiguous language may affect predictions.

The current version is primarily focused on English-language comments.

Important moderation decisions should therefore include **human review**.

---

## 🔮 Future Improvements

Planned improvements include:

```text
🌍 Multilingual toxicity detection
🇧🇩 Bangla-language moderation
💡 Explainable AI
🗄️ Persistent moderation database
👤 Moderator authentication
📊 Moderation analytics dashboard
🔄 Human feedback loop
📈 Model monitoring
⚡ Faster model inference
🎯 Improved risk calibration
🔴 Real-time comment moderation
☁️ Scalable cloud deployment
```

---

## 🔐 Responsible AI

TrollShield is designed as a **decision-support system**, not an autonomous moderation authority.

The project follows a human-in-the-loop approach where AI provides signals and recommendations while the final decision remains with a human moderator.

---

## 👩‍💻 Author

**Rajashree**

GitHub: [@rajashreer2004](https://github.com/rajashreer2004)

---

## ⭐ Support

If you find TrollShield interesting, consider giving the repository a ⭐.

Contributions, feedback and suggestions for improving the system are welcome.

---

### 🛡️ TrollShield 2.0

**Turning harmful language into actionable insight — one comment at a time.**## 🎥 Project Demo

Watch TrollShield 2.0 in action:

https://github.com/user-attachments/assets/1c5968ef-3257-4c98-9f58-dc150941126c

### Demo Preview
<img width="1920" height="1080" alt="demo" src="https://github.com/user-attachments/assets/14984bc1-5a16-4101-bbd9-97df84e6af65" />
<img width="1919" height="1027" alt="Screenshot 2026-08-06 045608" src="https://github.com/user-attachments/assets/19d8b14a-4373-42f9-8230-64824ec9fd3b" />


The demo shows:

- Entering and analyzing a comment
- Toxicity detection
- Sentiment and emotion analysis
- Overall risk classification
- Toxicity category breakdown
- AI-generated safer rewriting
- Moderation scan history
