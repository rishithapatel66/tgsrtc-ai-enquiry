(function () {
  "use strict";

  const STATE = {
    lang: "en",
    tab: "chat",
    mapSource: "reclaim",
    mapView: "state",
    mapCategory: "all",
    dirCategory: "all",
    dirZone: "all",
    dirQuery: "",
    selectedBusId: "LIVE-BZA-1",
    liveBuses: [],
    corridors: {},
    botPlatform: "whatsapp",
    simulateOffline: false,
    autoSpeak: false,
    voiceLangPref: "auto",
    voiceRate: 1.0,
    ttsAudio: null,
    ttsPaused: false,
    userCoords: { lat: 17.32800, lon: 78.52600 },
    pinnedStop: { lat: 17.32800, lon: 78.52600, name: "Lalitha Nagar X Road" },
    sse: null,
    recognition: null,
    listening: false,
    geminiStatus: { enabled: false, model: "gemini-2.5-flash" },
    liveFeed: { online: false, live_buses: 0 },
  };

  const I18N = {
    en: {
      brand_sub: "Telangana RTC Smart Bus Enquiry",
      nav_chat: "Assistant",
      nav_map: "Live Map",
      nav_dir: "All Buses",
      nav_nearby: "Nearby GPS",
      nav_bots: "WhatsApp / TG",
      nav_bench: "Benchmarks",
      quick_scenarios: "8 Quick Scenarios",
      quick_desc: "Tap any question to test in English or Telugu, or speak using the microphone.",
      auto_speak: "Auto-speak replies (TTS)",
      large_text: "Large accessible text",
      send: "Ask AI",
      placeholder: "Ask in English or తెలుగు… e.g. When is the next bus to Warangal?",
      live_map_title: "Live TGSRTC Tracking Map",
      voice_over_title: "🎙️ Multilingual Voice-Over",
      active_fleet: "Active Fleet",
      nearby_title: "GPS Nearest Bus Stop Finder",
      nearby_desc: "Use your real device GPS or simulate a Hyderabad/Telangana location to find closest TGSRTC hubs & departures.",
      use_gps: "Use My Live GPS",
    },
    te: {
      brand_sub: "తెలంగాణ RTC స్మార్ట్ బస్ విచారణ",
      nav_chat: "AI సహాయకుడు",
      nav_map: "లైవ్ మ్యాప్",
      nav_dir: "అన్ని బస్సులు",
      nav_nearby: "సమీప స్టాప్‌లు",
      nav_bots: "WhatsApp / TG",
      nav_bench: "బెంచ్‌మార్క్‌లు",
      quick_scenarios: "8 ముఖ్య ప్రశ్నలు",
      quick_desc: "ఏ ప్రశ్ననైనా క్లిక్ చేయండి లేదా మైక్రోఫోన్ ద్వారా తెలుగు / ఇంగ్లీష్‌లో అడగండి.",
      auto_speak: "ఆటో-స్పీక్ (వాయిస్ సమాధానం)",
      large_text: "పెద్ద అక్షరాల మోడ్",
      send: "అడగండి",
      placeholder: "తెలుగు లేదా ఇంగ్లీష్‌లో అడగండి… ఉదా: వరంగల్ కి నెక్స్ట్ బస్ ఎప్పుడుంది?",
      live_map_title: "లైవ్ TGSRTC ట్రాకింగ్ మ్యాప్",
      voice_over_title: "🎙️ బహుభాషా వాయిస్-ఓవర్",
      active_fleet: "లైవ్ బస్సులు",
      nearby_title: "GPS సమీప బస్ స్టాప్‌లు",
      nearby_desc: "మీ లైవ్ GPS లేదా హైదరాబాద్/తెలంగాణ లొకేషన్‌ను ఎంచుకుని సమీప TGSRTC స్టాప్‌లను తెలుసుకోండి.",
      use_gps: "నా లైవ్ GPS ఉపయోగించండి",
    },
  };

  const SCENARIOS = [
    { n: "1", title_en: "Next Bus to Warangal", title_te: "వరంగల్ కి తదుపరి బస్సు", q_en: "When is the next bus to Warangal?", q_te: "వరంగల్ కి నెక్స్ట్ బస్ ఎప్పుడుంది?" },
    { n: "2", title_en: "Fare: Hyd → Nalgonda", title_te: "ధర: హైదరాబాద్ → నల్గొండ", q_en: "What is the fare from Hyderabad to Nalgonda?", q_te: "హైదరాబాద్ నుంచి నల్గొండకు టికెట్ ధర ఎంత?" },
    { n: "3", title_en: "Last Bus to Airport", title_te: "ఎయిర్‌పోర్ట్ చివరి బస్సు", q_en: "What is the last bus to the airport from Koti?", q_te: "కోటీ నుంచి ఎయిర్ పోర్ట్ కి చివరి బస్ ఎప్పుడు ఉంది?" },
    { n: "4", title_en: "Route: Kukatpally → Khammam", title_te: "రూట్: కుకట్‌పల్లి → ఖమ్మం", q_en: "Which bus goes from Kukatpally to Khammam?", q_te: "కుకట్‌పల్లి నుండి ఖమ్మం కు ఏ బస్ లభిస్తుంది?" },
    { n: "5", title_en: "Vijayawada → MGBS Arrival", title_te: "విజయవాడ → MGBS లైవ్", q_en: "What time does the Vijayawada to Hyderabad bus reach MGBS?", q_te: "విజయవాడ నుండి హైదరాబాద్ కి వచ్చే బస్ ఎప్పుడు MGBS కి చేరుకుంటుంది?" },
    { n: "6", title_en: "Seats: Karimnagar Express", title_te: "సీట్లు: కరీంనగర్ ఎక్స్‌ప్రెస్", q_en: "Are there seats available in the next Karimnagar Express?", q_te: "తరువాతి కరీంనగర్ ఎక్స్‌ప్రెస్ లో సీట్లు ఖాళీగా ఉన్నాయా?" },
    { n: "7", title_en: "Freq: Secunderabad → Medchal", title_te: "ఫ్రీక్వెన్సీ: సికింద్రాబాద్ → మెడ్చల్", q_en: "How often do buses run from Secunderabad to Medchal?", q_te: "సికింద్రాబాద్ నుంచి మెడ్చల్ కు బస్సులు ఎంత ఫ్రీక్వెన్సీ గా ఉన్నాయి?" },
    { n: "8", title_en: "RTC Customer Care", title_te: "RTC కస్టమర్ కేర్ నంబర్", q_en: "What is the Telangana RTC customer care number?", q_te: "తెలంగాణ RTC కస్టమర్ కేర్ నంబర్ ఏమిటి?" },
  ];

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function esc(str) {
    return String(str ?? "").replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
  }

  let toastTimer = null;
  function toast(msg) {
    const el = $("#toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.add("hidden"), 2900);
  }

  function applyLanguage() {
    const dict = I18N[STATE.lang] || I18N.en;
    $("#brandSub").textContent = dict.brand_sub;
    $("#chatInput").placeholder = dict.placeholder;
    $$("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (dict[k]) el.textContent = dict[k];
    });
    $$(".lang-btn").forEach((b) => b.classList.toggle("active", b.dataset.lang === STATE.lang));
    renderScenarios();
  }

  function renderScenarios() {
    const isTe = STATE.lang === "te";
    $("#scenarioList").innerHTML = SCENARIOS.map(
      (s) => `
      <button type="button" class="scenario-btn" data-q="${esc(isTe ? s.q_te : s.q_en)}">
        <span class="scenario-num">${s.n}</span>
        <span class="scenario-meta">
          <div class="scenario-title">${esc(isTe ? s.title_te : s.title_en)}</div>
          <div class="scenario-sub">${esc(isTe ? s.q_te : s.q_en)}</div>
        </span>
      </button>`
    ).join("");
    $$(".scenario-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        switchTab("chat");
        sendChat(btn.dataset.q);
      });
    });
  }

  function switchTab(tabId) {
    STATE.tab = tabId;
    $$(".nav-tab").forEach((b) => {
      const on = b.dataset.tab === tabId;
      b.classList.toggle("active", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
    $$(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${tabId}`));
    if (tabId === "map") {
      syncMapSource();
    } else if (tabId === "directory") {
      loadDirectory();
    } else if (tabId === "nearby" && !$("#nearbyResults").dataset.loaded) {
      loadNearby(STATE.userCoords.lat, STATE.userCoords.lon, "Lalitha Nagar X Rd (Pinned)");
    } else if (tabId === "benchmarks") {
      loadBenchmarks(false);
    }
  }

  function updateConnPill() {
    const offline = STATE.simulateOffline || !navigator.onLine;
    const pill = $("#connPill");
    pill.classList.toggle("offline", offline);
    if (offline) {
      $("#connLabel").textContent = "Offline Cache";
      $("#engineBadge").textContent = "Offline Mode";
    } else if (STATE.liveFeed && STATE.liveFeed.online && STATE.liveFeed.live_buses > 0) {
      $("#connLabel").textContent = `LIVE • ${STATE.liveFeed.live_buses.toLocaleString()} Buses`;
      $("#engineBadge").textContent = STATE.geminiStatus.enabled ? "Gemini + Live" : "Live GTFS-RT";
    } else {
      $("#connLabel").textContent = STATE.geminiStatus.enabled ? "Gemini + Live" : "Online • Live";
      $("#engineBadge").textContent = STATE.geminiStatus.enabled ? "Gemini RAG" : "Hybrid NLP";
    }
  }

  /* ================= MULTILINGUAL SPEECH (STT & HD TTS VOICE-OVER) ================= */
  function stopVoiceOver() {
    if (STATE.ttsAudio) {
      try { STATE.ttsAudio.pause(); } catch (_) {}
      STATE.ttsAudio = null;
    }
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    STATE.ttsPaused = false;
    const bar = $("#voicePlayingBar");
    if (bar) {
      bar.classList.add("hidden");
      bar.classList.remove("paused");
    }
  }

  function togglePauseVoiceOver() {
    const bar = $("#voicePlayingBar");
    const btn = $("#pauseVoiceOverBtn");
    if (STATE.ttsAudio) {
      if (STATE.ttsAudio.paused) {
        STATE.ttsAudio.play().catch(() => {});
        STATE.ttsPaused = false;
        if (bar) bar.classList.remove("paused");
        if (btn) btn.textContent = "Pause";
      } else {
        STATE.ttsAudio.pause();
        STATE.ttsPaused = true;
        if (bar) bar.classList.add("paused");
        if (btn) btn.textContent = "Resume";
      }
      return;
    }
    if ("speechSynthesis" in window && window.speechSynthesis.speaking) {
      if (window.speechSynthesis.paused) {
        window.speechSynthesis.resume();
        if (bar) bar.classList.remove("paused");
        if (btn) btn.textContent = "Pause";
      } else {
        window.speechSynthesis.pause();
        if (bar) bar.classList.add("paused");
        if (btn) btn.textContent = "Resume";
      }
    }
  }

  function detectVoiceLang(text, explicitLang) {
    if (explicitLang && ["te", "en", "hi"].includes(explicitLang)) return explicitLang;
    if (STATE.voiceLangPref && STATE.voiceLangPref !== "auto") return STATE.voiceLangPref;
    if (/[\u0C00-\u0C7F]/.test(text)) return "te";
    if (/[\u0900-\u097F]/.test(text)) return "hi";
    return STATE.lang === "te" ? "te" : "en";
  }

  function browserSpeakFallback(text, vLang) {
    if (!("speechSynthesis" in window)) {
      toast("Speech synthesis is not supported in this browser.");
      stopVoiceOver();
      return;
    }
    const utter = new SpeechSynthesisUtterance(text);
    const bcp = vLang === "te" ? "te-IN" : vLang === "hi" ? "hi-IN" : "en-IN";
    utter.lang = bcp;
    utter.rate = STATE.voiceRate || 1.0;
    const voices = window.speechSynthesis.getVoices();
    const match =
      voices.find((v) => v.lang.toLowerCase().startsWith(bcp.toLowerCase())) ||
      voices.find((v) => v.lang.toLowerCase().startsWith(vLang));
    if (match) utter.voice = match;
    utter.onend = () => stopVoiceOver();
    utter.onerror = () => stopVoiceOver();
    window.speechSynthesis.speak(utter);
  }

  function speakText(text, lang, explicitOverride = false) {
    const clean = String(text || "").replace(/\[Live GTFS[^\]]*\]/gi, "").replace(/\s+/g, " ").trim();
    if (!clean) return;
    stopVoiceOver();
    const vLang = explicitOverride
      ? lang
      : STATE.voiceLangPref !== "auto"
      ? STATE.voiceLangPref
      : detectVoiceLang(clean, lang);
    const labelMap = {
      te: "Speaking Telugu Voice-Over…",
      hi: "Speaking Hindi Voice-Over…",
      en: "Speaking English Voice-Over…",
    };
    const bar = $("#voicePlayingBar");
    if (bar) {
      bar.classList.remove("hidden", "paused");
      $("#voicePlayingText").textContent = `${labelMap[vLang] || labelMap.en} (${clean.slice(0, 48)}${clean.length > 48 ? "…" : ""})`;
      $("#voicePlayingLang").textContent = vLang.toUpperCase();
      $("#pauseVoiceOverBtn").textContent = "Pause";
    }

    // Use HD cloud TTS MP3 proxy first when online so Telugu/Hindi/English work on every device
    const canCloudTts = !STATE.simulateOffline && navigator.onLine;
    if (canCloudTts) {
      const audio = new Audio(`/api/tts?lang=${encodeURIComponent(vLang)}&text=${encodeURIComponent(clean.slice(0, 1200))}`);
      audio.playbackRate = STATE.voiceRate || 1.0;
      STATE.ttsAudio = audio;
      audio.onended = () => {
        if (STATE.ttsAudio === audio) stopVoiceOver();
      };
      audio.onerror = () => {
        if (STATE.ttsAudio === audio) {
          STATE.ttsAudio = null;
          browserSpeakFallback(clean, vLang);
        }
      };
      audio.play().catch(() => {
        if (STATE.ttsAudio === audio) {
          STATE.ttsAudio = null;
          browserSpeakFallback(clean, vLang);
        }
      });
    } else {
      browserSpeakFallback(clean, vLang);
    }
  }

  function toggleVoiceInput() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      toast("Speech recognition requires Chrome or Edge browser.");
      return;
    }
    if (STATE.listening && STATE.recognition) {
      STATE.recognition.stop();
      return;
    }
    const rec = new SR();
    STATE.recognition = rec;
    $("#voiceLangSelect") &&
      (rec.lang =
        STATE.voiceLangPref === "hi"
          ? "hi-IN"
          : STATE.voiceLangPref === "te" || STATE.lang === "te"
          ? "te-IN"
          : "en-IN");
    rec.interimResults = true;
    rec.maxAlternatives = 1;

    rec.onstart = () => {
      STATE.listening = true;
      $("#micBtn").classList.add("listening");
      $("#voiceBanner").classList.remove("hidden");
      $("#voiceBannerText").textContent =
        STATE.lang === "te" ? "వింటున్నాను… తెలుగులో మాట్లాడండి" : "Listening… speak your bus query";
    };
    rec.onresult = (ev) => {
      let transcript = "";
      for (let i = ev.resultIndex; i < ev.results.length; i++) {
        transcript += ev.results[i][0].transcript;
      }
      $("#chatInput").value = transcript;
      if (ev.results[ev.results.length - 1].isFinal) {
        sendChat(transcript.trim());
      }
    };
    rec.onerror = (ev) => {
      toast(`Voice input error: ${ev.error}`);
    };
    rec.onend = () => {
      STATE.listening = false;
      $("#micBtn").classList.remove("listening");
      $("#voiceBanner").classList.add("hidden");
    };
    rec.start();
  }

  /* ================= RICH CARD RENDERERS ================= */
  function renderCard(card) {
    if (!card) return "";
    if (card.type === "welcome") {
      return `<div class="rich-card">
        <div class="rich-head">
          <div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div>
          <span class="pill-soft">తెలుగు • EN</span>
        </div>
        <div class="rich-body">
          <div class="chip-strip" style="margin:0">
            ${(card.highlights || []).map((h) => `<span class="meta-chip">✓ ${esc(h)}</span>`).join("")}
          </div>
        </div>
      </div>`;
    }

    if (card.type === "departures" || card.type === "route") {
      return `<div class="rich-card">
        <div class="rich-head">
          <div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div>
          <span class="pf-badge">${esc(card.duration)} • ${esc(card.distance_km)} km</span>
        </div>
        <div class="rich-body">
          <div class="svc-list">
            ${(card.services || []).map((s) => `
              <div class="svc-row">
                <div class="svc-main">
                  <div class="svc-name">${esc(s.service_type)} <span class="muted small">(${esc(s.bus_no)})</span></div>
                  <div class="svc-meta">${esc(s.platform)} • ₹${s.fare_inr} • ${s.available_seats} seats free</div>
                </div>
                <div class="svc-right">
                  <span class="time-badge">${esc(s.departure_time)}</span>
                  <button type="button" class="btn-outline btn-sm js-track-btn" data-route="${esc(card.route_id)}">Track</button>
                </div>
              </div>`).join("")}
          </div>
          ${card.note ? `<div class="rich-note">${esc(card.note)}</div>` : ""}
        </div>
      </div>`;
    }

    if (card.type === "fares") {
      return `<div class="rich-card">
        <div class="rich-head">
          <div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div>
        </div>
        <div class="rich-body">
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Service Class</th><th>Seating</th><th>Fare (₹)</th><th>Scheme</th></tr></thead>
              <tbody>
                ${(card.fares || []).map((f) => `
                  <tr>
                    <td><strong>${esc(f.service_type)}</strong></td>
                    <td>${esc(f.seating)}</td>
                    <td class="fare-num">₹${f.fare_inr}</td>
                    <td>${f.maha_lakshmi ? `<span class="free-badge">Maha Lakshmi FREE (Women)</span>` : `<span class="muted small">Standard</span>`}</td>
                  </tr>`).join("")}
              </tbody>
            </table>
          </div>
          ${card.note ? `<div class="rich-note">${esc(card.note)}</div>` : ""}
        </div>
      </div>`;
    }

    if (card.type === "last_bus") {
      return `<div class="rich-card">
        <div class="rich-head">
          <div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div>
          ${card.is_24x7 ? `<span class="pill-live" style="background:var(--primary-soft);color:var(--primary)">24/7 PUSHPAK</span>` : ""}
        </div>
        <div class="rich-body">
          <div class="freq-hero">
            <div class="freq-box"><span>Last Regular</span><strong style="font-size:0.9rem">${esc(card.last_regular)}</strong></div>
            <div class="freq-box"><span>First Bus</span><strong style="font-size:0.9rem">${esc(card.first_bus)}</strong></div>
            <div class="freq-box"><span>Platform</span><strong style="font-size:0.86rem">${esc(card.platform)}</strong></div>
          </div>
          <div class="svc-list">
            ${(card.alternatives || []).map((s) => `
              <div class="svc-row">
                <div class="svc-main">
                  <div class="svc-name">${esc(s.service_type)} <span class="muted small">(${esc(s.bus_no)})</span></div>
                  <div class="svc-meta">${esc(s.platform)} • ₹${s.fare_inr}</div>
                </div>
                <span class="time-badge">Next ${esc(s.departure_time)}</span>
              </div>`).join("")}
          </div>
          ${card.note ? `<div class="rich-note">${esc(card.note)}</div>` : ""}
        </div>
      </div>`;
    }

    if (card.type === "live_tracking") {
      return `<div class="rich-card">
        <div class="rich-head">
          <div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div>
          <button type="button" class="btn-primary btn-sm js-open-map" data-route="${esc(card.route_id)}">Open Live Map</button>
        </div>
        <div class="rich-body">
          ${(card.buses || []).map((b) => `
            <div class="track-card">
              <div class="svc-row" style="border:0;padding:0;background:transparent">
                <div><strong>${esc(b.service_type)}</strong> <span class="muted small">(${esc(b.bus_no)})</span></div>
                <span class="pill-soft" style="${b.delay_min > 2 ? "background:var(--accent-soft);color:#b45309" : ""}">${esc(b.status)}</span>
              </div>
              <div class="track-bar-bg"><div class="track-bar-fill" style="width:${b.progress_pct}%"></div></div>
              <div class="small muted">Passed <strong>${esc(b.last_checkpoint)}</strong> → Next: <strong>${esc(b.next_checkpoint)}</strong> (${b.progress_pct}%)</div>
              <div class="track-stats">
                <div class="stat-mini"><span>Arrival ETA</span><strong>${esc(b.eta_time)} (${b.eta_min}m)</strong></div>
                <div class="stat-mini"><span>Speed</span><strong>${b.speed_kmph} km/h</strong></div>
                <div class="stat-mini"><span>Remaining</span><strong>${b.remaining_km} km</strong></div>
                <div class="stat-mini"><span>Platform</span><strong>${esc(b.platform)}</strong></div>
              </div>
            </div>`).join("")}
        </div>
      </div>`;
    }

    if (card.type === "seats") {
      const sm = card.seat_map;
      const rowsHtml = [];
      for (let i = 0; i < sm.seats.length; i += 4) {
        const chunk = sm.seats.slice(i, i + 4);
        chunk.forEach((s, idx) => {
          if (idx === 2) rowsHtml.push(`<div class="aisle-gap">${Math.floor(i / 4) + 1}</div>`);
          rowsHtml.push(
            `<button type="button" class="seat-btn ${s.status === "booked" ? "booked" : ""} ${s.ladies ? "ladies" : ""}"
              data-svc="${esc(sm.service_id)}" data-seat="${s.seat_no}" ${s.status === "booked" ? "disabled" : ""}
              title="Seat ${s.seat_no} (${s.type}) — ${s.status}">
              ${s.seat_no}
            </button>`
          );
        });
      }
      return `<div class="rich-card" data-seat-card="${esc(sm.service_id)}">
        <div class="rich-head">
          <div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div>
          <span class="time-badge js-seat-count">${sm.available_seats} / ${sm.total_seats} FREE</span>
        </div>
        <div class="rich-body">
          <div class="seat-legend">
            <span><i class="s-avail"></i>Available (Click to Hold)</span>
            <span><i class="s-ladies"></i>Ladies Priority</span>
            <span><i class="s-booked"></i>Booked</span>
          </div>
          <div class="coach-grid">${rowsHtml.join("")}</div>
          <div class="rich-note" style="background:var(--info-soft);color:var(--info)">
            Instant Demo Hold updates the live SQLite seat count immediately. Official booking: <a href="https://tgsrtcbus.in" target="_blank" rel="noopener" style="color:inherit;font-weight:800">tgsrtcbus.in</a>
          </div>
        </div>
      </div>`;
    }

    if (card.type === "frequency") {
      return `<div class="rich-card">
        <div class="rich-head">
          <div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div>
          <span class="pf-badge">${esc(card.platform)}</span>
        </div>
        <div class="rich-body">
          <div class="freq-hero">
            <div class="freq-box"><span>Frequency</span><strong>Every ${card.frequency_min}m</strong></div>
            <div class="freq-box"><span>First Bus</span><strong>${esc(card.first_bus)}</strong></div>
            <div class="freq-box"><span>Last Bus</span><strong>${esc(card.last_bus)}</strong></div>
          </div>
          <div class="svc-list">
            ${(card.services || []).map((s) => `
              <div class="svc-row">
                <div class="svc-main">
                  <div class="svc-name">${esc(s.service_type)}</div>
                  <div class="svc-meta">${esc(s.bus_no)} • ₹${s.fare_inr}</div>
                </div>
                <span class="time-badge">${esc(s.departure_time)}</span>
              </div>`).join("")}
          </div>
          ${card.note ? `<div class="rich-note">${esc(card.note)}</div>` : ""}
        </div>
      </div>`;
    }

    if (card.type === "contacts") {
      return `<div class="rich-card">
        <div class="rich-head">
          <div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div>
        </div>
        <div class="rich-body">
          <div class="contact-grid">
            ${(card.contacts || []).map((c) => {
              const href =
                c.type === "email" ? `mailto:${c.number}` :
                c.type === "web" ? `https://${c.number}` :
                `tel:${c.number.split("/")[0].replace(/\s+/g, "")}`;
              const label = STATE.lang === "te" ? c.category_te : c.category_en;
              return `<div class="contact-tile ${c.type === "emergency" ? "emergency" : ""}">
                <span class="small muted">${esc(label)}</span>
                <a href="${esc(href)}" ${c.type === "web" ? 'target="_blank" rel="noopener"' : ""}>${esc(c.number)}</a>
                <span class="small muted">${esc(c.hours)}</span>
              </div>`;
            }).join("")}
          </div>
        </div>
      </div>`;
    }

    if (card.type === "nearest_stops") {
      return `<div class="rich-card">
        <div class="rich-head"><div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div></div>
        <div class="rich-body"><div class="svc-list">
          ${(card.stops || []).map((s) => `
            <div class="svc-row">
              <div class="svc-main">
                <div class="svc-name">${esc(STATE.lang === "te" ? s.name_te : s.name_en)}</div>
                <div class="svc-meta">${esc(s.city)} • ${s.platforms} platforms</div>
              </div>
              <span class="time-badge">${s.distance_km} km (~${s.eta_min}m)</span>
            </div>`).join("")}
        </div></div>
      </div>`;
    }

    if (card.type === "help") {
      return `<div class="rich-card">
        <div class="rich-head"><div><div class="rich-title">${esc(card.title)}</div><div class="rich-sub">${esc(card.subtitle)}</div></div></div>
        <div class="rich-body"><div class="chip-strip" style="margin:0">
          ${(card.suggestions || []).map((s) => `<button type="button" class="chip-btn js-suggest">${esc(s)}</button>`).join("")}
        </div></div>
      </div>`;
    }
    return "";
  }

  function appendUserMsg(text) {
    const row = document.createElement("div");
    row.className = "msg-row user";
    row.innerHTML = `<div class="msg-bubble"><p class="msg-text">${esc(text)}</p></div>`;
    $("#chatMessages").appendChild(row);
    $("#chatMessages").scrollTop = $("#chatMessages").scrollHeight;
  }

  function appendBotMsg(res) {
    const row = document.createElement("div");
    row.className = "msg-row bot";
    const confPct = Math.round((res.confidence || 0.8) * 100);
    const isLive = String(res.source || "").startsWith("reclaim_live");
    const liveOptionsHtml =
      res.card && res.card.live_options && res.card.live_options.length
        ? `<div class="rich-card" style="border-color:var(--primary)">
            <div class="rich-head" style="background:var(--primary-soft)">
              <div><div class="rich-title" style="color:var(--primary)">● Real-Time GTFS Departures (reclaim.city)</div><div class="rich-sub">Live timetable &amp; route planning across 7,881 TGSRTC routes</div></div>
              ${res.card.map_url ? `<a href="${esc(res.card.map_url)}" target="_blank" rel="noopener" class="btn-primary btn-sm" style="text-decoration:none">Open on Map ↗</a>` : ""}
            </div>
            <div class="rich-body"><div class="svc-list">
              ${res.card.live_options.map((o) => `
                <div class="svc-row">
                  <div class="svc-main">
                    <div class="svc-name">${esc(o.service_type)}</div>
                    <div class="svc-meta">Board: ${esc(o.platform)} • Arrives ${esc(o.arrival_time)} • ${esc(o.available_seats)}</div>
                  </div>
                  <span class="time-badge">${esc(o.departure_time)}</span>
                </div>`).join("")}
            </div></div>
          </div>`
        : "";
    row.innerHTML = `
      <div class="msg-avatar" aria-hidden="true">🚌</div>
      <div class="msg-bubble">
        <p class="msg-text">${esc(res.reply)}</p>
        ${liveOptionsHtml}
        ${renderCard(res.card)}
        <div class="msg-footer">
          <div class="meta-chips">
            ${isLive ? `<span class="meta-chip" style="background:var(--primary-soft);color:var(--primary)">● LIVE GTFS-RT</span>` : ""}
            <span class="meta-chip">Intent: ${esc(res.intent)}</span>
            <span class="meta-chip">${confPct}% conf</span>
            <span class="meta-chip">${res.latency_ms ?? 0} ms</span>
            <span class="meta-chip">${esc(res.source)}</span>
            ${res.live_map_url ? `<a href="${esc(res.live_map_url)}" target="_blank" rel="noopener" class="meta-chip" style="color:var(--primary);text-decoration:none">Map ↗</a>` : ""}
          </div>
          <div class="speak-group">
            <button type="button" class="speak-btn js-speak-btn">🔊 Speak</button>
            <button type="button" class="speak-mini-lang js-speak-lang" data-vlang="te" title="Speak in Telugu">తె</button>
            <button type="button" class="speak-mini-lang js-speak-lang" data-vlang="en" title="Speak in English">EN</button>
            <button type="button" class="speak-mini-lang js-speak-lang" data-vlang="hi" title="Speak in Hindi">हि</button>
          </div>
        </div>
      </div>`;

    row.querySelector(".js-speak-btn").addEventListener("click", () => {
      speakText(res.tts_text || res.reply, res.lang);
    });
    row.querySelectorAll(".js-speak-lang").forEach((btn) =>
      btn.addEventListener("click", () => {
        speakText(res.tts_text || res.reply, btn.dataset.vlang, true);
      })
    );
    row.querySelectorAll(".js-suggest").forEach((b) =>
      b.addEventListener("click", () => sendChat(b.textContent))
    );
    row.querySelectorAll(".js-track-btn, .js-open-map").forEach((b) =>
      b.addEventListener("click", () => {
        const match = STATE.liveBuses.find((x) => x.route_id === b.dataset.route);
        if (match) STATE.selectedBusId = match.bus_id;
        switchTab("map");
      })
    );
    row.querySelectorAll(".seat-btn:not(:disabled)").forEach((btn) => {
      btn.addEventListener("click", () => handleSeatHold(btn, row));
    });

    $("#chatMessages").appendChild(row);
    $("#chatMessages").scrollTop = $("#chatMessages").scrollHeight;
    if (STATE.autoSpeak) {
      speakText(res.tts_text || res.reply, res.lang);
    }
  }

  async function handleSeatHold(btn, row) {
    const svcId = btn.dataset.svc;
    const seatNo = Number(btn.dataset.seat);
    try {
      const resp = await fetch("/api/bookings/hold", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ service_id: svcId, seat_no: seatNo, passenger_name: "Demo Passenger" }),
      });
      const data = await resp.json();
      if (!data.ok) {
        toast(data.error || "Could not hold seat");
        return;
      }
      btn.classList.add("booked");
      btn.disabled = true;
      const badge = row.querySelector(".js-seat-count");
      if (badge && data.seat_map) {
        badge.textContent = `${data.seat_map.available_seats} / ${data.seat_map.total_seats} FREE`;
      }
      toast(`Seat #${seatNo} held! Demo PNR: ${data.pnr}`);
    } catch (_) {
      toast("Seat holds require Online mode.");
    }
  }

  async function sendChat(rawText) {
    const text = (rawText || "").trim();
    if (!text) return;
    $("#chatInput").value = "";
    appendUserMsg(text);

    if (STATE.simulateOffline || !navigator.onLine) {
      const offRes = window.OfflineTGSRTC.query(text, STATE.lang);
      appendBotMsg(offRes);
      return;
    }

    try {
      const resp = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: text,
          lang: STATE.lang,
          lat: STATE.userCoords.lat,
          lon: STATE.userCoords.lon,
          use_gemini: true,
        }),
      });
      if (!resp.ok) throw new Error("Server error");
      const data = await resp.json();
      appendBotMsg(data);
    } catch (_) {
      // Seamless automatic offline fallback
      const offRes = window.OfflineTGSRTC.query(text, STATE.lang);
      appendBotMsg(offRes);
      toast("Switched to cached Offline Mode automatically.");
    }
  }

  async function loadStopTicker(lat, lon, stopName) {
    const ticker = $("#liveNearbyTicker");
    if (!ticker) return;
    ticker.innerHTML = `<span class="muted small">Fetching live TGSRTC buses near ${esc(stopName)} (${Number(lat).toFixed(5)}, ${Number(lon).toFixed(5)})…</span>`;
    try {
      const resp = await fetch(`/api/live/reclaim/buses?lat=${lat}&lon=${lon}&radius_m=5000&limit=12`);
      const data = await resp.json();
      const buses = data.buses || [];
      if (!buses.length) {
        ticker.innerHTML = `<span class="muted small">No active GPS buses reported within 5 km of ${esc(stopName)} right now.</span>`;
        return;
      }
      ticker.innerHTML =
        `<span class="strip-label" style="flex-shrink:0">● ${data.matched || buses.length} live within 5 km:</span>` +
        buses
          .map(
            (b) =>
              `<button type="button" class="live-bus-pill js-ticker-bus" data-bus="${esc(b.bus)}" title="Click to track ${esc(b.bus)} on live map">
                <i class="b-dot"></i>
                <span>${esc(b.bus)}</span>
                <span style="opacity:0.75">${b.route ? esc(b.route) + " • " : ""}${b.speed_kmh ?? 0} km/h • ${b.distance_m ? Math.round(b.distance_m) + "m" : ""}</span>
              </button>`
          )
          .join("");
      ticker.querySelectorAll(".js-ticker-bus").forEach((btn) =>
        btn.addEventListener("click", () => {
          const busReg = btn.dataset.bus;
          const url = `https://maps.reclaim.city/tgsrtc/b/${encodeURIComponent(busReg)}`;
          const frame = $("#reclaimMapFrame");
          if (frame) {
            frame.dataset.src = url;
            frame.setAttribute("src", url);
          }
          $("#liveBusLookupInput").value = busReg;
          $("#openFullscreenMapLink").setAttribute("href", url);
          $("#mapUpdated").textContent = `Tracking live bus ${busReg} on maps.reclaim.city/tgsrtc`;
          toast(`Locked live map onto bus ${busReg}`);
        })
      );
    } catch (_) {
      ticker.innerHTML = `<span class="muted small">Live bus telemetry unavailable offline — switch to Offline SVG Map.</span>`;
    }
  }

  function syncMapSource() {
    const forceOffline = STATE.simulateOffline || !navigator.onLine;
    const useReclaim = STATE.mapSource === "reclaim" && !forceOffline;
    $("#srcReclaimBtn").classList.toggle("active", useReclaim);
    $("#srcOfflineBtn").classList.toggle("active", !useReclaim);
    $("#reclaimMapWrap").classList.toggle("hidden", !useReclaim);
    $("#offlineMapWrap").classList.toggle("hidden", useReclaim);
    const strip = $("#liveStopStrip");
    if (strip) strip.classList.toggle("hidden", !useReclaim);
    if (useReclaim) {
      const frame = $("#reclaimMapFrame");
      if (frame && frame.getAttribute("src") !== frame.dataset.src) {
        frame.setAttribute("src", frame.dataset.src);
      }
      $("#mapUpdated").textContent = `Pinned stop: ${STATE.pinnedStop.name} (${STATE.pinnedStop.lat.toFixed(5)}, ${STATE.pinnedStop.lon.toFixed(5)}) • maps.reclaim.city/tgsrtc`;
      loadStopTicker(STATE.pinnedStop.lat, STATE.pinnedStop.lon, STATE.pinnedStop.name);
    } else {
      renderMap();
      renderFleetList();
      $("#mapUpdated").textContent = forceOffline
        ? "Offline Mode active — switched automatically to built-in Telangana SVG map"
        : "Built-in offline simulated Telangana corridor tracker (23 animated buses)";
    }
  }

  /* ================= LIVE SVG MAP (OFFLINE FALLBACK) ================= */
  function project(lat, lon) {
    const w = 820, h = 480, pad = 42;
    const bounds =
      STATE.mapView === "city"
        ? { minLat: 17.20, maxLat: 17.66, minLon: 78.34, maxLon: 78.62 }
        : { minLat: 16.40, maxLat: 18.75, minLon: 77.90, maxLon: 80.78 };
    const x = pad + ((lon - bounds.minLon) / (bounds.maxLon - bounds.minLon)) * (w - pad * 2);
    const y = h - pad - ((lat - bounds.minLat) / (bounds.maxLat - bounds.minLat)) * (h - pad * 2);
    return { x, y };
  }

  function filteredLiveBuses() {
    if (STATE.mapCategory === "all") return STATE.liveBuses;
    return STATE.liveBuses.filter((b) => b.category === STATE.mapCategory);
  }

  function renderMap() {
    const svg = $("#liveMapSvg");
    if (!svg) return;
    const lines = [];
    const nodes = new Map();
    const visibleBuses = filteredLiveBuses();

    // Subtle grid backdrop
    for (let x = 80; x < 820; x += 80) lines.push(`<line x1="${x}" y1="0" x2="${x}" y2="480" stroke="currentColor" stroke-opacity="0.06" />`);
    for (let y = 60; y < 480; y += 60) lines.push(`<line x1="0" y1="${y}" x2="820" y2="${y}" stroke="currentColor" stroke-opacity="0.06" />`);

    const selBus = visibleBuses.find((b) => b.bus_id === STATE.selectedBusId) || visibleBuses[0];
    const activeRouteIds = new Set(visibleBuses.map((b) => b.route_id));

    Object.entries(STATE.corridors).forEach(([routeId, pts]) => {
      if (STATE.mapCategory !== "all" && !activeRouteIds.has(routeId)) return;
      const isSelected = selBus && selBus.route_id === routeId;
      const d = pts
        .map((p, idx) => {
          const { x, y } = project(p.lat, p.lon);
          nodes.set(p.name, { ...p, x, y });
          return `${idx === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
        })
        .join(" ");
      lines.push(
        `<path d="${d}" fill="none" stroke="${isSelected ? "#0f6b47" : "#64748b"}" stroke-width="${isSelected ? 4.5 : 2.1}" stroke-opacity="${isSelected ? 0.9 : 0.32}" stroke-linecap="round" stroke-linejoin="round" />`
      );
    });

    const nodeMarks = [];
    nodes.forEach((p) => {
      if (p.x < 10 || p.x > 810 || p.y < 10 || p.y > 470) return;
      const label = STATE.lang === "te" ? p.name_te : p.name;
      nodeMarks.push(`
        <g>
          <circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="4.2" fill="#1e293b" stroke="#fff" stroke-width="1.4"/>
          <text x="${(p.x + 6).toFixed(1)}" y="${(p.y + 4).toFixed(1)}" font-size="10.2" font-weight="600" fill="currentColor" opacity="0.82">${esc(label)}</text>
        </g>`);
    });

    const busMarks = visibleBuses.map((b) => {
      const { x, y } = project(b.lat, b.lon);
      if (x < -20 || x > 840 || y < -20 || y > 500) return "";
      const active = selBus && b.bus_id === selBus.bus_id;
      const color = b.delay_min > 2 ? "#d97706" : b.category === "local_city" ? "#1d4ed8" : b.category === "airport" ? "#b45309" : "#0f6b47";
      return `
        <g class="js-bus-marker" data-bus="${esc(b.bus_id)}" style="cursor:pointer">
          ${active ? `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="19" fill="${color}" fill-opacity="0.22"/>` : ""}
          <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${active ? 11.5 : 8.5}" fill="${color}" stroke="#fff" stroke-width="2.2"/>
          <text x="${x.toFixed(1)}" y="${(y + 3.5).toFixed(1)}" font-size="8.8" text-anchor="middle" fill="#fff" font-weight="800">B</text>
          ${active ? `<rect x="${(x - 54).toFixed(1)}" y="${(y - 34).toFixed(1)}" width="108" height="19" rx="6" fill="#102019"/>
          <text x="${x.toFixed(1)}" y="${(y - 21).toFixed(1)}" font-size="9.5" text-anchor="middle" fill="#fff" font-weight="700">${esc(b.bus_no)} • ${b.eta_min}m</text>` : ""}
        </g>`;
    });

    svg.innerHTML = lines.join("") + nodeMarks.join("") + busMarks.join("");
    svg.querySelectorAll(".js-bus-marker").forEach((m) =>
      m.addEventListener("click", () => {
        STATE.selectedBusId = m.dataset.bus;
        renderMap();
        renderFleetList();
      })
    );
  }

  function renderFleetList() {
    const visible = filteredLiveBuses();
    $("#liveFleetCount").textContent = `${visible.length} LIVE`;
    $("#fleetList").innerHTML = visible
      .map(
        (b) => `
      <div class="fleet-item ${b.bus_id === STATE.selectedBusId ? "selected" : ""}" data-bus="${esc(b.bus_id)}">
        <div class="fleet-top">
          <span>${esc(STATE.lang === "te" ? b.label_te : b.label)}</span>
          <span class="pill-soft" style="${b.delay_min > 2 ? "background:var(--accent-soft);color:#b45309" : ""}">${esc(b.eta_time)}</span>
        </div>
        <div class="fleet-sub">${esc(b.service_type)} • ${esc(b.bus_no)}</div>
        <div class="fleet-sub">Next: <strong>${esc(STATE.lang === "te" ? b.next_checkpoint_te : b.next_checkpoint)}</strong></div>
        <div class="fleet-metrics">
          <span>${b.speed_kmph} km/h</span>
          <span>${b.seats_free} seats free</span>
          <span>${b.eta_min} min ETA</span>
        </div>
      </div>`
      )
      .join("");
    $$(".fleet-item").forEach((el) =>
      el.addEventListener("click", () => {
        STATE.selectedBusId = el.dataset.bus;
        renderMap();
        renderFleetList();
      })
    );
  }

  /* ================= ALL BUSES DIRECTORY ================= */
  async function loadDirectory() {
    const params = new URLSearchParams({
      q: STATE.dirQuery,
      category: STATE.dirCategory,
      zone: STATE.dirZone,
      limit: "200",
    });
    try {
      const resp = await fetch(`/api/directory?${params.toString()}`);
      const data = await resp.json();
      const zoneSel = $("#dirZoneSelect");
      if (zoneSel.options.length <= 1 && data.zones) {
        data.zones.forEach((z) => {
          const opt = document.createElement("option");
          opt.value = z;
          opt.textContent = z;
          zoneSel.appendChild(opt);
        });
      }
      $("#dirCountPill").textContent = `${data.count} Routes • ${data.total_stops} Stops`;
      const catLabels = {
        local_city: "Local City",
        metro_express: "Metro Express",
        airport: "Pushpak Airport",
        district: "District",
        ac_luxury: "AC / Luxury",
        interstate: "Inter-State",
      };
      $("#dirGrid").innerHTML = (data.items || [])
        .map(
          (d) => `
        <div class="dir-card">
          <div class="dir-head">
            <span class="route-badge ${esc(d.category)}">${esc(d.route_no)}</span>
            <span class="pill-soft">${esc(catLabels[d.category] || d.category)}</span>
          </div>
          <div class="dir-title">${esc(d.service_name)}</div>
          <div class="dir-via">${esc(d.bus_type)} • ${esc(d.zone)}<br/>Via: ${esc(d.via)}</div>
          <div class="dir-meta">
            <span class="fare-num">₹${d.fare_inr}</span>
            <span class="meta-chip">Every ${d.freq_min}m</span>
            <span class="meta-chip">${esc(d.first_bus)}–${esc(d.last_bus)}</span>
            ${d.maha_lakshmi ? `<span class="free-badge">Maha Lakshmi FREE</span>` : ""}
          </div>
          <div class="dir-actions">
            <button type="button" class="btn-primary btn-sm js-dir-ask" data-q="${esc(d.route_no)}">Ask AI</button>
            ${d.live_route_id ? `<button type="button" class="btn-outline btn-sm js-dir-track" data-route="${esc(d.live_route_id)}">Track Live</button>` : ""}
          </div>
        </div>`
        )
        .join("") || `<div class="muted">No matching routes found. Try searching for a town name, district, or bus number like 10H, 218, or Adilabad.</div>`;

      $$(".js-dir-ask").forEach((b) =>
        b.addEventListener("click", () => {
          switchTab("chat");
          sendChat(b.dataset.q);
        })
      );
      $$(".js-dir-track").forEach((b) =>
        b.addEventListener("click", () => {
          const m = STATE.liveBuses.find((x) => x.route_id === b.dataset.route);
          if (m) STATE.selectedBusId = m.bus_id;
          STATE.mapCategory = "all";
          switchTab("map");
        })
      );
    } catch (_) {
      $("#dirGrid").innerHTML = `<div class="rich-note">Offline: Connect to server to search the full 33-district directory.</div>`;
    }
  }

  async function initLiveTelemetry() {
    try {
      const resp = await fetch("/api/buses/live");
      const data = await resp.json();
      STATE.liveBuses = data.buses || [];
      STATE.corridors = data.corridors || {};
      renderFleetList();
      renderMap();
    } catch (_) {}

    if ("EventSource" in window && !STATE.sse) {
      const es = new EventSource("/api/buses/live/stream");
      STATE.sse = es;
      es.onmessage = (ev) => {
        try {
          const payload = JSON.parse(ev.data);
          if (payload.buses) {
            STATE.liveBuses = payload.buses;
            if (STATE.tab === "map" && (STATE.mapSource === "offline" || STATE.simulateOffline || !navigator.onLine)) {
              renderMap();
              renderFleetList();
              if (payload.buses[0]) {
                $("#mapUpdated").textContent = `Offline SVG SSE active • Updated ${payload.buses[0].updated_at}`;
              }
            }
          }
        } catch (_) {}
      };
    }
  }

  /* ================= GPS NEAREST STOPS ================= */
  async function loadNearby(lat, lon, label) {
    STATE.userCoords = { lat, lon };
    const box = $("#nearbyResults");
    box.dataset.loaded = "1";
    box.innerHTML = `<div class="muted">Finding nearest live TGSRTC bus stops near ${esc(label)}…</div>`;
    let liveCards = "";
    try {
      const lr = await fetch(`/api/live/reclaim/stops?lat=${lat}&lon=${lon}&limit=4`);
      if (lr.ok) {
        const ldata = await lr.json();
        const stops = ldata.stops || [];
        if (stops.length) {
          liveCards = stops
            .map(
              (s) => `
            <div class="stop-card" style="border-color:var(--primary)">
              <div class="stop-head">
                <div>
                  <span class="pill-soft" style="margin-bottom:4px;display:inline-block">● LIVE GTFS STOP</span><br/>
                  <strong>${esc(s.name)}</strong>
                  <div class="small muted">Routes: ${esc((s.routes || []).join(", ") || "Local / Express")}</div>
                </div>
                <span class="stop-dist">${s.walk_m != null ? Math.round(s.walk_m) + " m" : "Live"}</span>
              </div>
              <div class="row-gap">
                <button type="button" class="btn-primary btn-sm js-pin-live-stop" data-lat="${s.lat}" data-lon="${s.lon}" data-name="${esc(s.name)}">Live Map ↗</button>
                <button type="button" class="btn-outline btn-sm js-ask-stop" data-stop="${esc(s.name)}">Ask AI</button>
              </div>
            </div>`
            )
            .join("");
        }
      }
    } catch (_) {}

    try {
      const resp = await fetch(`/api/stops/nearest?lat=${lat}&lon=${lon}&limit=6`);
      const data = await resp.json();
      const hubCards = (data.stops || [])
        .map(
          (s) => `
        <div class="stop-card">
          <div class="stop-head">
            <div>
              <strong>${esc(STATE.lang === "te" ? s.name_te : s.name_en)}</strong>
              <div class="small muted">${esc(s.city)} • ${s.platforms} platforms</div>
            </div>
            <span class="stop-dist">${s.distance_km} km</span>
          </div>
          <div class="small muted">ETA: ~${s.eta_min} min (${s.mode}) • ${esc(s.amenities)}</div>
          <button type="button" class="btn-outline btn-sm js-ask-stop" data-stop="${esc(s.name_en)}">
            Ask next bus from ${esc(s.code)}
          </button>
        </div>`
        )
        .join("");
      box.innerHTML = liveCards + hubCards;
      box.querySelectorAll(".js-ask-stop").forEach((b) =>
        b.addEventListener("click", () => {
          switchTab("chat");
          sendChat(`When is the next bus from ${b.dataset.stop}?`);
        })
      );
      box.querySelectorAll(".js-pin-live-stop").forEach((b) =>
        b.addEventListener("click", () => {
          const sLat = Number(b.dataset.lat);
          const sLon = Number(b.dataset.lon);
          const sName = b.dataset.name;
          STATE.pinnedStop = { lat: sLat, lon: sLon, name: sName };
          const url = `https://maps.reclaim.city/tgsrtc/?stop=${sLat.toFixed(5)},${sLon.toFixed(5)}`;
          const frame = $("#reclaimMapFrame");
          if (frame) {
            frame.dataset.src = url;
            frame.setAttribute("src", url);
          }
          $("#openFullscreenMapLink").setAttribute("href", url);
          STATE.mapSource = "reclaim";
          switchTab("map");
        })
      );
    } catch (_) {
      box.innerHTML = liveCards || `<div class="rich-note">Offline: Unable to query live GPS endpoint.</div>`;
    }
  }

  /* ================= BOT SIMULATOR ================= */
  function appendBotSim(text, isOut) {
    const div = document.createElement("div");
    div.className = `bot-msg ${isOut ? "out" : "in"}`;
    div.textContent = text;
    $("#botMessages").appendChild(div);
    $("#botMessages").scrollTop = $("#botMessages").scrollHeight;
  }

  async function sendBotSim(text) {
    const q = (text || "").trim();
    if (!q) return;
    $("#botInput").value = "";
    appendBotSim(q, true);
    const endpoint = `/api/webhook/${STATE.botPlatform}`;
    try {
      const payload =
        STATE.botPlatform === "telegram"
          ? { message: { chat: { id: 98481234 }, text: q }, lang: STATE.lang }
          : { from: "919848001234", text: q, lang: STATE.lang };
      const resp = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      $("#webhookJson").textContent = JSON.stringify(data, null, 2);
      const replyText = STATE.botPlatform === "telegram" ? data.text : data.text && data.text.body;
      appendBotSim(replyText || "OK", false);
    } catch (_) {
      appendBotSim("Webhook endpoint offline.", false);
    }
  }

  /* ================= BENCHMARKS ================= */
  async function loadBenchmarks(refresh) {
    try {
      const resp = await fetch(`/api/evaluation${refresh ? "?refresh=1" : ""}`);
      const r = await resp.json();
      $("#benchSubtitle").textContent = `${r.model_name} • ${r.total_cases} queries • Generated ${r.generated_at}`;
      $("#benchKpis").innerHTML = `
        <div class="kpi-card"><div class="kpi-label">Intent Accuracy</div><div class="kpi-val">${r.intent_accuracy_pct}%</div><div class="kpi-sub">${r.total_cases} EN / TE / Tenglish queries</div></div>
        <div class="kpi-card"><div class="kpi-label">Entity Extraction</div><div class="kpi-val">${r.entity_dest_accuracy_pct}%</div><div class="kpi-sub">Destination stop resolution</div></div>
        <div class="kpi-card"><div class="kpi-label">Avg Latency</div><div class="kpi-val">${r.avg_latency_ms} ms</div><div class="kpi-sub">Local Hybrid NLP speed</div></div>
        <div class="kpi-card"><div class="kpi-label">P50 / P95 Latency</div><div class="kpi-val">${r.p50_latency_ms} / ${r.p95_latency_ms}</div><div class="kpi-sub">Milliseconds (real benchmark)</div></div>`;

      $("#langBars").innerHTML = Object.entries(r.by_language || {})
        .map(
          ([k, v]) => `
        <div class="bar-row">
          <div class="bar-head"><span>${esc(k.toUpperCase())}</span><span>${v.accuracy_pct}% (${v.correct}/${v.total})</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:${v.accuracy_pct}%"></div></div>
        </div>`
        )
        .join("");

      $("#scenarioBars").innerHTML = Object.entries(r.by_scenario || {})
        .map(
          ([k, v]) => `
        <div class="bar-row">
          <div class="bar-head"><span>${esc(k)}</span><span>${v.accuracy_pct}% (${v.correct}/${v.total})</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:${v.accuracy_pct}%"></div></div>
        </div>`
        )
        .join("");

      const tbody = $("#benchTable tbody");
      tbody.innerHTML = (r.sample_cases || [])
        .map(
          (c) => `
        <tr>
          <td>${esc(c.query)}</td>
          <td><span class="meta-chip">${esc(c.lang)}</span></td>
          <td>${esc(c.expected_intent)} → <strong>${esc(c.predicted_intent)}</strong></td>
          <td>${esc(c.predicted_dest || "—")}</td>
          <td>${Math.round(c.confidence * 100)}%</td>
          <td>${c.latency_ms} ms</td>
        </tr>`
        )
        .join("");
      if (refresh) toast("Evaluation completed & saved to evaluation_report.json");
    } catch (_) {
      toast("Unable to load benchmark report.");
    }
  }

  /* ================= OFFLINE BUNDLE & INIT ================= */
  async function syncOfflineBundle() {
    try {
      const resp = await fetch("/api/offline-bundle");
      const bundle = await resp.json();
      window.OfflineTGSRTC.saveBundle(bundle);
      $("#cacheStatusText").textContent = `Cached ${bundle.stops.length} stops, ${bundle.routes.length} routes & helplines (${bundle.generated_at}).`;
    } catch (_) {
      const existing = window.OfflineTGSRTC.loadBundle();
      $("#cacheStatusText").textContent = existing ? `Using cached bundle from ${existing.generated_at}.` : "No offline cache available yet.";
    }
  }

  function refreshVoiceStatus() {
    if (!("speechSynthesis" in window)) {
      $("#voiceCheckText").textContent = "Speech synthesis not supported in this browser.";
      return;
    }
    const vs = window.speechSynthesis.getVoices();
    const hasEn = vs.some((v) => v.lang.toLowerCase().startsWith("en"));
    const hasTe = vs.some((v) => v.lang.toLowerCase().startsWith("te"));
    $("#voiceCheckText").textContent = `Detected ${vs.length} voices • English: ${hasEn ? "Ready ✓" : "Fallback"} • Telugu (te-IN): ${hasTe ? "Ready ✓" : "Not installed in OS (falls back gracefully)"}`;
  }

  async function init() {
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    }
    applyLanguage();

    // Navigation tabs
    $$(".nav-tab").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));

    // Language toggle
    $$(".lang-btn").forEach((b) =>
      b.addEventListener("click", () => {
        STATE.lang = b.dataset.lang;
        applyLanguage();
      })
    );

    // Theme toggle
    $("#themeBtn").addEventListener("click", () => {
      const html = document.documentElement;
      html.dataset.theme = html.dataset.theme === "dark" ? "light" : "dark";
    });

    // Chat handlers
    $("#chatForm").addEventListener("submit", (e) => {
      e.preventDefault();
      sendChat($("#chatInput").value);
    });
    $("#micBtn").addEventListener("click", toggleVoiceInput);
    $("#stopVoiceBtn").addEventListener("click", () => STATE.recognition && STATE.recognition.stop());
    $("#clearChatBtn").addEventListener("click", () => {
      $("#chatMessages").innerHTML = "";
      appendBotMsg({
        reply: STATE.lang === "te"
          ? "నమస్కారం! కొత్త సంభాషణ ప్రారంభమైంది. మీ బస్సు ప్రశ్న అడగండి!"
          : "Namaskaram! Fresh conversation started. Ask me anything about TGSRTC buses!",
        intent: "greeting", confidence: 1.0, latency_ms: 0.4, source: "local_nlp", lang: STATE.lang,
        card: {
          type: "welcome",
          title: STATE.lang === "te" ? "TGSRTC మిత్ర AI" : "TGSRTC Mithra AI",
          subtitle: STATE.lang === "te" ? "24/7 తెలుగు & ఇంగ్లీష్ బస్సు సహాయకుడు" : "24/7 Telugu & English Bus Enquiry Assistant",
          highlights: ["Next bus & platforms", "Multi-tier fares + Maha Lakshmi", "Live tracking & seat hold"],
        },
      });
    });

    $("#autoSpeakToggle").addEventListener("change", (e) => (STATE.autoSpeak = e.target.checked));
    $("#largeTextToggle").addEventListener("change", (e) => document.body.classList.toggle("large-text", e.target.checked));
    if ($("#voiceLangSelect")) {
      $("#voiceLangSelect").addEventListener("change", (e) => {
        STATE.voiceLangPref = e.target.value;
        toast(`Voice-over language set to: ${e.target.options[e.target.selectedIndex].text}`);
      });
    }
    if ($("#voiceRateSelect")) {
      $("#voiceRateSelect").addEventListener("change", (e) => {
        STATE.voiceRate = Number(e.target.value) || 1.0;
      });
    }
    if ($("#pauseVoiceOverBtn")) {
      $("#pauseVoiceOverBtn").addEventListener("click", togglePauseVoiceOver);
    }
    if ($("#stopVoiceOverBtn")) {
      $("#stopVoiceOverBtn").addEventListener("click", stopVoiceOver);
    }

    // Map Stop Pin Chips (Default: Lalitha Nagar X Road 17.32800, 78.52600)
    $$(".pin-chip").forEach((chip) =>
      chip.addEventListener("click", () => {
        $$(".pin-chip").forEach((c) => c.classList.toggle("active", c === chip));
        const lat = Number(chip.dataset.stopLat);
        const lon = Number(chip.dataset.stopLon);
        const name = chip.dataset.stopName;
        STATE.pinnedStop = { lat, lon, name };
        const url = `https://maps.reclaim.city/tgsrtc/?stop=${lat.toFixed(5)},${lon.toFixed(5)}`;
        STATE.mapSource = "reclaim";
        const frame = $("#reclaimMapFrame");
        if (frame) {
          frame.dataset.src = url;
          frame.setAttribute("src", url);
        }
        $("#openFullscreenMapLink").setAttribute("href", url);
        syncMapSource();
        toast(`Live map pinned to ${name}`);
      })
    );

    // Map source switch (Reclaim City Live vs Offline SVG)
    $$("[data-map-source]").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.mapSource = btn.dataset.mapSource;
        syncMapSource();
      })
    );
    $("#reloadReclaimBtn").addEventListener("click", () => {
      const frame = $("#reclaimMapFrame");
      if (frame) {
        frame.setAttribute("src", "about:blank");
        setTimeout(() => frame.setAttribute("src", frame.dataset.src), 80);
      }
      toast("Reloading live TGSRTC map…");
    });

    $("#liveBusLookupForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const raw = ($("#liveBusLookupInput").value || "").trim().toUpperCase().replace(/\s+/g, "");
      if (!raw) return;
      const url = `https://maps.reclaim.city/tgsrtc/b/${encodeURIComponent(raw)}`;
      STATE.mapSource = "reclaim";
      const frame = $("#reclaimMapFrame");
      if (frame) {
        frame.dataset.src = url;
        frame.setAttribute("src", url);
      }
      $("#openFullscreenMapLink").setAttribute("href", url);
      syncMapSource();
      toast(`Tracking live bus ${raw} on maps.reclaim.city…`);
    });

    // Map view switch & category filters
    $$("[data-map-view]").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.mapView = btn.dataset.mapView;
        $$("[data-map-view]").forEach((b) => b.classList.toggle("active", b === btn));
        renderMap();
      })
    );
    $$(".map-cat").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.mapCategory = btn.dataset.mapCat;
        $$(".map-cat").forEach((b) => b.classList.toggle("active", b === btn));
        if (STATE.mapCategory === "local_city") {
          STATE.mapView = "city";
          $$("[data-map-view]").forEach((b) => b.classList.toggle("active", b.dataset.mapView === "city"));
        }
        renderMap();
        renderFleetList();
      })
    );

    // Bus Directory search & filters
    let dirDebounce = null;
    $("#dirSearch").addEventListener("input", (e) => {
      STATE.dirQuery = e.target.value;
      clearTimeout(dirDebounce);
      dirDebounce = setTimeout(loadDirectory, 150);
    });
    $("#dirZoneSelect").addEventListener("change", (e) => {
      STATE.dirZone = e.target.value;
      loadDirectory();
    });
    $$(".dir-cat").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.dirCategory = btn.dataset.dirCat;
        $$(".dir-cat").forEach((b) => b.classList.toggle("active", b === btn));
        loadDirectory();
      })
    );

    // Nearby GPS
    $("#locateMeBtn").addEventListener("click", () => {
      if (!navigator.geolocation) {
        toast("Geolocation unavailable — use a demo location chip below.");
        return;
      }
      navigator.geolocation.getCurrentPosition(
        (pos) => loadNearby(pos.coords.latitude, pos.coords.longitude, "Your Live GPS"),
        () => {
          toast("GPS permission denied — showing stops near Koti (Hyderabad).");
          loadNearby(17.3869, 78.4845, "Koti (Fallback)");
        },
        { timeout: 6000 }
      );
    });
    $$("[data-sim-loc]").forEach((b) =>
      b.addEventListener("click", () => {
        const [lat, lon, label] = b.dataset.simLoc.split(",");
        loadNearby(Number(lat), Number(lon), label);
      })
    );

    // Bot Simulator
    $$("[data-bot]").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.botPlatform = btn.dataset.bot;
        $$("[data-bot]").forEach((b) => b.classList.toggle("active", b === btn));
        const hdr = $("#phoneHeader");
        hdr.classList.toggle("wa", STATE.botPlatform === "whatsapp");
        hdr.classList.toggle("tg", STATE.botPlatform === "telegram");
        $("#botTitle").textContent =
          STATE.botPlatform === "whatsapp" ? "TGSRTC Mithra (WhatsApp)" : "TGSRTC Mithra Bot (Telegram)";
        $("#webhookEndpoint").textContent = `/api/webhook/${STATE.botPlatform}`;
      })
    );
    $("#botForm").addEventListener("submit", (e) => {
      e.preventDefault();
      sendBotSim($("#botInput").value);
    });
    $$("[data-bot-sample]").forEach((b) =>
      b.addEventListener("click", () => sendBotSim(b.dataset.botSample))
    );
    appendBotSim("Namaskaram! Welcome to TGSRTC Mithra Bot. Send any Telugu or English bus query to test our live webhook.", false);

    // Benchmarks
    $("#rerunEvalBtn").addEventListener("click", () => loadBenchmarks(true));

    // Settings Modal
    $("#settingsBtn").addEventListener("click", () => {
      refreshVoiceStatus();
      $("#settingsModal").classList.remove("hidden");
    });
    $("#closeSettingsBtn").addEventListener("click", () => $("#settingsModal").classList.add("hidden"));
    $("#settingsModal").addEventListener("click", (e) => {
      if (e.target.id === "settingsModal") $("#settingsModal").classList.add("hidden");
    });
    $("#simulateOfflineToggle").addEventListener("change", (e) => {
      STATE.simulateOffline = e.target.checked;
      updateConnPill();
      if (STATE.tab === "map") syncMapSource();
      toast(STATE.simulateOffline ? "Offline Mode Simulation ON" : "Back to Online Live Mode");
    });
    $("#saveGeminiBtn").addEventListener("click", async () => {
      const key = $("#geminiKeyInput").value.trim();
      const model = $("#geminiModelSelect").value;
      try {
        const resp = await fetch("/api/config/gemini", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ api_key: key, model }),
        });
        STATE.geminiStatus = await resp.json();
        $("#geminiStatusText").textContent = STATE.geminiStatus.enabled
          ? `Status: Gemini RAG Active (${STATE.geminiStatus.model}, ${STATE.geminiStatus.key_hint})`
          : "Status: Local Hybrid NLP Active";
        updateConnPill();
        toast(STATE.geminiStatus.enabled ? "Gemini RAG enabled for this session!" : "Switched to Local Hybrid NLP.");
      } catch (_) {
        toast("Failed to update Gemini config.");
      }
    });
    $("#testVoiceBtn").addEventListener("click", () =>
      speakText("Namaskaram! Welcome to Telangana RTC Mithra AI bus enquiry.", "en", true)
    );
    if ($("#testVoiceTeBtn")) {
      $("#testVoiceTeBtn").addEventListener("click", () =>
        speakText("నమస్కారం! తెలంగాణ ఆర్టీసీ మిత్ర ఏఐ బస్సు విచారణకు స్వాగతం.", "te", true)
      );
    }
    if ($("#testVoiceHiBtn")) {
      $("#testVoiceHiBtn").addEventListener("click", () =>
        speakText("नमस्कार! तेलंगाना आरटीसी मित्र एआई बस पूछताछ में आपका स्वागत है।", "hi", true)
      );
    }

    window.addEventListener("online", updateConnPill);
    window.addEventListener("offline", updateConnPill);

    // Initial welcome card
    appendBotMsg({
      reply: "Namaskaram! I am TGSRTC Mithra, your Telugu & English AI bus assistant. Tap any of the 8 quick scenarios on the left, type in English / తెలుగు / Tenglish, or click the microphone to speak!",
      intent: "greeting",
      confidence: 1.0,
      latency_ms: 0.5,
      source: "local_nlp",
      lang: "en",
      card: {
        type: "welcome",
        title: "TGSRTC Mithra AI • తెలుగు & English",
        subtitle: "Voice STT/TTS • Live Tracking • Offline PWA • Seat Hold • WhatsApp/Telegram Webhooks",
        highlights: [
          "Next bus & platform details",
          "Multi-tier fares + Maha Lakshmi FREE",
          "Live corridor GPS & seat reservation hold",
        ],
      },
    });

    // Check health + sync offline cache + start live map stream
    try {
      const h = await (await fetch("/api/health")).json();
      if (h.live_feed) {
        STATE.liveFeed = h.live_feed;
      }
      if (h.gemini) {
        STATE.geminiStatus = h.gemini;
        $("#geminiStatusText").textContent = h.gemini.enabled
          ? `Status: Gemini RAG Active (${h.gemini.model})`
          : "Status: Local Hybrid NLP Active";
      }
    } catch (_) {}
    updateConnPill();
    syncOfflineBundle();
    initLiveTelemetry();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
