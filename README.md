# ResearchMate AI

A lightweight browser-based research assistant for economics and energy-policy research.

## Install

1. Install Python 3.10 or newer.
2. Extract this folder.
3. Open a terminal in this folder and run:

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install dependencies and start:
```bash
pip install -r requirements.txt
streamlit run app.py
```

Your browser will open the app, usually at http://localhost:8501.

## Cloud mode (recommended for low laptop workload)

1. Create an account at https://openrouter.ai/
2. Generate an API key.
3. Paste it into the app's sidebar.
4. Select a currently available free model. The default model ID is only a starting point; check OpenRouter's current model catalogue and free-tier limits.

Cloud requests use the provider's servers. Your laptop still uses some electricity for the browser and app, and provider free-tier limits apply. No unlimited access is promised.

## Local mode (optional)

You can connect an OpenAI-compatible local server such as Ollama at `http://localhost:11434/v1`. Start Ollama separately and use a model installed on your machine. This avoids per-request API charges but uses local CPU/GPU, RAM and electricity.

## Privacy

The API key is entered at runtime and is not written to a file by this app. PDF text and prompts are sent to whichever provider you select. Do not upload confidential research, personal data, or restricted documents unless you have permission. This starter app does not provide encrypted long-term chat storage.

## Notes

- Scanned PDFs may not yield extractable text; OCR is not included.
- Large PDFs are truncated to keep requests manageable.
- Free model availability and limits can change.
- Verify all citations, calculations, code and research claims.
