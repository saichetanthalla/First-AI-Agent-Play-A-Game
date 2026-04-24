# YouTube description

---

## Short version (for the top of the description — what viewers see before "Show more")

I built an AI agent that runs **entirely on my laptop** — no OpenAI, no Claude, no API keys, no internet. It launches apps on command and analyzes my bank statement without a single byte leaving my machine. Here's how.

---

## Full version (paste the whole thing)

```
I built an AI agent that runs ENTIRELY on my laptop — no OpenAI, no Claude,
no API keys, no internet. It launches apps on command and analyzes my bank
statement without a single byte leaving my machine.

Powered by Ollama + Gemma 3 (4B parameters). The whole thing is under 500
lines of Python.

The core insight: an agent is NOT a model. An agent is a LOOP around a model.
Once you believe that, you can build agents on anything — including a tiny
open model running on a MacBook with the Wi-Fi turned off.

⏱  TIMESTAMPS
00:00  The pitch — a local agent on a 4B model
00:10  Why local? (privacy, cost, proof)
00:25  Demo 1 — launching a game with natural language
00:50  Demo 2 — reading a bank statement PDF and categorizing spend
01:20  The key design choice most people get wrong
01:30  Close

🛠  WHAT I USED
• Ollama          → runs the LLM locally
• Gemma 3 (4B)    → the "brain" that routes tool calls
• Python + Flask  → agent loop + chat UI
• pdfplumber      → PDF transaction extraction
• pygame          → the Dangerous Dave mini-game

💡  THE BIG IDEA
The LLM never sees my raw transactions. A small model would hallucinate the
totals. Instead the Python tool does the parsing and math — the model only
routes the request and narrates the answer. That separation of concerns is
what makes local agents actually work.

📖  DEEP DIVE
I wrote a full article breaking down the architecture, the prompt design,
and the defensive tricks I had to add because small local models are sloppy
with JSON:
👉 [paste Medium link here]

💻  CODE
👉 [paste GitHub link here]

📬  CONNECT
LinkedIn: [your link]
Twitter/X: [your link]

If this video helped you think differently about agents, a like + subscribe
genuinely helps the channel. Comments with questions get answers.

#AIAgents #Ollama #LocalLLM #Gemma #Python #OpenSource #BuildInPublic
#AIEngineering #GenerativeAI #Privacy
```

---

## Thumbnail text suggestions (pick one)

1. **LOCAL AGENT · NO API KEY · 4B MODEL**
2. **I gave my bank statement to an AI — it never left my laptop.**
3. **Built an Agent on a 4B Model. On My MacBook. Offline.**

## Title suggestions (pick one)

1. **I Built an AI Agent That Runs 100% on My Laptop (No OpenAI, No Cloud)**
2. **This AI Agent Analyzed My Bank Statement — Without Internet**
3. **Building a Local AI Agent with Ollama + Gemma in Under 500 Lines**
4. **Your First AI Agent Shouldn't Use OpenAI. Here's Why.**

## Pinned comment (post this yourself right after upload — boosts engagement)

> Quick clarification for the comments: the LLM here is a **router**, not a calculator. It decides *which tool* to call. The actual PDF parsing, categorization, and math happen in plain Python. That's why a 4B model can do this reliably. Ask me anything below 👇
```
