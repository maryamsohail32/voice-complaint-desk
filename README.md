# Voice Complaint Desk

**Course:** Python for AI, Ashri Tech (NASTP), Instructor: Sir Owais
**Student:** Maryam Sohail Ahmed

## Masla

Dukaan, office ya mohallay ke log apna masla Urdu mein voice note
bhej dete hain: bijli ka, pani ka, safai ka. Sunne walay ko har note
alag se sunna parta hai, phir yaad rakhna parta hai ke kis ka masla
kitna urgent hai. Voice note bikhray rehte hain, koi saaf record
nahi banta.

## Ye kya karta hai

Urdu voice note upload karo, app ye deti hai:

1. **Transcript:** voice note ka Urdu text (Groq Whisper se)
2. **Ek saaf ticket:** Name, Phone, Area, Category, Issue, Priority
3. **Tickets ki table:** saare tickets ek Pandas table mein
4. **CSV download:** tickets.csv

Category ye hain: **Bijli, Pani, Gas, Safai, Sadak, Other**.
Priority: **Low, Medium, High**.

## Kaise kaam karta hai (flow)

1. `transcribe.py` voice note ko Groq Whisper (whisper-large-v3,
   language "ur") se Urdu text mein badalta hai. Key `.env` mein
   hoti hai, code mein kabhi nahi.
2. `ticket.py` us text se structured ticket banata hai. Pehle LLM
   (Day 24 structured output, Groq) JSON nikalta hai: naam, phone,
   area, category, issue, priority.
3. **Backup tareeqa:** rules wala fallback bhi `ticket.py` mein hi
   hai: keyword matching se category aur priority chunta hai.
   Bina key ke app isi se chalti hai, taake demo sirf API par na rukay.
4. Pandas se tickets ki table banti hai, Streamlit app dikhati hai
   aur CSV download deti hai.

## Sample transcripts ka natija (khud chala kar dekha gaya)

`sample_transcripts.txt` mein 10 sample Urdu complaints hain.
Rules wale fallback ne un sab ke tickets bana diye, natija
`sample_tickets.csv` mein rakha hai (ye file `make_samples.py`
chala kar bani hai, haath se nahi likhi gayi):

| Ticket | Naam | Area | Category | Priority |
|---|---|---|---|---|
| CMP-001 | احمد رضا | گلشن اقبال | Bijli | High |
| CMP-002 | فاطمہ بی بی | نارتھ ناظم آباد | Pani | High |
| CMP-003 | اسامہ خان | کورنگی | Gas | Medium |
| CMP-004 | عائشہ صدیقہ | ملیر | Safai | High |
| CMP-005 | بلال احمد | صدر | Sadak | Medium |

Poori list: Bijli 2, Pani 2, Gas 1, Safai 2, Sadak 2, Other 1,
jin mein 3 High priority hain.

Ek imandari wali baat: ye 10 transcripts practice data hain jo
yahan likh kar rakhe gaye hain. Asal demo mein main apni awaz mein
record ki hui 10 Urdu voice notes use karungi, Whisper unhi ko
sun kar transcript banayega. (Is machine par TTS se sample awazein
banane ki koshish hui thi, network ki wajah se na ho saki, is liye
koi nakli audio file repo mein nahi rakhi gayi.)

## Chalane ka tareeqa

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # Groq key dalo, warna rules fallback chalega
.venv/bin/streamlit run app.py
```

Bina key ke bhi demo chalta hai: app mein "Sample transcripts se
demo chalao" wala button dabao, 10 tickets table mein aa jayenge.
`ticket.py` seedha bhi chalaya ja sakta hai: `python ticket.py`
ek demo complaint ka ticket bana kar dikhata hai. Aur
`python make_samples.py` sample_tickets.csv dobara bana deta hai.

## Course se mapping (Sir ko yehi samjhana hai)

| Project ka hissa | Course mein kahan se aaya |
|---|---|
| Voice se text (Whisper API call) | Day 24, LLM APIs: API client, key .env se |
| Text se ticket ka JSON nikalna | Day 24, structured output aur parse_json |
| Category chunna (Bijli/Pani/Gas...) | Day 17 / Day 19, Classification ka khayal (yahan LLM + rules classifier hai) |
| Tickets ki table aur CSV | Week 3, Pandas (Day 12-13) |
| App ka chehra | Streamlit |
| Key .env mein, code mein nahi | Day 24, API security |

## Demo day ka backup

`sample_tickets.csv` pehle se chala kar repo mein rakha hai. Agar
demo ke waqt network ya key ka masla ho, to pehle ye CSV dikha kar
flow samjhao, phir app ka sample demo chala kar dikhao, phir code
khol kar dikhao.

## Files

- `app.py` - Streamlit app
- `transcribe.py` - Groq Whisper se Urdu transcription
- `ticket.py` - LLM structured output + rules wala fallback
- `sample_transcripts.txt` - 10 sample Urdu complaint transcripts (practice data)
- `make_samples.py` - transcripts se sample_tickets.csv banane wali script
- `sample_tickets.csv` - fallback chala kar bana hua asal natija
- `requirements.txt`, `.env.example`
