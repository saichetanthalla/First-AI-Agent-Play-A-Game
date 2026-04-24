# Local AI Agent

Youtube Demo: https://youtu.be/URiL0cZwBaI

A local AI agent that runs entirely on my laptop using Ollama and Gemma 3 (4B) — no API keys, no cloud, no data leaving my machine. It launches apps on command and reads bank-statement PDFs to categorize my spending. Built in under 500 lines of Python. An agent is just a loop around a model.

## Capabilities

1. **`play_dangerous_dave()`** — launches a pygame platformer.
2. **`analyze_bank_statement(path)`** — reads a PDF bank statement and returns total spend grouped by category.

## Setup

```bash
# 1. Install Ollama from https://ollama.com and pull the model
ollama pull gemma3:4b
ollama serve

# 2. Install Python deps
pip install -r requirements.txt

# 3. Run the terminal agent
python my_agent.py

# …or the web chat UI (open http://127.0.0.1:8000)
python chat_app.py
```

## Files

| File | Purpose |
|---|---|
| `my_agent.py`        | Agent loop, tools, system prompt |
| `chat_app.py`        | Flask web chat UI with PDF upload |
| `dangerous_dave.py`  | The pygame game the agent can launch |
| `make_sample_pdf.py` | Generates a synthetic bank statement for testing |

## Writeups

- `ARTICLE.md` — Medium-style deep dive on the architecture
- `DEMO_PITCH.md` — 90-second demo video script
- `YOUTUBE_DESCRIPTION.md` — YouTube upload description
