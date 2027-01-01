# 3-Minute Live Hackathon Demo Script

## Opening (0:00 – 0:25)
- Show the clean **TGSRTC Mithra AI** home screen (mention Telangana Emerald transit signage design, zero setup, instant PWA).
- Switch **EN → తెలుగు** once in the top bar to show complete bilingual UI parity.

## Core Multilingual Demo (0:25 – 1:30)
1. **Scenario 1 (Telugu):** Tap *వరంగల్ కి తదుపరి బస్సు* → show instant Telugu reply, platform badge, bus no., fare, and latency (`~6–10 ms`).
2. **Scenario 2 (English):** Tap *Fare: Hyd → Nalgonda* → highlight the full tier table (Palle Velugu → AC Sleeper) and the **Maha Lakshmi FREE (Women)** badge.
3. **Scenario 3 (Telugu Voice/Text):** Ask *కోటీ నుంచి ఎయిర్ పోర్ట్ కి చివరి బస్ ఎప్పుడు ఉంది?* → show last regular bus (`251M`, 10:30 PM) + **24/7 Pushpak AA/AZ** alternative + click **🔊 Speak** to demo TTS.
4. **Scenario 6 (Interactive Seat Hold):** Tap *Seats: Karimnagar Express* → click an available green seat to hold it live → show Demo PNR toast & live counter drop (`SQLite` persisted!).

## Wow-Factor Features (1:30 – 2:30)
5. **Live Tracking Map:** Click **Track** from Vijayawada → MGBS arrival card → show the live SSE-animated **Telangana Corridor Map**, toggle **Telangana ↔ Hyderabad** zoom, click moving buses.
6. **GPS Nearest Stops:** Switch to **Nearby GPS** → click **Kukatpally** / **Koti** (or real GPS) → show Haversine-sorted stops.
7. **WhatsApp / Telegram Simulator:** Switch to **WhatsApp / TG** → send a Telugu query → show the spec-compliant webhook JSON payload live on the right!
8. **Offline Mode Bonus:** Open **Settings (⚙️)** → toggle **Simulate Offline Mode** → ask for RTC customer care number → prove it still answers immediately from local cache!

## Metrics & Close (2:30 – 3:00)
9. Switch to **Benchmarks** tab → show **100% Intent Accuracy**, **100% Entity Accuracy**, **~8 ms avg latency** across 64 EN/TE/Tenglish test queries. Click **Run Live Evaluation** to prove it's computed live!
10. Close with deployment readiness (`Dockerfile`, optional Gemini 2.5 Flash RAG, ready to plug into live TGSRTC Gamyam/GTFS feeds).
