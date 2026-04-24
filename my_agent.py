"""
My First Agent — runs on LOCAL Ollama (gemma4:e4b)

Two capabilities:
  1. play_dangerous_dave()           -> launches the pygame platformer
  2. analyze_bank_statement(path)    -> reads a bank-statement PDF and
                                         returns spend grouped by category

Setup:
    pip install requests python-dotenv pdfplumber pygame
    ollama serve
    ollama pull gemma4:e4b
    python my_agent.py
"""
import requests
import json
import re
import os
import sys
import subprocess
import inspect
from collections import defaultdict
from dotenv import load_dotenv

import pdfplumber
load_dotenv()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma4:e4b")

HERE = os.path.dirname(os.path.abspath(__file__))
DAVE_PATH = os.path.join(HERE, "dangerous_dave.py")


def call_llm(prompt: str) -> str:
    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.1},
            },
            timeout=180,
        )
        response.raise_for_status()
        return response.json()["response"]
    except requests.ConnectionError:
        raise RuntimeError(
            f"Can't reach Ollama at {OLLAMA_HOST}. Is it running? Try: ollama serve"
        )
    except requests.HTTPError as e:
        raise RuntimeError(
            f"Ollama API error: {e}. Did you pull the model? Try: ollama pull {OLLAMA_MODEL}"
        )

system_prompt = """You are a helpful AI agent that uses tools to help the user.

You have access to the following tools:

1. play_dangerous_dave() -> str
   Launch the Dangerous Dave platformer game. Takes no arguments.
   Use when the user wants to play, open, start, or run the game.

2. analyze_bank_statement(path: str) -> str
   Read a bank-statement PDF at `path` and return total spend grouped by category
   (food, travel, shopping, utilities, entertainment, etc.) plus a total.
   Use when the user wants to analyze, categorize, summarize, or review a bank statement / spending.

You must respond in ONE of these two JSON formats:

If you need to use a tool:
{"tool_name": "<name>", "tool_arguments": {"<arg_name>": "<value>"}}

If the tool takes no arguments, use an empty object:
{"tool_name": "play_dangerous_dave", "tool_arguments": {}}

If you have the final answer:
{"answer": "<your final answer>"}

EXAMPLES:

User: Launch dangerous dave
Response: {"tool_name": "play_dangerous_dave", "tool_arguments": {}}
Tool Result: {"status": "launched"}
Response: {"answer": "Dangerous Dave is launching in a new window. Have fun!"}

User: Analyze my statement at /tmp/april.pdf
Response: {"tool_name": "analyze_bank_statement", "tool_arguments": {"path": "/tmp/april.pdf"}}
Tool Result: {"total_spend": 41250.0, "by_category": {"food": 8200, "travel": 12500, ...}}
Response: {"answer": "You spent 41,250 total. Biggest buckets: travel 12,500; food 8,200; ..."}

RULES:
- Respond with ONLY the JSON. No markdown fences. No extra text.
- The key is EXACTLY "tool_arguments" and it is always an object.
- After a tool result, either call another tool or give the final answer.
"""


def play_dangerous_dave() -> str:
    """Launch dangerous_dave.py in a separate process so the agent isn't blocked."""
    if not os.path.exists(DAVE_PATH):
        return json.dumps({"error": f"Game file not found at {DAVE_PATH}"})
    try:
        subprocess.Popen(
            [sys.executable, DAVE_PATH],
            cwd=HERE,
        )
        return json.dumps({"status": "launched", "path": DAVE_PATH})
    except Exception as e:
        return json.dumps({"error": f"Failed to launch game: {e}"})


