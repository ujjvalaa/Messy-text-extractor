"""A web page for the chat in tool_chat.py.

Run:   py app.py      then open http://localhost:8000
Stop:  Ctrl+C
"""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import tool_chat

os.chdir(Path(__file__).parent)  # so customers.csv is found from anywhere

# Note which tools were used, so the page can show them under each answer.
tools_used = []


def record(function):
    def wrapper(*args):
        result = function(*args)
        tools_used.append(f"{function.__name__}{args} -> {result}")
        return result

    return wrapper


for name in ("count_customers", "count_by_payment"):
    if hasattr(tool_chat, name):
        setattr(tool_chat, name, record(getattr(tool_chat, name)))

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Customer chat</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 640px; margin: 2rem auto; padding: 0 1rem; }
  .you { font-weight: 600; margin-top: 1.5rem; }
  .bot { margin: .5rem 0; white-space: pre-wrap; }
  .tool { color: #666; font: 12px monospace; }
  form { display: flex; gap: .5rem; margin-top: 1.5rem; }
  input { flex: 1; padding: .6rem; font-size: 1rem; }
  button { padding: .6rem 1rem; }
</style>
</head>
<body>
<h1>Customer chat</h1>
<p>Ask about the customer file.</p>
<div id="log"></div>
<form id="form">
  <input id="question" placeholder="How many DSL customers?" autocomplete="off" required>
  <button id="send">Ask</button>
</form>
<script>
const log = document.getElementById("log");
const input = document.getElementById("question");
const button = document.getElementById("send");

function add(kind, text) {
  const line = document.createElement("div");
  line.className = kind;
  line.textContent = text;
  log.appendChild(line);
  return line;
}

document.getElementById("form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value;
  input.value = "";
  button.disabled = true;
  add("you", question);
  const waiting = add("bot", "Thinking...");
  try {
    const response = await fetch("/ask", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question}),
    });
    const data = await response.json();
    waiting.textContent = data.answer;
    
  } catch (error) {
    waiting.textContent = "Could not reach the app. Is it still running?";
  }
  button.disabled = false;
  input.focus();
});
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def send(self, content_type, text):
        data = text.encode()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # the browser asks for the page
        if self.path != "/":
            return self.send_error(404)
        self.send("text/html; charset=utf-8", PAGE)

    def do_POST(self):  # the page sends a question
        # only accept JSON, so other websites can't quietly post to this app
        if self.path != "/ask" or self.headers.get("Content-Type") != "application/json":
            return self.send_error(404)
        body = self.rfile.read(int(self.headers["Content-Length"]))
        tools_used.clear()
        try:
            answer = tool_chat.answer(json.loads(body)["question"])
        except Exception as error:  # e.g. Ollama is not running
            answer = f"Something went wrong: {error}"
        self.send("application/json", json.dumps({"answer": answer, "tools": tools_used}))


if __name__ == "__main__":
    print("Open http://localhost:8000  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
