# Math Dost — AI Maths Tutor

**Math Dost** is an interactive, kids-friendly Streamlit web application built to make arithmetic learning engaging, visual, and accessible across regional languages in Pakistan. It combines a deterministic BODMAS expression solver, an AI/fallback tutor chat, guided topic lessons with multiplication tables, a 100-point quiz mode, and a separated layout for language selection and course navigation.

## Key Features

* **4-Language Localization (with RTL Support):**
  * Supports **Roman Urdu**, **Sindhi (`سنڌي`)**, **Punjabi (`پنجابی` / Shahmukhi)**, and **English**.
  * Applies right-to-left (`md-rtl`) styling and Unicode isolate marks where needed so numbers and operators stay readable inside RTL text.
* **Separated Navigation Frame:**
  * Keeps **Languages** in their own labeled container (`Languages` + localized word for language) visually separated from **Course Sections** (`Solver`, `AI Tutor`, `Learn & Practice`, `Quiz (100)`).
* **Arithmetic Solver (Explicit Evaluation):**
  * Evaluates arithmetic expressions using a custom recursive-descent **BODMAS parser** supporting `+`, `-`/`−`, `×`/`*`, `÷`/`/`, decimals, unary signs, and parentheses.
  * **Explicit-only solving:** Clicking quick signs (`+`, `−`, `×`, `÷`, `(`, `)`) or preset buttons appends/sets the input and clears any previous result; answers and step-by-step explanations only appear after pressing **Enter** or clicking **Solve**.
  * Includes a **Compare All (4 Languages)** toggle to view step-by-step breakdowns across all four languages side by side.
* **AI Tutor Chat:**
  * Sends recent conversation history to an OpenAI-compatible Chat Completions endpoint (configured via environment variables or Streamlit secrets).
  * Falls back to a built-in rule/expression handler when no API key is configured or when a request fails.
* **Learn & Practice:**
  * Covers **Addition**, **Subtraction**, **Multiplication**, **Division**, **Tables (2–10)** with previous/next and direct number buttons, and **Fractions**.
  * Generates 3 practice questions per session with persistent `Check` feedback across Streamlit reruns.
* **Maths Quiz (Max Score: 100):**
  * Offers **All (20 questions, 5 pts each)** and category banks (**Addition**, **Subtraction**, **Multiplication**, **Division** — 10 questions each, 10 pts each).

## Project Structure

```text
MathDost Ai/
├── .streamlit/
│   └── config.toml     # Streamlit theme and app configuration
├── .env                # Local environment variables (excluded from git)
├── .gitignore          # Files/folders ignored by Git (e.g., .env, secrets.toml)
├── app.py              # Main Streamlit application, parser, UI styling, state callbacks
├── README.md           # Project documentation
└── requirements.txt    # Python dependencies for local and cloud deployment
```

## Setup & Running Locally

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```
2. Start the app:

   ```bash
   streamlit run app.py
   ```