# Technical Architecture — TGSRTC Mithra AI

## High-Level Architecture

```mermaid
flowchart LR
    U["Commuter (Web / Mobile / PWA)"] -->|"Text or Voice (STT en-IN / te-IN)"| UI["Frontend PWA (static/)"]
    WA["WhatsApp Cloud API"] --> WH["/api/webhook/whatsapp"]
    TG["Telegram Bot API"] --> WH2["/api/webhook/telegram"]

    UI -->|"Online"| API["ThreadingHTTPServer (server.py)"]
    UI -.->|"Offline Fallback"| OFF["Service Worker + offline_nlp.js"]
    WH --> NLP
    WH2 --> NLP

    API --> NLP["Multilingual NLP Engine (nlp_engine.py)"]
    NLP -->|"Char-3gram Cosine + Lexicon + Entity Extraction"| DB["SQLite Knowledge Base (database.py)"]
    NLP -.->|"Optional RAG Grounding"| GEM["Gemini 2.5 Flash REST API"]

    DB --> SSE["SSE Live Telemetry Stream (/api/buses/live/stream)"]
    SSE --> UI
    UI --> TTS["Web Speech TTS (en-IN / te-IN)"]
```

## Core Subsystems

### 1. Multilingual NLP Pipeline (`nlp_engine.py`)
1. **Unicode Normalization & Language Detection:** Applies NFC normalization and detects Telugu script (`\u0C00–\u0C7F`), romanized Tenglish tokens (`eppudu`, `nundi`, `dhara`, `seetlu`), or English.
2. **Intent Classification:** Combines weighted multilingual keyword scoring (handling Telugu agglutinative suffixes) with character-3gram cosine similarity against curated EN/TE/Tenglish prototypes, plus disambiguation rules for overlapping scenarios (e.g., `first and last bus` frequency vs `last bus`).
3. **Directional Entity Extraction:** Matches longest stop aliases across Telugu/English/transliterations, resolves inverted phrasing (`"to airport from Koti"`, `"Warangal fare from Hyderabad"`), and maps Hyderabad metro hubs (`MGBS`, `KOTI`, `JBS`, `SCB`, `KPHB`, `LBN`, `UPL`) cleanly to inter-city corridors.
4. **Grounded Gemini RAG (Optional):** When `GEMINI_API_KEY` is configured, verified SQLite query results are passed as strict JSON context to `gemini-2.5-flash` with a zero-hallucination system instruction. Rich structured UI cards always render from SQLite directly.

### 2. Real-Time Telemetry & Persistence (`database.py`)
- **SQLite Storage:** Stores 20 stops with GPS coordinates, 10 major Telangana/inter-state corridors, 34 tiered fares (with Maha Lakshmi eligibility flags), 24 scheduled departures, official contacts, live query logs, and persistent `seat_holds`.
- **Live Corridor Simulation:** Interpolates moving vehicle positions along real waypoint coordinates using wall-clock phase functions, pushing updates every `2.5s` via **Server-Sent Events (SSE)**.

### 3. Accessibility & Offline-First PWA (`static/`)
- **Voice Accessibility:** Integrates `SpeechRecognition` (`en-IN` & `te-IN`) for hands-free enquiries and `speechSynthesis` with per-message **Speak** buttons and **Auto-speak** toggle.
- **UI Accessibility:** High-contrast Telangana Emerald/Deccan Amber signage palette, Large Text toggle, Light/Dark themes, and zero external CDN font dependency (uses native `Nirmala UI` / `Noto Sans Telugu`).
- **Offline Resilience:** `sw.js` caches the app shell while `/api/offline-bundle` populates `localStorage`. When offline, `offline_nlp.js` answers common schedule, fare, Pushpak, frequency, and helpline queries instantly.

### 4. Production Deployment & Scalability
- Stateless API workers behind Nginx/Cloud Run/Kubernetes can swap SQLite for PostgreSQL + PostGIS and connect Redis pub/sub for GTFS-RT bus telemetry feeds.
- Includes `Dockerfile` and `docker-compose.yml` for one-command containerized deployment with health checks (`/api/health`).
