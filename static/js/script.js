const API_URL = "/analyze";

// ---------- DOM refs ----------
const commentInput = document.getElementById("commentInput");
const charCount = document.getElementById("charCount");
const clearBtn = document.getElementById("clearBtn");
const analyzeBtn = document.getElementById("analyzeBtn");
const sampleChipsWrap = document.getElementById("sampleChips");

const statusDot = document.getElementById("statusDot");
const statusLabel = document.getElementById("statusLabel");

const resultEmpty = document.getElementById("resultEmpty");
const resultBody = document.getElementById("resultBody");

const gaugeFill = document.getElementById("gaugeFill");
const gaugeNeedle = document.getElementById("gaugeNeedle");
const toxScoreValue = document.getElementById("toxScoreValue");

const riskValue = document.getElementById("riskValue");
const sentimentValue = document.getElementById("sentimentValue");

const tracePolyline = document.getElementById("tracePolyline");
const categoryList = document.getElementById("categoryList");

const rewriteText = document.getElementById("rewriteText");
const copyRewriteBtn = document.getElementById("copyRewriteBtn");

const logTable = document.getElementById("logTable");
const logEmpty = document.getElementById("logEmpty");
const logCount = document.getElementById("logCount");

const GAUGE_CIRCUMFERENCE = 251.2;

const SAMPLES = [
  "You clearly have no idea what you're talking about, just stop posting.",
  "Great write-up, thanks for taking the time to explain this clearly!",
  "Nobody asked for your opinion, go back to whatever hole you crawled out of.",
  "I disagree with your point, but here's why I see it differently."
];

let scanCounter = 0;

function init() {
  SAMPLES.forEach((sample) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "chip";
    chip.textContent =
      sample.length > 40
        ? `${sample.slice(0, 40)}…`
        : sample;

    chip.addEventListener("click", () => {
      commentInput.value = sample;
      updateCharCount();
      commentInput.focus();
    });

    sampleChipsWrap.appendChild(chip);
  });

  commentInput.addEventListener("input", updateCharCount);

  clearBtn.addEventListener("click", () => {
    commentInput.value = "";
    updateCharCount();
    commentInput.focus();
  });

  analyzeBtn.addEventListener("click", runAnalysis);

  commentInput.addEventListener("keydown", (event) => {
    if (
      (event.metaKey || event.ctrlKey) &&
      event.key === "Enter"
    ) {
      runAnalysis();
    }
  });

  copyRewriteBtn.addEventListener("click", copyRewrite);
}

function updateCharCount() {
  charCount.textContent =
    `${commentInput.value.length} / 2000`;
}

function setStatus(state, label) {
  statusDot.className =
    "status-dot" + (state ? ` ${state}` : "");

  statusLabel.textContent = label;
}

async function runAnalysis() {
  const text = commentInput.value.trim();

  if (!text) {
    commentInput.focus();
    setStatus("err", "enter a comment");
    return;
  }

  analyzeBtn.disabled = true;
  setStatus("busy", "scanning…");

  try {
    const result = await callBackend(text);

    renderResult(text, result);
    addLogEntry(text, result);
    setStatus("done", "scan complete");
  } catch (error) {
    console.error("TrollShield analysis failed:", error);
    setStatus("err", "scan failed");

    alert(
      error.message ||
      "The analysis failed. Check whether Flask is running."
    );
  } finally {
    analyzeBtn.disabled = false;
  }
}

async function callBackend(text) {
  const response = await fetch(API_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ text })
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.error ||
      `Backend responded with ${response.status}`
    );
  }

  const categories = {};

  Object.entries(
    data.toxicity?.categories || {}
  ).forEach(([label, score]) => {
    let normalizedLabel = label;

    if (label === "identity_hate") {
      normalizedLabel = "identity_attack";
    }

    if (label === "severe_toxic") {
      normalizedLabel = "severe_toxicity";
    }

    categories[normalizedLabel] =
      Number(score) * 100;
  });

  return {
    toxicity_score: Number(
      data.toxicity?.percentage || 0
    ),

    sentiment:
      data.sentiment?.label || "unknown",

    emotion:
      data.emotion?.label || "unknown",

    risk_level:
      data.overall_risk?.level || "low",

    categories,

    concerns:
      data.overall_risk?.concerns || [],

    rewrite:
      data.rewrite?.rewritten || text,

    rewrite_method:
      data.rewrite?.method || "",

    original_toxicity:
      Number(
        data.rewrite?.original_toxicity || 0
      ) * 100,

    rewritten_toxicity:
      Number(
        data.rewrite?.rewritten_toxicity || 0
      ) * 100
  };
}

function renderResult(text, result) {
  resultEmpty.hidden = true;
  resultBody.hidden = false;

  const score = clamp(
    Math.round(result.toxicity_score ?? 0),
    0,
    100
  );

  const risk = String(
    result.risk_level || scoreToRisk(score)
  ).toLowerCase();

  const sentiment = String(
    result.sentiment || "neutral"
  ).toLowerCase();

  animateGauge(score);
  toxScoreValue.textContent = score;

  riskValue.textContent = risk;
  riskValue.className =
    `badge-value ${riskTagClass(risk)}`;

  sentimentValue.textContent = sentiment;
  sentimentValue.className =
    `badge-value ${sentimentTagClass(sentiment)}`;

  drawTrace(text, score);
  renderCategories(result.categories || {});

  rewriteText.textContent =
    result.rewrite || text;
}

