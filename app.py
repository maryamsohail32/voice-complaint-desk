"""Voice Complaint Desk - Streamlit app.

Urdu voice note do (live record ya upload): Whisper usay text mein
badalta hai, phir structured ticket banta hai, aur saare tickets
category ke hisab se alag alag tables mein jama hote hain.

Design ke faislay (kyun aisa banaya):
- Do zubanen (Roman Urdu/English aur Urdu): sidebar ke toggle se
  poori app ki zuban badal jati hai, taake har parhne wala apni
  zuban mein istemal kar sake.
- Live recording + upload dono: demo mein mic se bolna sab se
  asaan saboot hai ke system asal awaz par chalta hai.
- Ticket KHUD banta hai: transcript ate hi ticket ban kar table
  mein aa jata hai, koi paste ya extra click nahi. Haath se likhna
  sirf ek extra option hai.
- Category cards (icon + rang + ginti): pehli nazar mein hi pata
  chale kis type ke kitne masle hain. Tasaveer ki jagah icon cards
  is liye ke demo mein internet ki tasaveer toot sakti hain, ye
  design offline bhi bilkul waisa hi dikhta hai.
- Tickets tickets.csv mein save hote hain: app band karke dobara
  kholo to purane tickets table mein wapas aa jate hain, sirf
  download par nahi rehte.
- Har category ki alag table (tab): bijli wale masle ek jagah,
  pani wale ek jagah, aur Other (jo kisi category mein na aye)
  bilkul alag, taake desk par kaam karne wale ko dhundna na pare.
- Bina GROQ_API_KEY ke bhi demo chalta hai: sample transcripts par
  rules wala fallback chal kar tickets bana deta hai.
"""

import os
import tempfile
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from make_samples import load_transcripts
from ticket import make_ticket, ticket_from_rules

load_dotenv()

TABLE_COLUMNS = ["Ticket ID", "Time", "Name", "Phone", "Area",
                 "Category", "Issue", "Priority", "Method"]
CATEGORIES = ["Bijli", "Pani", "Gas", "Safai", "Sadak", "Other"]
CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tickets.csv")

