# I Built My First AI Agent on a Local LLM — And It Analyzes My Bank Statements

*No OpenAI key. No cloud. No data leaving my laptop. Just Python, Ollama, and a 4B parameter model doing real work.*

---

Everybody is building agents on top of GPT‑4 or Claude. I wanted to prove something different to myself: **an agent is not a model. An agent is a loop around a model.** And if that's true, the model underneath can be anything — including a tiny open model running on my MacBook with no internet connection.

So I built one. Two capabilities:

1. **Launch a video game** (a little Dangerous Dave clone I had lying around)
2. **Read a PDF of my bank statement and tell me where my money went**

The whole thing runs on **Ollama + Gemma 3 (4B)**, locally. This post walks through how it works, what I learned, and the exact architecture.

---

## Why local?

Three reasons, honestly:

- **Privacy.** I'm not uploading my bank statement to someone else's server to find out I spend too much on Swiggy.
- **Cost.** Zero. No tokens. No quota. No "you've used 80% of your credits" email.
- **Proof.** If my agent works on a 4B open model, it will work on anything. If it fails, it's my prompt, not the model.

---

## The mental model: an agent is just a loop

Before any code, here's what an "agent" actually is:

```
┌─────────────────────────────────────────────────────────┐
│                      AGENT LOOP                         │
│                                                         │
│   User query                                            │
│       │                                                 │
│       ▼                                                 │
│   ┌──────┐   prompt    ┌───────────┐                    │
│   │ Loop │ ──────────► │    LLM    │                    │
│   │      │             │  (router) │                    │
│   │      │ ◄────────── │           │                    │
│   └──┬───┘  JSON reply └───────────┘                    │
│      │                                                  │
│      │ is it a tool call?                               │
│      ├─ yes ─► run tool ─► feed result back ─► loop     │
│      └─ no  ─► return final answer to user              │
└─────────────────────────────────────────────────────────┘
```

That's it. That's the whole trick. The LLM is a **router** that decides *which tool to call* — it doesn't run the tool, it doesn't do math, it doesn't read the PDF. It just emits JSON like:

```json
{"tool_name": "analyze_bank_statement", "tool_arguments": {"path": "/tmp/april.pdf"}}
```

…and my Python code does the work.

---

## The architecture

Here is the full system, end-to-end:

```
                   ┌──────────────────────┐
                   │   Browser (Chat UI)  │  ◄── Flask + vanilla JS
                   │  text box + upload   │
                   └──────────┬───────────┘
                              │ POST /chat
                              │ POST /upload
                              ▼
                   ┌──────────────────────┐
                   │    Flask server      │
                   │     chat_app.py      │
                   └──────────┬───────────┘
                              │ run_agent(query)
                              ▼
                   ┌──────────────────────┐
                   │    Agent loop        │
                   │     my_agent.py      │
                   └──┬─────────────────┬─┘
                      │                 │
         call_llm()   │                 │  tool dispatch
                      ▼                 ▼
             ┌────────────────┐   ┌──────────────────────┐
             │ Ollama (local) │   │  Tool registry       │
             │  gemma3:4b     │   │                      │
             │  format=json   │   │  play_dangerous_dave │
             │  temp=0.1      │   │  analyze_bank_stmt   │
             └────────────────┘   └──────┬───────────────┘
                                         │
                              ┌──────────┴─────────────┐
                              ▼                        ▼
                   ┌────────────────────┐   ┌────────────────────┐
                   │  pygame subprocess │   │  pdfplumber +      │
                   │  (Dave game)       │   │  regex + keyword   │
                   │                    │   │  category rules    │
                   └────────────────────┘   └────────────────────┘
```

The important part: the LLM and the tools **never touch each other**. They only talk through my Python loop. That separation is what makes an agent an agent.

---

## The four pieces

### 1. The LLM call (`call_llm`)

The whole reason this works on a small local model is one flag: `format: "json"`. Ollama forces the model to emit valid JSON, period. Without it, a 4B model will cheerfully return Markdown, natural language, emoji — and parsing becomes a nightmare.

```python
response = requests.post(
    f"{OLLAMA_HOST}/api/generate",
    json={
        "model": "gemma3:4b",
        "prompt": prompt,
        "stream": False,
        "format": "json",        # ← the magic
        "options": {"temperature": 0.1},
    },
    timeout=180,
)
```

### 2. The system prompt

This is the contract. I tell the model: *here are your tools, here are the exact shapes of the two JSON responses I'll accept, here are three worked examples.*

```
If you need to use a tool:
{"tool_name": "<name>", "tool_arguments": {"<arg_name>": "<value>"}}

If you have the final answer:
{"answer": "<your final answer>"}
```

Small models live and die by examples. I give three. Covering: a tool with args, a tool with no args, a direct answer.

### 3. The tools

Two of them, very different in character.

