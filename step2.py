"""Step 2: send one message to a model and print the reply."""

import json
import urllib.request

# 1. What you send
body = {
    "model": "llama3.2",
    "messages": [
        # system = standing instructions, user = the actual input
        {"role": "system", "content": "You answer in one short sentence."},
        {"role": "user", "content": "suggest a name for a pet"},
    ],
    "stream": False,  # give me the whole reply at once
    "options": {"temperature": 1.5},  # 0 = most repeatable
}

# 2. Send it to Ollama, which is running on this laptop
request = urllib.request.Request(
    "http://localhost:11434/api/chat",
    data=json.dumps(body).encode(),  # dictionary -> JSON -> bytes
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(request) as response:
    reply = json.load(response)  # JSON -> dictionary

# 3. Read what came back
print(reply["message"]["content"])