function animateGauge(score) {
  const offset =
    GAUGE_CIRCUMFERENCE -
    (GAUGE_CIRCUMFERENCE * score / 100);

  gaugeFill.style.strokeDashoffset = offset;
  gaugeFill.style.stroke = scoreColor(score);

  const angle =
    -90 + (score / 100) * 180;

  gaugeNeedle.style.transform =
    `rotate(${angle}deg)`;
}

function drawTrace(text, score) {
  const words = text.split(/\s+/).filter(Boolean);

  const sampleCount = Math.min(
    Math.max(words.length, 8),
    40
  );

  const points = [];
  const amplitude =
    8 + (score / 100) * 18;

  for (let index = 0; index < sampleCount; index++) {
    const x =
      (index / (sampleCount - 1)) * 400;

    const wobble =
      Math.sin(index * 1.7 + score) *
      amplitude;

    const spike =
      (Math.random() - 0.5) *
      (score / 100) *
      20;

    const y = 30 + wobble + spike;

    points.push(
      `${x.toFixed(1)},${clamp(y, 4, 56).toFixed(1)}`
    );
  }

  tracePolyline.setAttribute(
    "points",
    points.join(" ")
  );

  tracePolyline.style.stroke =
    scoreColor(score);
}

function renderCategories(categories) {
  const labelElement =
    categoryList.querySelector(".section-label");

  categoryList.innerHTML = "";

  if (labelElement) {
    categoryList.appendChild(labelElement);
  }

  const defaults = {
    toxic: 0,
    severe_toxicity: 0,
    insult: 0,
    threat: 0,
    obscene: 0,
    identity_attack: 0
  };

  const merged = {
    ...defaults,
    ...categories
  };

  Object.entries(merged)
    .sort((first, second) => second[1] - first[1])
    .forEach(([key, value]) => {
      const percentage = clamp(
        Math.round(Number(value) || 0),
        0,
        100
      );

      const row =
        document.createElement("div");

      row.className = "cat-row";

      const name =
        document.createElement("span");

      name.className = "cat-name";
      name.textContent =
        key.replaceAll("_", " ");

      const bar =
        document.createElement("span");

      bar.className = "cat-bar";

      const fill =
        document.createElement("span");

      fill.className = "cat-fill";
      fill.style.width =
        `${percentage}%`;

      fill.style.background =
        scoreColor(percentage);

      const valueElement =
        document.createElement("span");

      valueElement.className = "cat-pct";
      valueElement.textContent =
        `${percentage}%`;

      bar.appendChild(fill);
      row.appendChild(name);
      row.appendChild(bar);
      row.appendChild(valueElement);
      categoryList.appendChild(row);
    });
}

function addLogEntry(text, result) {
  scanCounter += 1;

  logCount.textContent =
    `${scanCounter} scan${scanCounter === 1 ? "" : "s"}`;

  logEmpty.hidden = true;

  const risk = String(
    result.risk_level ||
    scoreToRisk(result.toxicity_score ?? 0)
  ).toLowerCase();

  const row =
    document.createElement("div");

  row.className = "log-row";

  const comment =
    document.createElement("span");

  comment.className = "log-comment";
  comment.textContent = text;

  const riskElement =
    document.createElement("span");

  riskElement.className =
    `log-risk ${riskTagClass(risk)}`;

  riskElement.textContent = risk;

  const time =
    document.createElement("span");

  time.className = "log-time";

  time.textContent =
    new Date().toLocaleTimeString(
      [],
      {
        hour: "2-digit",
        minute: "2-digit"
      }
    );

  row.appendChild(comment);
  row.appendChild(riskElement);
  row.appendChild(time);
  logTable.prepend(row);
}

function copyRewrite() {
  const text = rewriteText.textContent;

  if (!text || text === "—") {
    return;
  }

  navigator.clipboard
    ?.writeText(text)
    .then(() => {
      const originalLabel =
        copyRewriteBtn.textContent;

      copyRewriteBtn.textContent =
        "Copied";

      setTimeout(() => {
        copyRewriteBtn.textContent =
          originalLabel;
      }, 1200);
    });
}

function clamp(number, minimum, maximum) {
  return Math.max(
    minimum,
    Math.min(maximum, number)
  );
}

function scoreToRisk(score) {
  if (score >= 80) {
    return "critical";
  }

  if (score >= 60) {
    return "high";
  }

  if (score >= 30) {
    return "moderate";
  }

  return "low";
}

function riskTagClass(risk) {
  const normalizedRisk =
    String(risk).toLowerCase();

  if (
    normalizedRisk === "critical" ||
    normalizedRisk === "high"
  ) {
    return "tag-danger";
  }

  if (
    normalizedRisk === "moderate" ||
    normalizedRisk === "medium"
  ) {
    return "tag-warn";
  }

  return "tag-safe";
}

function sentimentTagClass(sentiment) {
  if (sentiment === "negative") {
    return "tag-danger";
  }

  if (sentiment === "positive") {
    return "tag-safe";
  }

  return "tag-warn";
}

function scoreColor(score) {
  if (score >= 70) {
    return "var(--danger)";
  }

  if (score >= 35) {
    return "var(--warn)";
  }

  return "var(--safe)";
}

init();
