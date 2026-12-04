"""Voice Complaint Desk - Streamlit app.

Urdu voice note upload karo: Whisper usay text mein badalta hai,
phir structured ticket banta hai, aur saare tickets ek Pandas
table mein jama hote hain jahan se CSV download milta hai.

Bina GROQ_API_KEY ke bhi demo chalta hai: sample transcripts par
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

st.set_page_config(page_title="Voice Complaint Desk", page_icon="🎙️")
st.title("🎙️ Voice Complaint Desk")
st.write(
    "Urdu voice note do, ye desk usay sun kar saaf complaint ticket "
    "bana deta hai: kis ka masla hai, kis type ka hai, aur kitna urgent hai."
)

if "tickets" not in st.session_state:
    st.session_state.tickets = pd.DataFrame(columns=TABLE_COLUMNS)


def add_ticket(ticket, method):
    """Ek ticket ko session wali table mein jodna."""
    row = {
        "Ticket ID": f"CMP-{len(st.session_state.tickets) + 1:03d}",
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        **ticket,
        "Method": method,
    }
    st.session_state.tickets = pd.concat(
        [st.session_state.tickets, pd.DataFrame([row])], ignore_index=True
    )


has_key = bool(os.environ.get("GROQ_API_KEY"))
if has_key:
    st.caption("GROQ_API_KEY mili hai: Whisper + LLM mode chalega.")
else:
    st.caption("GROQ_API_KEY nahi hai: demo/fallback mode (rules wala ticket).")

# ---------- 1. Voice note upload ----------
st.subheader("1. Voice note upload karo")
uploaded = st.file_uploader(
    "Urdu voice note (mp3, wav, m4a, ogg)",
    type=["mp3", "wav", "m4a", "ogg"],
)

transcript = ""
if uploaded is not None:
    if not has_key:
        st.warning(
            "Voice note sunne ke liye GROQ_API_KEY chahiye jo abhi .env mein "
            "nahi hai. Neeche sample demo se poora flow dekh sakte ho."
        )
    else:
        suffix = os.path.splitext(uploaded.name)[1] or ".mp3"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.read())
            tmp_path = tmp.name
        try:
            from transcribe import transcribe

            with st.spinner("Whisper voice note sun raha hai..."):
                transcript = transcribe(tmp_path)
            st.success("Transcript tayyar hai:")
            st.write(transcript)
        except Exception as e:
            st.error(f"Transcription mein masla: {e}")
        finally:
            os.unlink(tmp_path)

# ---------- 2. Transcript se ticket ----------
st.subheader("2. Ticket banao")
manual = st.text_area(
    "Ya transcript yahan likho/paste karo (voice note ka text)",
    value=transcript,
    height=110,
)
if st.button("Ticket banao") and manual.strip():
    ticket, method = make_ticket(manual.strip())
    add_ticket(ticket, method)
    st.success(f"Ticket ban gaya ({method} tareeqay se).")

# ---------- 3. Sample demo (bina key ke) ----------
st.subheader("3. Sample demo")
if st.button("Sample transcripts se demo chalao"):
    st.session_state.tickets = pd.DataFrame(columns=TABLE_COLUMNS)
    for text in load_transcripts():
        add_ticket(ticket_from_rules(text), "Rules")
    st.success("10 sample transcripts ke tickets table mein aa gaye.")

# ---------- Tickets table + CSV ----------
st.subheader("Complaint tickets")
tickets = st.session_state.tickets
if tickets.empty:
    st.info("Abhi koi ticket nahi. Voice note do, transcript likho, ya sample demo chalao.")
else:
    st.dataframe(tickets, use_container_width=True)
    high = (tickets["Priority"] == "High").sum()
    st.write(f"Kul tickets: **{len(tickets)}**, jin mein **{high} High priority** hain.")
    st.download_button(
        "tickets.csv download karo",
        tickets.to_csv(index=False).encode("utf-8-sig"),
        "tickets.csv", "text/csv",
    )
