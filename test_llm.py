"""LLM wala rasta test karne ki chhoti si file.

Ye file sirf ye dekhne ke liye hai ke Groq ke LLM se jawab ata hai ya
nahi, aur agar nahi ata to asal error kya hai (ticket.py error ko
chhupa deta hai, ye nahi chhupati).

Chalana: python test_llm.py
"""
import json
import os
import urllib.error
import urllib.request

from dotenv import load_dotenv

load_dotenv()
key = os.environ.get("GROQ_API_KEY")
print("Key mili:", bool(key))

body = json.dumps({
    "model": "openai/gpt-oss-20b",
    "messages": [{"role": "user",
                  "content": "Reply with ONLY this JSON: {\"test\": \"ok\"}"}],
    "temperature": 0,
    "response_format": {"type": "json_object"},
}).encode()

req = urllib.request.Request(
    "https://api.groq.com/openai/v1/chat/completions",
    data=body,
    headers={"Authorization": f"Bearer {key}",
             "Content-Type": "application/json"},
)

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    print("Jawab aya:", data["choices"][0]["message"]["content"])
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code)
    print(e.read().decode()[:500])
except Exception as e:
    print("Error:", type(e).__name__, e)
