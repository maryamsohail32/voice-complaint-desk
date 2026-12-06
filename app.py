"""Voice Complaint Desk - Streamlit app.

Urdu voice note do (live record ya upload): Whisper usay text mein
badalta hai, ticket KHUD ban kar table mein aa jata hai, aur saare
tickets category ke hisab se alag alag tables mein jama hote hain.

Design ke faislay (kyun aisa banaya):
- Asal product jaisa chehra: Streamlit ki default pehchan (upar
  wala menu, "Made with Streamlit" footer) chhupayi gayi hai,
  apna theme (.streamlit/config.toml), hero tasveer aur har
  category ki apni bani hui tasveer (images/ folder mein, app ke
  sath rehti hai, internet se nahi ati, is liye demo mein kabhi
  tootti nahi).
- Do zubanen (Roman Urdu/English aur Urdu): sidebar ke toggle se
  poori app ki zuban badal jati hai.
- Live recording + upload dono: demo mein mic se bolna sab se
  asaan saboot hai ke system asal awaz par chalta hai.
- Ticket KHUD banta hai: transcript ate hi ticket ban jata hai,
  koi paste ya extra click nahi.
- Tickets tickets.csv mein save hote hain: app dobara kholo to
  purane tickets wapas aa jate hain, sirf download par nahi rehte.
- Har category ki alag table (tab), Other (Unknown) bilkul alag.
- Bina GROQ_API_KEY ke bhi demo chalta hai: rules wala fallback.
"""

import html
import os
import tempfile
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from make_samples import load_transcripts
from ticket import make_ticket, ticket_from_rules

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "images")
TABLE_COLUMNS = ["Ticket ID", "Time", "Name", "Phone", "Area",
                 "Category", "Issue", "Priority", "Status", "Method"]
STATUSES = ["Pending", "In Progress", "Resolved"]
CATEGORIES = ["Bijli", "Pani", "Gas", "Safai", "Sadak", "Other"]
CAT_IMAGES = {
    "Bijli": "cat_bijli.png", "Pani": "cat_pani.png", "Gas": "cat_gas.png",
    "Safai": "cat_safai.png", "Sadak": "cat_sadak.png", "Other": "cat_other.png",
}
CAT_EMOJI = {"Bijli": "⚡", "Pani": "💧", "Gas": "🔥",
             "Safai": "🧹", "Sadak": "🛣️", "Other": "❓"}
CSV_PATH = os.path.join(BASE_DIR, "tickets.csv")