# Keyword -> category rules. First match wins.
CATEGORY_RULES = [
    ("food",          ["swiggy", "zomato", "ubereats", "dominos", "mcdonald", "kfc",
                       "starbucks", "cafe", "restaurant", "food", "pizza", "burger",
                       "bakery", "hotel "]),
    ("groceries",     ["bigbasket", "blinkit", "zepto", "dmart", "grofers", "reliance fresh",
                       "supermarket", "grocery", "kirana", "more retail"]),
    ("travel",        ["uber", "ola", "rapido", "irctc", "indigo", "vistara", "air india",
                       "spicejet", "makemytrip", "goibibo", "cleartrip", "redbus",
                       "metro", "petrol", "fuel", "hpcl", "iocl", "bpcl", "toll"]),
    ("shopping",      ["amazon", "flipkart", "myntra", "ajio", "meesho", "nykaa",
                       "tatacliq", "shopper", "lifestyle", "decathlon", "ikea"]),
    ("entertainment", ["netflix", "prime video", "hotstar", "spotify", "youtube",
                       "bookmyshow", "pvr", "inox", "disney"]),
    ("utilities",     ["electricity", "bescom", "water", "gas", "airtel", "jio", "vi ",
                       "vodafone", "broadband", "act fibernet", "recharge", "bill pay"]),
    ("rent",          ["rent", "nobroker", "lease"]),
    ("health",        ["apollo", "pharmacy", "medplus", "1mg", "pharmeasy", "hospital",
                       "clinic", "diagnostic", "practo"]),
    ("finance",       ["emi", "loan", "insurance", "lic ", "mutual fund", "sip ",
                       "zerodha", "groww", "upstox", "policy"]),
    ("transfers",     ["upi", "imps", "neft", "rtgs", "transfer to", "sent to",
                       "paid to"]),
    ("atm",           ["atm", "cash wdl", "cash withdrawal"]),
]


def _categorize(description: str) -> str:
    d = description.lower()
    for cat, keywords in CATEGORY_RULES:
        for kw in keywords:
            if kw in d:
                return cat
    return "other"


# Matches an amount like 1,234.56 or 1234 at the end of a line (debits).
AMOUNT_RE = re.compile(r"([\d,]+\.\d{2})")


