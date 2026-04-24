# Demo Video Pitch — My Local Agent

**Total runtime: ~90 seconds.** Tight, confident, no waffle.

---

## [0:00 – 0:10]  HOOK

> "Everyone is building AI agents on ChatGPT and Claude. I built one that runs **entirely on my laptop** — no API keys, no internet, no data leaving my machine. And it just analyzed my bank statement."

*(On screen: your terminal + browser side-by-side, Ollama logo visible.)*

---

## [0:10 – 0:25]  THE PROBLEM

> "I wanted to prove something to myself. An agent isn't a model — it's a **loop** around a model. If that's true, the model can be anything. So I picked the smallest open model I had, Gemma 3 with 4 billion parameters, and gave it two jobs."

*(On screen: show the architecture diagram from your article. Zoom in on "Agent loop → LLM → Tool → back to loop".)*

---

## [0:25 – 0:50]  DEMO 1 — The Game

> "Job one: launch a game when I ask. Watch."

*(Type in the chat UI: **"launch dangerous dave"**)*

*(The game window pops up. You keep talking over it.)*

> "Notice — I didn't say 'run the script' or 'execute dangerous_dave.py'. I said it in plain English. The local model figured out which tool to call, called it, and replied. Total round trip: about two seconds on a MacBook."

---

## [0:50 – 1:20]  DEMO 2 — The Real One

> "Job two is the interesting one. I uploaded my bank statement as a PDF."

*(Click the **Upload PDF** button. Pick a statement.)*

> "The agent reads the PDF, extracts every transaction, categorizes each one — food, travel, rent, shopping — and sends me back a summary."

*(Hit Send. The answer appears: "Your total spend was ₹56,000. Top buckets: rent 25,000, finance 8,500, shopping 6,600…")*

> "Here's the key design choice. The LLM never sees my transactions. A 4B model would hallucinate the totals. Instead, my tool does the parsing and the math — the model just routes the request and narrates the answer. **That's the separation of concerns that makes local agents actually work.**"

*(Cut to the terminal showing the agent loop logs: "Iteration 1 → tool call → Iteration 2 → answer". Let viewers see the thinking.)*

---

## [1:20 – 1:30]  CLOSE

> "Zero dollars in API costs. Zero bytes leaked to a third party. One evening to build. The whole thing is under 500 lines of Python. If a 4-billion parameter model on a laptop can do this — imagine what you can build."

*(End card: your name + GitHub handle + "Built with Ollama + Gemma 3 + Python".)*

---

# Speaker notes

- **Pace:** talk faster than feels natural. Viewers drop off hard after 60 seconds.
- **Screen layout:** split screen — browser chat on the left, terminal logs on the right. The logs scrolling live is the moneyshot; it makes the "thinking" visible.
- **Don't explain the code in the video.** Link the article in the description. The video sells the *idea*; the article sells the *implementation*.
- **Cut every "um", "so", "basically".** Two-pass edit.

---

# One-liner (for the video title / LinkedIn post)

> **I built an AI agent that analyzes my bank statement — without sending a single byte to the cloud. Here's how.**

---

# Alternate hooks if the first one feels too generic

1. *"This agent just told me I spend too much on Swiggy. It never left my laptop to do it."*
2. *"Everyone's worried about giving their bank data to ChatGPT. I gave mine to a model running on my MacBook instead."*
3. *"An agent is not a model. An agent is a loop around a model. Let me show you what that means — on a 4B open model, with no internet."*
