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

Urdu voice note do (live record ya upload), app ye deti hai:

1. **Transcript:** voice note ka Urdu text (Groq Whisper se)
2. **Ek saaf ticket, KHUD banta hai:** Name, Phone, Area, Category,
   Issue, Priority. Transcript ate hi ticket ban kar table mein aa
   jata hai, koi paste ya extra click nahi
3. **Dashboard:** kul tickets, High priority, categories aur LLM
   tickets ke stats, har category ke icon cards (icon + rang +
   ginti), sath bar chart
4. **Har category ki alag table:** Bijli, Pani, Gas, Safai, Sadak
   apni apni tab mein, aur **Other (Unknown) bilkul alag** tab mein
5. **Do zubanen:** sidebar ke toggle se poori app Roman Urdu/English
   ya Urdu script mein ho jati hai
6. **Tickets mehfooz:** har ticket `tickets.csv` mein save hota hai,
   app band karke dobara kholo to purane tickets table mein wapas
   aa jate hain, aur wahi CSV download bhi milta hai
7. **Desk ka asal kaam:** naya ticket ek receipt card ki surat mein
   samne ata hai, tickets naam/ilaqay/maslay se **search** aur
   priority se **filter** hote hain, aur har ticket ka **Status**
   (Pending, In Progress, Resolved) table mein hi badal kar save
   ho jata hai

Category ye hain: **Bijli, Pani, Gas, Safai, Sadak, Other**.
Priority: **Low, Medium, High** (table mein High lal, Medium peeli,
Low hari rang se nazar ati hai).

## Ye kis ke liye hai, aur kis ke liye nahi

- **Hai:** mohallay/dukaan ke complaint desk ke liye, jahan log Urdu
  mein bol kar masla batate hain aur likhna sab ke bas ka nahi.
- **Nahi hai:** koi official sarkari system nahi, aur ticket ka matlab
  ye nahi ke masla hal ho gaya, ye sirf saaf record banata hai.

## Design ke faislay (kyun aisa banaya)

| Faisla | Wajah |
|---|---|
| Product jaisa chehra: apna theme, hero tasveer, Streamlit ki default pehchan chhupayi | Pehli nazar mein hi lage ke ye ek sochi samjhi product hai, bani banayi template nahi |
| Category ki tasaveer app ke andar (images/ folder) | Internet se ati tasaveer demo mein toot sakti hain; sath wali files kabhi nahi tootteen |
| Whisper + LLM do alag steps | Awaz ko text banana aur text se matlab nikalna do alag kaam hain; alag rakhne se har step alag test hota hai |
| LLM fail ho to Rules fallback | Demo API par rukay hi na; fallback ka ticket bhi banta hai, sirf tareeqa badalta hai |
| Live recording + upload dono | Demo mein mic se bolna sab se bara saboot hai ke system asal awaz par chalta hai |
| Har category ki alag table | Desk wale ko bijli ke masle dhundne ke liye poori list nahi chhanni parti; Other alag is liye ke ghalat category wale masle chhup na jayein |
| Do zubanen (Roman + Urdu script) | Jo parhne wala jis zuban mein rahat mehsoos kare, app usi mein mile |
| Tickets CSV mein save | App band honay se record zaya nahi hota; CSV hi asal register hai |
| Key .env mein, code mein kabhi nahi | Day 24 ki API security; GitHub par key jana matlab key sab ki ho gayi |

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
yahan likh kar rakhe gaye hain. Lekin poora system asal voice notes
par **live test ho chuka hai** (Dec 2026, meri apni Groq key ke sath):
WhatsApp ki asal Urdu voice note (.ogg) se Whisper ne transcript
banaya aur LLM ne usi se ticket banaya. Ek dafa LLM wala rasta
Cloudflare 403 ki wajah se ruka tha (ticket.py urllib se call karta
tha), phir usay Groq SDK par badal kar theek kiya gaya, aur
`test_llm.py` se dobara saboot ke sath test hua. Koi nakli audio
file repo mein nahi rakhi gayi.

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
| Tickets ki table, stats, chart aur CSV | Week 3, Pandas (Day 12-13): groupby/value_counts ka dashboard |
| App ka chehra, live mic recording, do zubanen | Streamlit (audio_input, sidebar, tabs, session state) |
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