**Tool A — launch the game.** Nothing clever. Just spawn a subprocess so the agent isn't blocked by the pygame window:

```python
def play_dangerous_dave() -> str:
    subprocess.Popen([sys.executable, DAVE_PATH], cwd=HERE)
    return json.dumps({"status": "launched"})
```

**Tool B — the bank statement parser.** This is where the interesting decision is.

I did **not** feed the PDF text to the LLM. A statement can have 200 transactions. A 4B model will either hallucinate totals or run out of context. Instead, categorization happens **inside the tool** using keyword rules. The LLM only ever sees the summary.

```
┌───────────────────────┐
│   PDF on disk         │
└──────────┬────────────┘
           │ pdfplumber.open()
           ▼
┌───────────────────────┐
│   Raw text per page   │
└──────────┬────────────┘
           │ regex: last float on each line = amount
           ▼
┌───────────────────────┐
│   [(desc, amount),    │
│    (desc, amount), …] │
└──────────┬────────────┘
           │ CATEGORY_RULES: first matching keyword wins
           ▼
┌───────────────────────┐
│  food:      1,650     │
│  travel:    4,547     │
│  rent:      25,000    │
│  …                    │
└───────────────────────┘
```

The rules table is a list of `(category, [keywords])` tuples: Swiggy/Zomato → food, Uber/Ola/IRCTC → travel, Amazon/Flipkart → shopping, and so on. First match wins. Unmatched → `other`.

That's it. 30 lines of logic. Zero LLM involvement.

### 4. The loop

```python
for iteration in range(max_iterations):
    prompt = build_prompt(messages)
    response_text = call_llm(prompt)
    parsed = parse_llm_response(response_text)

    if "answer" in parsed:
        return parsed["answer"]

    if "tool_name" in parsed:
        tool_args = extract_tool_args(parsed, parsed["tool_name"])
        tool_result = tools[parsed["tool_name"]](**tool_args)
        messages.append({"role": "assistant", "content": response_text})
        messages.append({"role": "tool", "content": tool_result})
```

One decision per iteration. Max five iterations. Done.

---

## The part nobody warns you about: small local models are sloppy

Cloud models like Claude and Gemini will almost always give you exactly what you asked for. Local 4B models are… creative.

Here are the real things Gemma 3 4B did to me that I had to handle:

| Expected                                  | What Gemma emitted                         |
|-------------------------------------------|--------------------------------------------|
| `{"tool_arguments": {"city": "Mumbai"}}`  | `{"tool_agents": ...}` (yes, a typo)       |
| `{"tool_arguments": {"path": "/tmp/x"}}`  | `{"arguments": "/tmp/x"}` (raw string!)    |
| `{"tool_arguments": {"city": "Mumbai"}}`  | `{"city": "Mumbai"}` (args at top level)   |
| Plain JSON                                | JSON wrapped in ```` ```json ``` ```` fence |

So I wrote a defensive extractor. It tries a list of known aliases (`tool_arguments`, `tool_args`, `arguments`, `args`, `parameters`, `tool_agents`...), falls back to top-level keys, and if the value is a raw string it uses `inspect.signature` to wrap it in the right parameter name.

It's ugly. It's also the difference between an agent that works and a demo that works once.

---

## The chat UI

The CLI worked fine, but I wanted something I could show people. Flask + 80 lines of HTML gave me a chat window with a PDF upload button. The upload saves to `/tmp/agent_uploads/`, auto-fills the prompt with the right path, and the user just hits Send. All the agent's internal iterations stream to the terminal where the server runs — so you watch your agent think in real time.

```
┌──────────────────────────────┐        ┌────────────────────┐
│  Browser chat UI             │        │  Terminal          │
│                              │        │                    │
│  You: analyze my stmt.pdf    │ ─────► │  >>> USER: ...     │
│  Bot: Your top spend was…    │        │  Iter 1: tool call │
│                              │ ◄───── │  Iter 2: answer    │
│  [Upload PDF]                │        │                    │
└──────────────────────────────┘        └────────────────────┘
```

---

## What this cost me

- **Time:** one evening.
- **Money:** ₹0.
- **Data leaked to third parties:** 0 bytes.
- **Value:** I now genuinely understand what an agent is, and I can build one on any model I can get my hands on. That's worth more than the API credits I didn't spend.

---

## What's next

- Swap the keyword category rules for a second LLM pass, so the model categorizes each merchant. Slower, more accurate, more interesting.
- Add OCR (pytesseract) for scanned statements.
- Turn tools into MCP servers so other agents can use them too.
- Give it memory so it can answer "how does this month compare to last month?"

But the foundation is done. **An agent is a loop around a model.** That sentence is worth a thousand framework tutorials.

---

*Code for everything in this post lives in `my_agent.py`, `chat_app.py`, and `dangerous_dave.py`. Total: about 500 lines including comments. If a 4B model on a laptop can route this, yours can too.*