# ---------------- Zuban (language) ----------------
# Poori app ke jumlay ek hi jagah: toggle sirf ye dictionary badalta hai.
TEXT = {
    "roman": {
        "title": "🎙️ Voice Complaint Desk",
        "tagline": ("Urdu voice note do, ye desk usay sun kar saaf complaint ticket "
                    "bana deta hai: kis ka masla hai, kis type ka hai, aur kitna urgent hai."),
        "lang_label": "App ki zuban chuno",
        "key_ok": "GROQ_API_KEY mili hai: Whisper + LLM mode chalega.",
        "key_no": "GROQ_API_KEY nahi hai: demo/fallback mode (rules wala ticket).",
        "sec_voice": "1. Voice note do",
        "record": "Yahin live record karo (mic se bolo)",
        "upload": "Ya voice note upload karo (mp3, wav, m4a, ogg)",
        "no_key_voice": ("Voice note sunne ke liye GROQ_API_KEY chahiye jo abhi .env mein "
                         "nahi hai. Neeche sample demo se poora flow dekh sakte ho."),
        "spinner": "Whisper voice note sun raha hai...",
        "transcript_ready": "Transcript tayyar hai:",
        "transcribe_error": "Transcription mein masla: ",
        "sec_ticket": "2. Ticket (khud banta hai)",
        "manual_label": "Ya khud transcript likho/paste karo (voice note se ticket khud ban jata hai)",
        "cards_title": "Categories ek nazar mein",
        "make_btn": "Ticket banao",
        "made": "Ticket ban gaya ({method} tareeqay se).",
        "sec_demo": "3. Sample demo",
        "demo_btn": "Sample transcripts se demo chalao",
        "demo_done": "10 sample transcripts ke tickets table mein aa gaye.",
        "sec_tickets": "Complaint tickets",
        "empty": "Abhi koi ticket nahi. Voice note do, transcript likho, ya sample demo chalao.",
        "m_total": "Kul tickets",
        "m_high": "High priority",
        "m_cat": "Categories",
        "m_llm": "LLM se bane",
        "chart": "Har category ke tickets",
        "tab_all": "Sab tickets",
        "tab_other": "Other (Unknown)",
        "in_tab": "is category mein {n} ticket(s) hain.",
        "download": "tickets.csv download karo",
        "record_hint": "Record dabao, Urdu mein apni complaint bolo, phir stop karo.",
    },
    "urdu": {
        "title": "🎙️ وائس کمپلینٹ ڈیسک",
        "tagline": ("اردو وائس نوٹ دیں، یہ ڈیسک اسے سن کر صاف کمپلینٹ ٹکٹ بنا دیتا ہے: "
                    "کس کا مسئلہ ہے، کس قسم کا ہے، اور کتنا ضروری ہے۔"),
        "lang_label": "ایپ کی زبان چنیں",
        "key_ok": "GROQ_API_KEY مل گئی ہے: وسپر اور LLM موڈ چلے گا۔",
        "key_no": "GROQ_API_KEY نہیں ہے: ڈیمو/فال بیک موڈ (رولز والا ٹکٹ)۔",
        "sec_voice": "1. وائس نوٹ دیں",
        "record": "یہیں لائیو ریکارڈ کریں (مائیک سے بولیں)",
        "upload": "یا وائس نوٹ اپلوڈ کریں (mp3, wav, m4a, ogg)",
        "no_key_voice": ("وائس نوٹ سننے کے لیے GROQ_API_KEY چاہیے جو ابھی .env میں نہیں ہے۔ "
                         "نیچے نمونہ ڈیمو سے پورا طریقہ دیکھ سکتے ہیں۔"),
        "spinner": "وسپر وائس نوٹ سن رہا ہے...",
        "transcript_ready": "ٹرانسکرپٹ تیار ہے:",
        "transcribe_error": "ٹرانسکرپشن میں مسئلہ: ",
        "sec_ticket": "2. ٹکٹ (خود بنتا ہے)",
        "manual_label": "یا خود ٹرانسکرپٹ لکھیں/پیسٹ کریں (وائس نوٹ سے ٹکٹ خود بن جاتا ہے)",
        "cards_title": "کیٹیگریز ایک نظر میں",
        "make_btn": "ٹکٹ بنائیں",
        "made": "ٹکٹ بن گیا ({method} طریقے سے)۔",
        "sec_demo": "3. نمونہ ڈیمو",
        "demo_btn": "نمونہ ٹرانسکرپٹس سے ڈیمو چلائیں",
        "demo_done": "10 نمونہ ٹرانسکرپٹس کے ٹکٹس ٹیبل میں آ گئے۔",
        "sec_tickets": "کمپلینٹ ٹکٹس",
        "empty": "ابھی کوئی ٹکٹ نہیں۔ وائس نوٹ دیں، ٹرانسکرپٹ لکھیں، یا نمونہ ڈیمو چلائیں۔",
        "m_total": "کل ٹکٹس",
        "m_high": "ہائی پرائیورٹی",
        "m_cat": "کیٹیگریز",
        "m_llm": "LLM سے بنے",
        "chart": "ہر کیٹیگری کے ٹکٹس",
        "tab_all": "تمام ٹکٹس",
        "tab_other": "Other (نامعلوم)",
        "in_tab": "اس کیٹیگری میں {n} ٹکٹ ہیں۔",
        "download": "tickets.csv ڈاؤن لوڈ کریں",
        "record_hint": "ریکارڈ دبائیں، اردو میں اپنی شکایت بولیں، پھر اسٹاپ کریں۔",
    },
}

st.set_page_config(page_title="Voice Complaint Desk", page_icon="🎙️", layout="wide")

with st.sidebar:
    lang_choice = st.radio(
        "Language / زبان",
        ["Roman Urdu / English", "اردو (Urdu)"],
    )
    lang = "urdu" if lang_choice.startswith("اردو") else "roman"
    st.caption(TEXT[lang]["lang_label"])