def _extract_transactions(text: str):
    """
    Very forgiving parser: walks lines, picks the last numeric amount on each line
    as the transaction amount. Works for most Indian bank PDFs where each row ends
    with the debit/credit amount. Returns list of (description, amount) tuples.
    """
    txns = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        amounts = AMOUNT_RE.findall(line)
        if not amounts:
            continue
        # Last number on the line is usually the transaction amount
        try:
            amt = float(amounts[-1].replace(",", ""))
        except ValueError:
            continue
        if amt <= 0:
            continue
        # Strip the amounts out of the description
        desc = AMOUNT_RE.sub("", line).strip()
        # Drop dates like 01/04/2026 or 01-04-26
        desc = re.sub(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b", "", desc).strip()
        if len(desc) < 3:
            continue
        txns.append((desc, amt))
    return txns


def analyze_bank_statement(path: str) -> str:
    path = os.path.expanduser(path)
    if not os.path.exists(path):
        return json.dumps({"error": f"File not found: {path}"})
    if not path.lower().endswith(".pdf"):
        return json.dumps({"error": "Expected a .pdf file"})

    try:
        text_chunks = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                t = page.extract_text() or ""
                text_chunks.append(t)
        text = "\n".join(text_chunks)
    except Exception as e:
        return json.dumps({"error": f"Failed to read PDF: {e}"})

    txns = _extract_transactions(text)
    if not txns:
        return json.dumps({"error": "Could not find any transactions in the PDF"})

    # Heuristic: the largest single number is almost always a running balance,
    # not a transaction. Drop anything >= 5x the median to avoid balances.
    amounts_sorted = sorted(a for _, a in txns)
    median = amounts_sorted[len(amounts_sorted) // 2]
    filtered = [(d, a) for d, a in txns if a <= max(median * 20, 100000)]

    totals = defaultdict(float)
    counts = defaultdict(int)
    for desc, amt in filtered:
        cat = _categorize(desc)
        totals[cat] += amt
        counts[cat] += 1

    by_category = {
        cat: {"total": round(totals[cat], 2), "count": counts[cat]}
        for cat in sorted(totals, key=lambda c: -totals[c])
    }
    total_spend = round(sum(totals.values()), 2)

    return json.dumps({
        "total_spend": total_spend,
        "transaction_count": len(filtered),
        "by_category": by_category,
    })


tools = {
    "play_dangerous_dave": play_dangerous_dave,
    "analyze_bank_statement": analyze_bank_statement,
}


def extract_tool_args(parsed: dict, tool_name: str) -> dict:
    CANDIDATE_KEYS = (
        "tool_arguments", "tool_args", "arguments", "args",
        "parameters", "params", "tool_agents", "input", "inputs",
    )
    raw = None
    for key in CANDIDATE_KEYS:
        if key in parsed:
            raw = parsed[key]
            break
    if raw is None:
        extras = {k: v for k, v in parsed.items()
                  if k not in ("tool_name", "answer", "name")}
        if extras:
            raw = extras
    if isinstance(raw, dict):
        return raw
    if raw is not None and tool_name in tools:
        sig = inspect.signature(tools[tool_name])
        params = [p for p in sig.parameters if p != "self"]
        if len(params) == 1:
            return {params[0]: raw}
    return {}


def parse_llm_response(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
        if text.startswith("json"):
            text = text[4:].strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    m = re.search(r'\{.*\}', text, re.DOTALL)
    if m:
        return json.loads(m.group())
    raise ValueError(f"Could not parse LLM response: {text[:200]}")


def run_agent(user_query: str, max_iterations: int = 5, verbose: bool = True):
    if verbose:
        print(f"\n{'='*60}\n  User: {user_query}\n{'='*60}")

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_query},
    ]

    for iteration in range(max_iterations):
        if verbose:
            print(f"\n--- Iteration {iteration + 1} ---")

        prompt = ""
        for msg in messages:
            if msg["role"] == "system":
                prompt += msg["content"] + "\n\n"
            elif msg["role"] == "user":
                prompt += f"User: {msg['content']}\n\n"
            elif msg["role"] == "assistant":
                prompt += f"Assistant: {msg['content']}\n\n"
            elif msg["role"] == "tool":
                prompt += f"Tool Result: {msg['content']}\n\n"

        response_text = call_llm(prompt)
        if verbose:
            print(f"LLM: {response_text.strip()}")

        try:
            parsed = parse_llm_response(response_text)
        except (ValueError, json.JSONDecodeError) as e:
            if verbose:
                print(f"Parse error: {e}. Retrying...")
            messages.append({"role": "assistant", "content": response_text})
            messages.append({"role": "user",
                             "content": "Please respond with valid JSON only."})
            continue

        if "answer" in parsed:
            if verbose:
                print(f"\n{'='*60}\n  Agent: {parsed['answer']}\n{'='*60}")
            return parsed["answer"]

        if "tool_name" in parsed:
            tool_name = parsed["tool_name"]
            tool_args = extract_tool_args(parsed, tool_name)

            if verbose:
                print(f"→ Calling: {tool_name}({tool_args})")

            if tool_name not in tools:
                err = json.dumps({"error": f"Unknown tool: {tool_name}. "
                                           f"Available: {list(tools.keys())}"})
                messages.append({"role": "assistant", "content": response_text})
                messages.append({"role": "tool", "content": err})
                continue

            try:
                result = tools[tool_name](**tool_args)
            except TypeError as e:
                err = json.dumps({"error": f"Bad arguments for {tool_name}: {e}"})
                messages.append({"role": "assistant", "content": response_text})
                messages.append({"role": "tool", "content": err})
                continue

            if verbose:
                print(f"→ Result: {result[:300]}{'...' if len(result) > 300 else ''}")
            messages.append({"role": "assistant", "content": response_text})
            messages.append({"role": "tool", "content": result})

    print("\nMax iterations reached.")
    return None


# ============================================================
# Main
# ============================================================

def _check_ollama():
    try:
        r = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        r.raise_for_status()
    except requests.RequestException:
        print(f"Can't reach Ollama at {OLLAMA_HOST}. Start it with: ollama serve")
        return False
    models = [m["name"] for m in r.json().get("models", [])]
    if not any(m.startswith(OLLAMA_MODEL.split(":")[0]) for m in models):
        print(f"Model '{OLLAMA_MODEL}' not installed. Run: ollama pull {OLLAMA_MODEL}")
        return False
    return True


if __name__ == "__main__":
    print(f"My Agent — {OLLAMA_MODEL} via Ollama")
    if not _check_ollama():
        sys.exit(1)

    # Interactive mode: type queries, ask it to play the game or analyze a PDF.
    print("\nExamples:")
    print("  > launch dangerous dave")
    print("  > analyze my bank statement at ~/Downloads/statement.pdf")
    print("  (Ctrl-C to quit)\n")

    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not q:
            continue
        run_agent(q)
