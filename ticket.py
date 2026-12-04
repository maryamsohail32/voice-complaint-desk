"""Transcript se structured complaint ticket banana.

Do tareeqay hain:

1. LLM structured output (Day 24): Groq chat completions se JSON
   nikalta hai. Key .env mein hoti hai, code mein kabhi nahi.
2. Rules wala fallback: keyword matching se category aur priority
   chun'ta hai. Ye BINA key ke chalta hai, taake demo kabhi API par
   rukay hi na.

Ticket ke fields: Name, Phone, Area, Category, Issue, Priority.
"""

import json
import os
import re
import urllib.request

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-20b"

CATEGORIES = ["Bijli", "Pani", "Gas", "Safai", "Sadak", "Other"]

PROMPT = """You read one Urdu complaint message (voice note transcript).
Answer with ONLY one JSON object, no other text:
{"name": "caller name or null", "phone": "phone number or null", "area": "area or mohalla name or null", "category": "Bijli|Pani|Gas|Safai|Sadak|Other", "issue": "one short line summary in Roman Urdu or English", "priority": "Low|Medium|High"}
Category guide: Bijli = electricity, Pani = water, Gas = gas,
Safai = garbage/sewerage/cleaning, Sadak = road/street, Other = anything else.
Priority is High when there is danger, many days of problem, or urgent words.
Message: """


