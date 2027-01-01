# TGSRTC Mithra AI — Multilingual Telangana RTC Bus Enquiry System

An AI-powered **Telugu, English & Tenglish** bus enquiry Progressive Web App (PWA) built for Telangana State Road Transport Corporation (**TGSRTC**) commuters. It combines a fast zero-dependency **Hybrid Multilingual NLP engine**, optional **Gemini 2.5 Flash RAG grounding**, **Speech-to-Text (STT) & Text-to-Speech (TTS)**, **real-time SSE live bus tracking**, **interactive seat reservation hold**, **GPS nearest bus stop lookup**, **Offline Mode**, and **WhatsApp / Telegram webhook endpoints**.

## Quick Start (Zero Dependencies!)

Requires only **Python 3.10+** (uses standard library + SQLite — no `pip install` needed!).

```bash
cd tgsrtc-ai-enquiry
python server.py
```

Or double-click **`run.bat`** on Windows. Open **`http://localhost:8080`** in Chrome/Edge.

### Optional Live Gemini AI Mode
Set `GEMINI_API_KEY` before running **or** enter it temporarily in the in-app **Settings (⚙️)** modal:
```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
python server.py
```
The app strictly grounds Gemini replies in verified TGSRTC SQLite database facts and falls back transparently to the local Hybrid NLP engine if offline or unconfigured.

## All 8 Hackathon Scenarios Supported (EN / తెలుగు / Tenglish)

| # | Scenario | English Query | Telugu Query | Rich Output |
|---|---|---|---|---|
| 1 | Next Bus to Warangal | When is the next bus to Warangal? | వరంగల్ కి నెక్స్ట్ బస్ ఎప్పుడుంది? | Next departure, bus no., platform, fare, seats |
| 2 | Fare Hyd → Nalgonda | What is the fare from Hyderabad to Nalgonda? | హైదరాబాద్ నుంచి నల్గొండకు టికెట్ ధర ఎంత? | Palle Velugu → AC Sleeper fares + Maha Lakshmi badge |
| 3 | Last Bus to Airport | What is the last bus to the airport from Koti? | కోటీ నుంచి ఎయిర్ పోర్ట్ కి చివరి బస్ ఎప్పుడు ఉంది? | Last regular bus (`251M`) + **24/7 Pushpak AA/AZ** |
| 4 | Route Kukatpally → Khammam | Which bus goes from Kukatpally to Khammam? | కుకట్‌పల్లి నుండి ఖమ్మం కు ఏ బస్ లభిస్తుంది? | Bus no., route timeline, duration, fare |
| 5 | Live Arrival Vijayawada → MGBS | What time does the Vijayawada to Hyderabad bus reach MGBS? | విజయవాడ నుండి హైదరాబాద్ కి వచ్చే బస్ ఎప్పుడు MGBS కి చేరుకుంటుంది? | Real-time GPS checkpoint, progress bar, ETA, speed |
| 6 | Seats: Karimnagar Express | Are there seats available in the next Karimnagar Express? | తరువాతి కరీంనగర్ ఎక్స్‌ప్రెస్ లో సీట్లు ఖాళీగా ఉన్నాయా? | **Interactive 2+2 coach seat map** + instant SQLite hold |
| 7 | Freq: Secunderabad → Medchal | How often do buses run from Secunderabad to Medchal? | సికింద్రాబాద్ నుంచి మెడ్చల్ కు బస్సులు ఎంత ఫ్రీక్వెన్సీ గా ఉన్నాయి? | Interval (every 18 min), first/last bus, 229/229M/229S |
| 8 | RTC Customer Care | What is the Telangana RTC customer care number? | తెలంగాణ RTC కస్టమర్ కేర్ నంబర్ ఏమిటి? | Official `040-69440000`, `040-23450033`, `8008204216`, email |

## Bonus Features Included
- **Offline Mode (PWA):** Service Worker + `localStorage` bundle + client-side `offline_nlp.js` fallback (with live **Simulate Offline Mode** toggle in Settings!).
- **WhatsApp & Telegram Bot Webhooks:** Production-compatible `/api/webhook/whatsapp` and `/api/webhook/telegram` endpoints with a built-in split-screen simulator.
- **GPS Nearest Bus Stop Detection:** Browser Geolocation + Haversine distance sorting + demo locations across Hyderabad & Warangal.
- **Evaluation Report:** Run `python evaluate_model.py` or click **Run Live Evaluation** inside the **Benchmarks** tab. See [EVALUATION_REPORT.md](EVALUATION_REPORT.md).

## API Endpoints

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/chat` | Natural language EN/TE/Tenglish enquiry |
| `GET` | `/api/buses/live` | Snapshot of active simulated GPS fleet |
| `GET` | `/api/buses/live/stream` | Server-Sent Events (SSE) live telemetry stream |
| `GET` | `/api/stops/nearest?lat=&lon=` | Haversine nearest bus station lookup |
| `POST` | `/api/bookings/hold` | Hold seat in SQLite & generate demo PNR |
| `GET` | `/api/offline-bundle` | Compact schedule/fare/helpline offline cache |
| `POST` | `/api/webhook/whatsapp` | Meta WhatsApp Cloud API webhook |
| `POST` | `/api/webhook/telegram` | Telegram Bot API webhook |
| `GET` | `/api/evaluation` | NLP accuracy & latency benchmark report |
| `POST` | `/api/config/gemini` | Runtime Gemini API key/model config |
| `GET` | `/api/health` | Readiness probe |

## Data Transparency Note
Official TGSRTC helpline contacts (`040-69440000`, `040-23450033`, `8008204216`, `online.support@tgsrtcbus.in`), Pushpak Airport Liner routes (`AA`/`AZ`), and approximate Nalgonda fare tiers reflect real TGSRTC information. Live GPS positions, real-time seat holds, and bus departure offsets are simulated locally in SQLite for deterministic offline hackathon demos and can be swapped cleanly with TGSRTC's live GTFS/Gamyam API feeds.
