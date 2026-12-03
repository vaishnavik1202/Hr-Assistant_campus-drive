"""Step 2 check: does your free model key work? Run: python check_model.py

Reads the same settings as solution.py:
  MODEL_API_KEY   your key (required)
  MODEL_ENDPOINT  default: Groq   https://api.groq.com/openai/v1/chat/completions
  MODEL_NAME      default: Groq   openai/gpt-oss-120b
  JSON_MODE       default: 1      set to 0 if the provider rejects response_format
"""

import json
import os
import urllib.error
import urllib.request

URL = os.getenv("MODEL_ENDPOINT", "https://api.groq.com/openai/v1/chat/completions")
MODEL = os.getenv("MODEL_NAME", "openai/gpt-oss-120b")
KEY = os.getenv("MODEL_API_KEY", "")
JSON_MODE = os.getenv("JSON_MODE", "1") == "1"

if not KEY:
    raise SystemExit("MODEL_API_KEY is not set. See Step 2 of the guide.")
print(f"Endpoint: {URL}\nModel:    {MODEL}\nKey:      {KEY[:4]}... (length {len(KEY)})")

payload = {
    "model": MODEL,
    "temperature": 0,
    "messages": [
        {"role": "system", "content": 'Reply with JSON only: {"status": "model is working"}'},
        {"role": "user", "content": "Check."},
    ],
}
if JSON_MODE:
    payload["response_format"] = {"type": "json_object"}

req = urllib.request.Request(
    URL, data=json.dumps(payload).encode(),
    headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
             "User-Agent": "hr-assistant/1.0"},
)
try:
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        print(f"HTTP {resp.status}, Content-Type: {resp.headers.get('Content-Type')}")
except urllib.error.HTTPError as e:
    print(f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}")
    raise SystemExit(
        "401 = wrong key. 404 = wrong endpoint or model name. 429 = free limit reached, wait. "
        "400 mentioning response_format = set JSON_MODE=0 and try again."
    )
except urllib.error.URLError as e:
    raise SystemExit(f"Could not connect: {e.reason}")

try:
    content = json.loads(raw)["choices"][0]["message"]["content"]
    print("Model replied:", content)
except (json.JSONDecodeError, KeyError, IndexError):
    print("The reply was not the expected JSON. First 500 characters:")
    print(raw[:500] or "(empty reply)")