T = TEXT[lang]

st.markdown(
    """
    <style>
    .vcd-banner {
        background: linear-gradient(90deg, #1d4ed8, #7c3aed, #db2777);
        padding: 22px 26px; border-radius: 14px; margin-bottom: 10px;
    }
    .vcd-banner h1 { color: #ffffff; margin: 0; font-size: 2.0rem; }
    .vcd-banner p { color: #e0e7ff; margin: 6px 0 0 0; }
    .vcd-card {
        border-radius: 12px; padding: 14px 10px; text-align: center;
        background: rgba(128, 128, 128, 0.10);
        border-top: 5px solid #888;
    }
    .vcd-card .icon { font-size: 1.9rem; }
    .vcd-card .name { font-weight: 700; margin-top: 2px; }
    .vcd-card .count { font-size: 1.35rem; font-weight: 800; }
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="vcd-banner"><h1>{T["title"]}</h1><p>{T["tagline"]}</p></div>',
    unsafe_allow_html=True,
)

# ---------------- Tickets: CSV se load / save ----------------
def load_tickets():
    """Purane tickets tickets.csv se wapas lana (app band hone par zaya nahi hote)."""
    if os.path.exists(CSV_PATH):
        try:
            df = pd.read_csv(CSV_PATH, dtype=str, encoding="utf-8-sig").fillna("")
            for col in TABLE_COLUMNS:
                if col not in df.columns:
                    df[col] = ""
            return df[TABLE_COLUMNS]
        except Exception:
            pass
    return pd.DataFrame(columns=TABLE_COLUMNS)


def save_tickets():
    st.session_state.tickets.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")


if "tickets" not in st.session_state:
    st.session_state.tickets = load_tickets()
if "transcript" not in st.session_state:
    st.session_state.transcript = ""
if "audio_sig" not in st.session_state:
    st.session_state.audio_sig = None


def add_ticket(ticket, method):
    """Ek ticket table mein jodna aur CSV mein save karna."""
    row = {
        "Ticket ID": f"CMP-{len(st.session_state.tickets) + 1:03d}",
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        **ticket,
        "Method": method,
    }
    st.session_state.tickets = pd.concat(
        [st.session_state.tickets, pd.DataFrame([row])], ignore_index=True
    )
    save_tickets()


has_key = bool(os.environ.get("GROQ_API_KEY"))
st.caption(T["key_ok"] if has_key else T["key_no"])

# ---------- 1. Voice: live record ya upload ----------
st.subheader(T["sec_voice"])
col_rec, col_up = st.columns(2)
audio_bytes, audio_suffix, audio_name = None, ".wav", "recorded"
with col_rec:
    if hasattr(st, "audio_input"):
        recorded = st.audio_input(T["record"])
        st.caption(T["record_hint"])
        if recorded is not None:
            audio_bytes = recorded.getvalue()
            audio_suffix = ".wav"
            audio_name = f"record-{len(audio_bytes)}"
    else:
        st.info("Live recording ke liye naya Streamlit chahiye: pip install -U streamlit")
with col_up:
    uploaded = st.file_uploader(T["upload"], type=["mp3", "wav", "m4a", "ogg"])
    if uploaded is not None:
        audio_bytes = uploaded.read()
        audio_suffix = os.path.splitext(uploaded.name)[1] or ".mp3"
        audio_name = uploaded.name

if audio_bytes:
    sig = (audio_name, len(audio_bytes))
    if sig != st.session_state.audio_sig:
        st.session_state.audio_sig = sig
        if not has_key:
            st.warning(T["no_key_voice"])
        else:
            with tempfile.NamedTemporaryFile(delete=False, suffix=audio_suffix) as tmp:
                tmp.write(audio_bytes)
                tmp_path = tmp.name
            try:
                from transcribe import transcribe

                with st.spinner(T["spinner"]):
                    st.session_state.transcript = transcribe(tmp_path)
                # Ticket KHUD banao: paste ya click ka intezaar nahi.
                ticket, method = make_ticket(st.session_state.transcript)
                add_ticket(ticket, method)
                st.session_state["manual_text"] = st.session_state.transcript
                st.session_state["last_method"] = method
            except Exception as e:
                st.error(f"{T['transcribe_error']}{e}")
            finally:
                os.unlink(tmp_path)
    if st.session_state.transcript:
        st.success(T["transcript_ready"])
        st.write(st.session_state.transcript)
        if st.session_state.get("last_method"):
            st.success(T["made"].format(method=st.session_state["last_method"]))

# ---------- 2. Transcript se ticket ----------
st.subheader(T["sec_ticket"])
manual = st.text_area(
    T["manual_label"], value=st.session_state.transcript, height=110, key="manual_text"
)
if st.button(T["make_btn"]) and manual.strip():
    ticket, method = make_ticket(manual.strip())
    add_ticket(ticket, method)
    st.success(T["made"].format(method=method))

# ---------- 3. Sample demo (bina key ke) ----------
st.subheader(T["sec_demo"])
if st.button(T["demo_btn"]):
    st.session_state.tickets = pd.DataFrame(columns=TABLE_COLUMNS)
    for text in load_transcripts():
        add_ticket(ticket_from_rules(text), "Rules")
    st.success(T["demo_done"])

# ---------- Tickets: stats, chart, category tables ----------
st.subheader(T["sec_tickets"])
tickets = st.session_state.tickets
if tickets.empty:
    st.info(T["empty"])
else:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric(T["m_total"], len(tickets))
    m2.metric(T["m_high"], int((tickets["Priority"] == "High").sum()))
    m3.metric(T["m_cat"], int(tickets["Category"].nunique()))
    m4.metric(T["m_llm"], int((tickets["Method"] == "LLM").sum()))

    counts = tickets["Category"].value_counts().reindex(CATEGORIES).fillna(0).astype(int)
    st.caption(T["cards_title"])
    CAT_STYLE = {
        "Bijli": ("⚡", "#f59e0b"),
        "Pani": ("💧", "#3b82f6"),
        "Gas": ("🔥", "#ef4444"),
        "Safai": ("🧹", "#22c55e"),
        "Sadak": ("🛣️", "#a855f7"),
        "Other": ("❓", "#6b7280"),
    }
    card_cols = st.columns(len(CATEGORIES))
    for col, cat in zip(card_cols, CATEGORIES):
        icon, color = CAT_STYLE[cat]
        with col:
            st.markdown(
                f'<div class="vcd-card" style="border-top-color: {color}">'
                f'<div class="icon">{icon}</div>'
                f'<div class="name">{cat}</div>'
                f'<div class="count">{int(counts[cat])}</div></div>',
                unsafe_allow_html=True,
            )

    st.caption(T["chart"])
    st.bar_chart(counts)

    def styled(df):
        def color_priority(v):
            if v == "High":
                return "background-color: rgba(255, 75, 75, 0.30); font-weight: bold"
            if v == "Medium":
                return "background-color: rgba(255, 193, 7, 0.25)"
            if v == "Low":
                return "background-color: rgba(76, 175, 80, 0.25)"
            return ""
        return df.style.map(color_priority, subset=["Priority"])

    tab_names = [T["tab_all"]] + CATEGORIES[:-1] + [T["tab_other"]]
    tabs = st.tabs(tab_names)
    with tabs[0]:
        st.dataframe(styled(tickets), width="stretch", hide_index=True)
    for i, cat in enumerate(CATEGORIES, start=1):
        with tabs[i]:
            part = tickets[tickets["Category"] == cat]
            st.caption(T["in_tab"].format(n=len(part)))
            if not part.empty:
                st.dataframe(styled(part), width="stretch", hide_index=True)

    st.download_button(
        T["download"],
        tickets.to_csv(index=False).encode("utf-8-sig"),
        "tickets.csv", "text/csv",
    )
