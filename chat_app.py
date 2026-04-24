"""
Web chat UI for my_agent.

Run:
    python chat_app.py
Then open http://localhost:5000 in your browser.

Agent logs stream to the terminal where you ran this.
"""
import os
import tempfile
from flask import Flask, request, jsonify, render_template_string

from my_agent import run_agent, _check_ollama, OLLAMA_MODEL

app = Flask(__name__)
UPLOAD_DIR = os.path.join(tempfile.gettempdir(), "agent_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


PAGE = """
<!doctype html>
<html>
<head>
<title>My Local Agent</title>
<style>
  body { font-family: -apple-system, sans-serif; max-width: 720px; margin: 20px auto; padding: 0 16px; background: #f5f5f7; }
  h1 { font-size: 18px; color: #333; }
  #log { background: #fff; border-radius: 10px; padding: 12px; height: 480px; overflow-y: auto;
         border: 1px solid #ddd; }
  .msg { margin: 8px 0; padding: 10px 14px; border-radius: 12px; max-width: 85%; white-space: pre-wrap; }
  .user { background: #0a84ff; color: white; margin-left: auto; }
  .bot  { background: #e5e5ea; color: #111; }
  .sys  { background: #fff3cd; color: #663; font-size: 12px; font-style: italic; }
  .row  { display: flex; }
  form  { display: flex; gap: 8px; margin-top: 12px; }
  input[type=text] { flex: 1; padding: 10px; border-radius: 8px; border: 1px solid #ccc; font-size: 14px; }
  button { padding: 10px 16px; border-radius: 8px; border: none; background: #0a84ff; color: white; cursor: pointer; }
  button.secondary { background: #8e8e93; }
  .uploadbar { margin-top: 8px; font-size: 12px; color: #555; }
</style>
</head>
<body>
  <h1>Local Agent — {{ model }}</h1>
  <div id="log"></div>
  <form id="f">
    <input id="q" type="text" placeholder="Play a game?  |  Read a PDF?" autocomplete="off" autofocus />
    <button type="submit">Send</button>
  </form>
  <div class="uploadbar">
    <input type="file" id="file" accept="application/pdf" />
    <button type="button" class="secondary" onclick="upload()">Upload PDF</button>
    <span id="upstatus"></span>
  </div>

<script>
const log = document.getElementById('log');
function add(cls, text) {
  const row = document.createElement('div'); row.className = 'row';
  const d = document.createElement('div'); d.className = 'msg ' + cls; d.textContent = text;
  if (cls === 'user') row.style.justifyContent = 'flex-end';
  row.appendChild(d); log.appendChild(row); log.scrollTop = log.scrollHeight;
}

document.getElementById('f').onsubmit = async (e) => {
  e.preventDefault();
  const q = document.getElementById('q').value.trim();
  if (!q) return;
  add('user', q);
  document.getElementById('q').value = '';
  add('sys', 'thinking…');
  const r = await fetch('/chat', {method:'POST', headers:{'Content-Type':'application/json'},
                                   body: JSON.stringify({query: q})});
  const j = await r.json();
  log.removeChild(log.lastChild);
  add('bot', j.answer || j.error || '(no response)');
};

async function upload() {
  const f = document.getElementById('file').files[0];
  if (!f) { document.getElementById('upstatus').textContent = 'pick a file first'; return; }
  const fd = new FormData(); fd.append('file', f);
  document.getElementById('upstatus').textContent = 'uploading…';
  const r = await fetch('/upload', {method:'POST', body: fd});
  const j = await r.json();
  if (j.path) {
    document.getElementById('upstatus').textContent = 'saved to ' + j.path;
    document.getElementById('q').value = 'reading pdf at ' + j.path;
    document.getElementById('q').focus();
  } else {
    document.getElementById('upstatus').textContent = j.error || 'upload failed';
  }
}
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(PAGE, model=OLLAMA_MODEL)


@app.route("/chat", methods=["POST"])
def chat():
    query = (request.json or {}).get("query", "").strip()
    if not query:
        return jsonify({"error": "empty query"}), 400
    print(f"\n>>> USER: {query}")
    try:
        answer = run_agent(query, verbose=True)
    except Exception as e:
        print(f"!!! ERROR: {e}")
        return jsonify({"error": str(e)}), 500
    return jsonify({"answer": answer or "(agent returned no answer)"})


@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    if not f or not f.filename.lower().endswith(".pdf"):
        return jsonify({"error": "need a .pdf file"}), 400
    dest = os.path.join(UPLOAD_DIR, f.filename)
    f.save(dest)
    print(f">>> PDF uploaded: {dest}")
    return jsonify({"path": dest})


if __name__ == "__main__":
    if not _check_ollama():
        raise SystemExit(1)
    print(f"\nChat UI on http://127.0.0.1:8000  (model: {OLLAMA_MODEL})\n")
    app.run(host="127.0.0.1", port=8000, debug=False)
