"""Sample transcripts par rules wala fallback chala kar sample_tickets.csv banana.

Ye file haath se NAHI likhi gayi; ye script chala kar bani hai:
    python make_samples.py

Demo isi liye imandari se chalta hai: CSV asal program ka output hai.
"""

import pandas as pd

from ticket import ticket_from_rules

COLUMNS = ["Ticket ID", "Name", "Phone", "Area", "Category", "Issue", "Priority"]


def load_transcripts(path="sample_transcripts.txt"):
    with open(path, encoding="utf-8") as f:
        blocks = f.read().split("\n\n")
    return [b.strip() for b in blocks if b.strip()]


def build_tickets(transcripts):
    rows = []
    for i, text in enumerate(transcripts, start=1):
        ticket = ticket_from_rules(text)
        rows.append({"Ticket ID": f"CMP-{i:03d}", **ticket})
    return pd.DataFrame(rows, columns=COLUMNS)


if __name__ == "__main__":
    transcripts = load_transcripts()
    df = build_tickets(transcripts)
    df.to_csv("sample_tickets.csv", index=False, encoding="utf-8-sig")
    print(f"{len(df)} transcripts se {len(df)} tickets bane.")
    print(df[["Ticket ID", "Name", "Area", "Category", "Priority"]].to_string(index=False))