# ---------------- Zuban (language) ----------------
TEXT = {
    "roman": {
        "title": "Voice Complaint Desk",
        "tagline": ("Urdu voice note do, ye desk usay sun kar saaf complaint ticket "
                    "bana deta hai: kis ka masla hai, kis type ka hai, aur kitna urgent hai."),
        "lang_label": "App ki zuban",
        "key_ok": "🟢 Live mode: Whisper + LLM chalega",
        "key_no": "🟡 Demo mode: rules wala fallback chalega",
        "how_title": "Ye kaise kaam karta hai",
        "how_steps": ["1. Awaz do: record ya upload",
                      "2. Whisper Urdu text banata hai",
                      "3. LLM ticket banata hai (fail ho to rules)"],
        "sec_new": "Nayi complaint",
        "record": "Yahin live record karo (mic se bolo)",
        "upload": "Ya voice note upload karo (mp3, wav, m4a, ogg)",
        "no_key_voice": ("Voice note sunne ke liye GROQ_API_KEY chahiye jo abhi .env mein "
                         "nahi hai. Neeche sample demo se poora flow dekh sakte ho."),
        "spinner": "Whisper voice note sun raha hai...",
        "transcript_ready": "Transcript tayyar hai:",
        "transcribe_error": "Transcription mein masla: ",
        "made": "Ticket ban gaya ({method} tareeqay se) aur neeche table mein aa gaya hai.",
        "manual_exp": "Haath se transcript likhna hai?",
        "manual_label": "Transcript likho/paste karo",
        "make_btn": "Ticket banao",
        "demo_btn": "Sample demo chalao (10 tickets)",
        "demo_done": "10 sample transcripts ke tickets table mein aa gaye.",
        "sec_tickets": "Complaint tickets",
        "latest": "Taza tareen ticket",
        "search_label": "Ticket dhundo (naam, ilaqa ya masla likho)",
        "filter_priority": "Priority se chhanto",
        "status_hint": "Status badal sakte ho: ticket par kaam shuru ho to In Progress, hal ho jaye to Resolved.",
        "footer": "Voice Complaint Desk · Maryam Sohail Ahmed · Python for AI, Ashri Tech (NASTP)",
        "empty": "Abhi koi ticket nahi. Voice note do, ya sample demo chalao.",
        "m_total": "Kul tickets",
        "m_high": "High priority",
        "m_cat": "Categories",
        "m_llm": "LLM se bane",
        "chart": "Har category ke tickets (chart)",
        "tab_all": "Sab tickets",
        "tab_other": "Other (Unknown)",
        "in_tab": "is category mein {n} ticket(s) hain.",
        "download": "tickets.csv download karo",
        "record_hint": "Record dabao, Urdu mein apni complaint bolo, phir stop karo.",
    },
    "urdu": {
        "title": "وائس کمپلینٹ ڈیسک",
        "tagline": ("اردو وائس نوٹ دیں، یہ ڈیسک اسے سن کر صاف کمپلینٹ ٹکٹ بنا دیتا ہے: "
                    "کس کا مسئلہ ہے، کس قسم کا ہے، اور کتنا ضروری ہے۔"),
        "lang_label": "ایپ کی زبان",
        "key_ok": "🟢 لائیو موڈ: وسپر اور LLM چلے گا",
        "key_no": "🟡 ڈیمو موڈ: رولز والا فال بیک چلے گا",
        "how_title": "یہ کیسے کام کرتا ہے",
        "how_steps": ["1. آواز دیں: ریکارڈ یا اپلوڈ",
                      "2. وسپر اردو ٹیکسٹ بناتا ہے",
                      "3. LLM ٹکٹ بناتا ہے (فیل ہو تو رولز)"],
        "sec_new": "نئی شکایت",
        "record": "یہیں لائیو ریکارڈ کریں (مائیک سے بولیں)",
        "upload": "یا وائس نوٹ اپلوڈ کریں (mp3, wav, m4a, ogg)",
        "no_key_voice": ("وائس نوٹ سننے کے لیے GROQ_API_KEY چاہیے جو ابھی .env میں نہیں ہے۔ "
                         "نیچے نمونہ ڈیمو سے پورا طریقہ دیکھ سکتے ہیں۔"),
        "spinner": "وسپر وائس نوٹ سن رہا ہے...",
        "transcript_ready": "ٹرانسکرپٹ تیار ہے:",
        "transcribe_error": "ٹرانسکرپشن میں مسئلہ: ",
        "made": "ٹکٹ بن گیا ({method} طریقے سے) اور نیچے ٹیبل میں آ گیا ہے۔",
        "manual_exp": "خود ٹرانسکرپٹ لکھنا ہے؟",
        "manual_label": "ٹرانسکرپٹ لکھیں/پیسٹ کریں",
        "make_btn": "ٹکٹ بنائیں",
        "demo_btn": "نمونہ ڈیمو چلائیں (10 ٹکٹس)",
        "demo_done": "10 نمونہ ٹرانسکرپٹس کے ٹکٹس ٹیبل میں آ گئے۔",
        "sec_tickets": "کمپلینٹ ٹکٹس",
        "latest": "تازہ ترین ٹکٹ",
        "search_label": "ٹکٹ ڈھونڈیں (نام، علاقہ یا مسئلہ لکھیں)",
        "filter_priority": "پرائیورٹی سے چھانٹیں",
        "status_hint": "اسٹیٹس بدل سکتے ہیں: کام شروع ہو تو In Progress، حل ہو جائے تو Resolved۔",
        "footer": "وائس کمپلینٹ ڈیسک · مریم سہیل احمد · Python for AI، Ashri Tech (NASTP)",
        "empty": "ابھی کوئی ٹکٹ نہیں۔ وائس نوٹ دیں، یا نمونہ ڈیمو چلائیں۔",
        "m_total": "کل ٹکٹس",
        "m_high": "ہائی پرائیورٹی",
        "m_cat": "کیٹیگریز",
        "m_llm": "LLM سے بنے",
        "chart": "ہر کیٹیگری کے ٹکٹس (چارٹ)",
        "tab_all": "تمام ٹکٹس",
        "tab_other": "Other (نامعلوم)",
        "in_tab": "اس کیٹیگری میں {n} ٹکٹ ہیں۔",
        "download": "tickets.csv ڈاؤن لوڈ کریں",
        "record_hint": "ریکارڈ دبائیں، اردو میں اپنی شکایت بولیں، پھر اسٹاپ کریں۔",
    },
}