def ticket_from_llm(text):
    """Groq se JSON ticket, ya None agar key na ho ya call fail ho."""
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        return None
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": PROMPT + text}],
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }).encode()
    req = urllib.request.Request(
        GROQ_URL, data=body,
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.load(resp)
        content = data["choices"][0]["message"]["content"]
        raw = json.loads(content)
    except Exception:
        return None
    ticket = _clean(raw)
    return ticket


def _clean(raw):
    """LLM ke JSON ko ticket fields mein saaf karna, ghalat value par fallback."""
    if not isinstance(raw, dict):
        return None
    category = str(raw.get("category") or "Other").strip().title()
    if category not in CATEGORIES:
        category = "Other"
    priority = str(raw.get("priority") or "Medium").strip().title()
    if priority not in ("Low", "Medium", "High"):
        priority = "Medium"
    return {
        "Name": (raw.get("name") or ""),
        "Phone": (raw.get("phone") or ""),
        "Area": (raw.get("area") or ""),
        "Category": category,
        "Issue": (raw.get("issue") or ""),
        "Priority": priority,
    }


# ---------------- Rules wala fallback (bina key ke chalta hai) ----------------

CATEGORY_WORDS = {
    "Bijli": ["بجلی", "لوڈ شیڈنگ", "لوڈشیڈنگ", "میٹر", "وولٹیج", "کھمبا",
              "ٹرانسفارمر", "کرنٹ", "تار", "bijli", "light"],
    "Pani": ["پانی", "نل", "نلکا", "پائپ", "ٹینکر", "بورنگ", "لائن میں پانی",
             "pani", "water"],
    "Gas": ["گیس", "چولہا", "سلنڈر", "gas"],
    "Safai": ["صفائی", "کوڑا", "کچرا", "گٹر", "سیوریج", "نالہ", "گندگی",
              "safai", "garbage"],
    "Sadak": ["سڑک", "گڑھا", "کھڈا", "کھڈے", "روڈ", "فٹ پاتھ", "sadak", "road"],
}

HIGH_WORDS = ["خطرہ", "آگ", "کرنٹ", "زخمی", "بیمار", "اسپتال", "پھٹ",
              "دھماکہ", "فوراً", "فوری", "جلدی", "بہت پریشان", "خطرناک"]
LOW_WORDS = ["چھوٹا", "معمولی", "آہستہ", "kabhi kabhi", "کبھی کبھی"]

KNOWN_AREAS = [
    "گلشن اقبال", "نارتھ ناظم آباد", "ناظم آباد", "کورنگی", "ملیر",
    "صدر", "کلفٹن", "اورنگی ٹاؤن", "گلستان جوہر", "لیاقت آباد",
    "نارتھ کراچی", "شاہ فیصل", "لائنز ایریا", "ڈیفنس", "بحریہ ٹاؤن",
]

URDU_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")


def _find_phone(text):
    """Bolay gaye number ko dhundna (Urdu ya English digits dono)."""
    plain = text.translate(URDU_DIGITS)
    plain = re.sub(r"[\s\-]", "", plain)
    m = re.search(r"(03\d{9})", plain)
    if m:
        return m.group(1)
    m = re.search(r"(3\d{9})", plain)
    if m:
        return "0" + m.group(1)
    return ""


def _find_name(text):
    # "میرا نام احمد رضا ہے" / "میرا نام فاطمہ بی بی ہے" (1-3 alfaz ka naam)
    m = re.search(r"میرا نام\s+([^\s،۔]+(?:\s+[^\s،۔]+){0,2}?)\s*(?:ہے|بول)", text)
    if m:
        return m.group(1).strip()
    # "میں بلال احمد ہوں" (jumlay ki shuruaat mein)
    m = re.search(r"^\s*میں\s+([^\s،۔]+(?:\s+[^\s،۔]+){0,1}?)\s+ہوں", text)
    if m:
        return m.group(1).strip()
    # "میں اسامہ خان بول رہا ہوں" (lekin "گلشن سے بول رہا ہوں" area hai, naam nahi)
    m = re.search(r"میں\s+([^\s،۔]+(?:\s+[^\s،۔]+){0,2}?)\s+بول", text)
    if m and "سے" not in m.group(1):
        return m.group(1).strip()
    m = re.search(r"(?:mera naam|my name is)\s+([A-Za-z ]+?)(?:\s+hai|\s+bol|\.|,|$)",
                  text, re.IGNORECASE)
    if m:
        return m.group(1).strip().title()
    return ""


def _find_area(text):
    m = re.search(r"علاقہ\s+([^\s،۔]+(?:\s+[^\s،۔]+)?)", text)
    if m:
        return m.group(1).strip()
    for area in KNOWN_AREAS:
        if area in text:
            return area
    return ""


def _find_category(text):
    low = text.lower()
    best, best_hits = "Other", 0
    for category, words in CATEGORY_WORDS.items():
        # Sirf maujoodgi nahi, tadaad bhi: jo lafz zyada baar aaya, wahi masla hai
        hits = sum(text.count(w) + low.count(w) for w in words)
        if hits > best_hits:
            best, best_hits = category, hits
    return best


def _find_priority(text):
    if any(w in text for w in HIGH_WORDS):
        return "High"
    if any(w in text for w in LOW_WORDS):
        return "Low"
    return "Medium"


def _short_issue(text):
    """Pehla jumla hi issue ka khulasa hai, lamba ho to kaat do."""
    first = re.split(r"[۔\n]", text.strip())[0].strip()
    if len(first) > 110:
        first = first[:110].rsplit(" ", 1)[0] + "..."
    return first


def ticket_from_rules(text):
    """Keyword rules se ticket. Hamesha chalta hai, key nahi chahiye."""
    text = (text or "").strip()
    return {
        "Name": _find_name(text),
        "Phone": _find_phone(text),
        "Area": _find_area(text),
        "Category": _find_category(text),
        "Issue": _short_issue(text),
        "Priority": _find_priority(text),
    }


def make_ticket(text):
    """Pehle LLM try karo (key ho to), warna rules wala ticket.

    Returns (ticket_dict, method) jahan method 'LLM' ya 'Rules' hai.
    """
    ticket = ticket_from_llm(text)
    if ticket is not None:
        return ticket, "LLM"
    return ticket_from_rules(text), "Rules"


if __name__ == "__main__":
    demo = ("السلام علیکم، میرا نام احمد رضا ہے، میں گلشن اقبال سے بول رہا ہوں۔ "
            "ہمارے علاقے میں ٹرانسفارمر سے چنگاریاں نکل رہی ہیں، بہت خطرہ ہے، "
            "جلدی ٹیم بھیجیں۔ میرا نمبر 0321-4567890 ہے۔")
    t, method = make_ticket(demo)
    print("Method:", method)
    for k, v in t.items():
        print(f"{k}: {v}")
