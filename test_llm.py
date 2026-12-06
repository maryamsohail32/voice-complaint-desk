"""LLM wala rasta test karne ki chhoti si file.

Ye file Groq ki official library (SDK) se wohi call karti hai jo
ticket.py karta hai, lekin error ko chhupati nahi: jo asal jawab ya
error hai, wo screen par dikha deti hai.

Chalana: python test_llm.py
"""
import os

from dotenv import load_dotenv

load_dotenv()
key = os.environ.get("GROQ_API_KEY")
print("Key mili:", bool(key))

try:
    from groq import Groq

    client = Groq(api_key=key)
    chat = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user",
                   "content": "Reply with ONLY this JSON: {\"test\": \"ok\"}"}],
        temperature=0,
        response_format={"type": "json_object"},
    )
    print("Jawab aya:", chat.choices[0].message.content)
except Exception as e:
    print("Error:", type(e).__name__)
    print(e)