st.set_page_config(page_title="Voice Complaint Desk", page_icon="🎙️", layout="wide")

# Streamlit ki default pehchan chhupana: asal products apni pehchan rakhte hain.
st.markdown(
    """
    <style>
    header[data-testid="stHeader"], #MainMenu, footer,
    .stDeployButton, div[data-testid="stToolbar"],
    div[data-testid="stDecoration"], div[data-testid="stStatusWidget"] {
        display: none !important;
    }
    .block-container { padding-top: 1.2rem; max-width: 1150px; }
    .vcd-title { font-size: 2.3rem; font-weight: 800; line-height: 1.15; margin: 0.4rem 0 0.2rem 0; }
    .vcd-tag { color: #a5b4fc; font-size: 1.05rem; margin-bottom: 0.6rem; }
    .vcd-tile-name { text-align: center; font-weight: 700; margin-top: 0.15rem; }
    .vcd-tile-count { text-align: center; font-size: 1.3rem; font-weight: 800; color: #c4b5fd; }
    .vcd-brand { font-size: 1.25rem; font-weight: 800; }
    .vcd-receipt {
        border: 1px solid rgba(139, 92, 246, 0.55); border-left: 6px solid #8b5cf6;
        border-radius: 12px; padding: 14px 18px; margin: 6px 0 14px 0;
        background: rgba(139, 92, 246, 0.08);
    }
    .vcd-receipt .rid { font-weight: 800; font-size: 1.1rem; }
    .vcd-chip {
        display: inline-block; padding: 2px 10px; border-radius: 999px;
        font-size: 0.8rem; font-weight: 700; margin-left: 6px;
    }
    .vcd-footer { text-align: center; color: #8b90b8; font-size: 0.85rem; margin-top: 2rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown('<div class="vcd-brand">🎙️ Voice Complaint Desk</div>', unsafe_allow_html=True)
    st.caption("Maryam Sohail Ahmed · Python for AI · Ashri Tech")
    st.divider()
    lang_choice = st.radio(
        "Language / زبان",
        ["Roman Urdu / English", "اردو (Urdu)"],
    )
    lang = "urdu" if lang_choice.startswith("اردو") else "roman"
    T = TEXT[lang]
    st.caption(T["lang_label"])
    has_key = bool(os.environ.get("GROQ_API_KEY"))
    if has_key:
        st.success(T["key_ok"])
    else:
        st.warning(T["key_no"])
    st.divider()
    st.markdown(f"**{T['how_title']}**")
    for step in T["how_steps"]:
        st.caption(step)
    st.divider()
    if st.button(T["demo_btn"]):
        st.session_state.tickets = pd.DataFrame(columns=TABLE_COLUMNS)
        for text in load_transcripts():
            ticket = ticket_from_rules(text)
            row = {
                "Ticket ID": f"CMP-{len(st.session_state.tickets) + 1:03d}",
                "Time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                **ticket, "Status": "Pending", "Method": "Rules",
            }
            st.session_state.tickets = pd.concat(
                [st.session_state.tickets, pd.DataFrame([row])], ignore_index=True
            )
        st.session_state.tickets.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
        st.success(T["demo_done"])

# ---------------- Tickets: CSV se load / save ----------------
def load_tickets():
    """Purane tickets tickets.csv se wapas lana (app band hone par zaya nahi hote)."""
    if os.path.exists(CSV_PATH):
        try:
            df = pd.read_csv(CSV_PATH, dtype=str, encoding="utf-8-sig").fillna("")
            for col in TABLE_COLUMNS:
                if col not in df.columns:
                    df[col] = ""
            # Purani CSV (Status se pehle wali) ke tickets Pending se shuru hote hain
            df.loc[~df["Status"].isin(STATUSES), "Status"] = "Pending"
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
        "Status": "Pending",
        "Method": method,
    }
    st.session_state.tickets = pd.concat(
        [st.session_state.tickets, pd.DataFrame([row])], ignore_index=True
    )
    st.session_state["last_ticket"] = row
    save_tickets()


# ---------------- Hero ----------------
hero_path = os.path.join(IMG_DIR, "hero.png")
if os.path.exists(hero_path):
    st.image(hero_path, width="stretch")
st.markdown(f'<div class="vcd-title">{T["title"]}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="vcd-tag">{T["tagline"]}</div>', unsafe_allow_html=True)

# ---------- Nayi complaint: live record ya upload ----------
with st.container(border=True):
    st.subheader(T["sec_new"])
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

    with st.expander(T["manual_exp"]):
        manual = st.text_area(T["manual_label"], height=110, key="manual_text")
        if st.button(T["make_btn"]) and manual.strip():
            ticket, method = make_ticket(manual.strip())
            add_ticket(ticket, method)
            st.success(T["made"].format(method=method))

# ---------- Tickets: stats, category tiles, chart, tables ----------
st.subheader(T["sec_tickets"])
tickets = st.session_state.tickets
if tickets.empty:
    st.info(T["empty"])
else:
    last = st.session_state.get("last_ticket")
    if last:
        pr = last.get("Priority", "Medium")
        pr_color = {"High": "#ef4444", "Medium": "#f59e0b", "Low": "#22c55e"}.get(pr, "#888")
        st.markdown(
            f'<div class="vcd-receipt"><span class="rid">🧾 {T["latest"]}: '
            f'{html.escape(str(last.get("Ticket ID", "")))}</span>'
            f'<span class="vcd-chip" style="background:{pr_color};color:#fff">{html.escape(pr)}</span>'
            f'<span class="vcd-chip" style="background:#374151;color:#fff">'
            f'{html.escape(str(last.get("Category", "")))}</span><br>'
            f'<b>{html.escape(str(last.get("Name", "")))}</b> · '
            f'{html.escape(str(last.get("Phone", "")))} · '
            f'{html.escape(str(last.get("Area", "")))}<br>'
            f'{html.escape(str(last.get("Issue", "")))}</div>',
            unsafe_allow_html=True,
        )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(T["m_total"], len(tickets))
    m2.metric(T["m_high"], int((tickets["Priority"] == "High").sum()))
    m3.metric(T["m_cat"], int(tickets["Category"].nunique()))
    m4.metric(T["m_llm"], int((tickets["Method"] == "LLM").sum()))

    counts = tickets["Category"].value_counts().reindex(CATEGORIES).fillna(0).astype(int)
    tile_cols = st.columns(len(CATEGORIES))
    for col, cat in zip(tile_cols, CATEGORIES):
        with col:
            img_path = os.path.join(IMG_DIR, CAT_IMAGES[cat])
            if os.path.exists(img_path):
                st.image(img_path, width="stretch")
            else:
                st.markdown(f'<div style="text-align:center;font-size:2rem">{CAT_EMOJI[cat]}</div>',
                            unsafe_allow_html=True)
            st.markdown(f'<div class="vcd-tile-name">{cat}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="vcd-tile-count">{int(counts[cat])}</div>',
                        unsafe_allow_html=True)

    with st.expander(T["chart"]):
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

    f1, f2 = st.columns([2, 1])
    query = f1.text_input(T["search_label"], key="ticket_search")
    prio = f2.multiselect(
        T["filter_priority"], ["High", "Medium", "Low"],
        default=["High", "Medium", "Low"], key="ticket_prio",
    )
    view = tickets
    if query.strip():
        q = query.strip().lower()
        view = view[view.apply(
            lambda r: q in " ".join(str(v) for v in r.values).lower(), axis=1
        )]
    view = view[view["Priority"].isin(prio)]

    tab_names = [T["tab_all"]] + CATEGORIES[:-1] + [T["tab_other"]]
    tabs = st.tabs(tab_names)
    with tabs[0]:
        st.caption(T["status_hint"])
        edited = st.data_editor(
            view, width="stretch", hide_index=True, key="tickets_editor",
            column_config={
                "Status": st.column_config.SelectboxColumn(
                    "Status", options=STATUSES, required=True
                )
            },
            disabled=[c for c in TABLE_COLUMNS if c != "Status"],
        )
        # Status ki tabdeeli asal table aur CSV mein wapas save karna
        new_status = dict(zip(edited["Ticket ID"], edited["Status"]))
        changed = False
        for idx, row in st.session_state.tickets.iterrows():
            want = new_status.get(row["Ticket ID"])
            if want in STATUSES and row["Status"] != want:
                st.session_state.tickets.at[idx, "Status"] = want
                changed = True
        if changed:
            save_tickets()
    for i, cat in enumerate(CATEGORIES, start=1):
        with tabs[i]:
            part = view[view["Category"] == cat]
            st.caption(T["in_tab"].format(n=len(part)))
            if not part.empty:
                st.dataframe(styled(part), width="stretch", hide_index=True)

    st.download_button(
        T["download"],
        tickets.to_csv(index=False).encode("utf-8-sig"),
        "tickets.csv", "text/csv",
    )

st.markdown(f'<div class="vcd-footer">{T["footer"]}</div>', unsafe_allow_html=True)
