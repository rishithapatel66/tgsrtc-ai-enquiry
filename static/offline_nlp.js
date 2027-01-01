/**
 * Client-side Offline Mode NLP Fallback.
 * Answers common TGSRTC queries directly from the cached localStorage bundle
 * when the backend or internet connection is unavailable.
 */
window.OfflineTGSRTC = (function () {
  const STORAGE_KEY = "tgsrtc_offline_bundle_v1";

  function saveBundle(bundle) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(bundle));
    } catch (_) {}
  }

  function loadBundle() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (_) {
      return null;
    }
  }

  function hasTelugu(text) {
    return /[\u0C00-\u0C7F]/.test(text || "");
  }

  function query(rawText, prefLang) {
    const start = performance.now();
    const bundle = loadBundle();
    const q = (rawText || "").toLowerCase();
    const isTe = hasTelugu(rawText) || prefLang === "te";

    if (!bundle) {
      return {
        reply: isTe
          ? "ఆఫ్‌లైన్ డేటా ఇంకా సేవ్ కాలేదు. కస్టమర్ కేర్: 040-69440000, 040-23450033."
          : "Offline schedule bundle not cached yet. Official TGSRTC helpline: 040-69440000 / 040-23450033.",
        tts_text: isTe ? "ఆఫ్‌లైన్ డేటా అందుబాటులో లేదు." : "Offline data is not cached yet.",
        intent: "customer_support",
        confidence: 0.7,
        source: "offline_cache",
        lang: isTe ? "te" : "en",
        latency_ms: Math.round((performance.now() - start) * 100) / 100,
        card: null,
      };
    }

    const pickRoute = (id) => (bundle.routes || []).find((r) => r.id === id);

    // 1. Customer Support
    if (/customer|helpline|number|phone|care|కస్టమర్|హెల్ప్|నంబర్|నెంబర్/.test(q)) {
      return {
        reply: isTe
          ? "[ఆఫ్‌లైన్] తెలంగాణ RTC కస్టమర్ కేర్ నంబర్లు: 040-69440000, 040-23450033. బస్ పాస్ హెల్ప్‌లైన్: 8008204216."
          : "[Offline Mode] Official TGSRTC Customer Care: 040-69440000 & 040-23450033. City Bus Pass Helpline: 8008204216.",
        intent: "customer_support",
        confidence: 0.96,
        source: "offline_cache",
        lang: isTe ? "te" : "en",
        latency_ms: Math.round((performance.now() - start) * 100) / 100,
        card: {
          type: "contacts",
          title: isTe ? "TGSRTC హెల్ప్‌లైన్ (ఆఫ్‌లైన్)" : "TGSRTC Helplines (Offline Cache)",
          subtitle: isTe ? "క్యాష్ చేసిన అధికారిక నంబర్లు" : "Served from local device cache",
          contacts: bundle.contacts || [],
        },
      };
    }

    // 2. Fare Hyderabad -> Nalgonda
    if (/fare|price|cost|dhara|ధర|ఛార్జీ|నల్గొండ|nalgonda/.test(q) && /fare|price|cost|dhara|ధర|ఛార్జీ/.test(q)) {
      const rId = /warangal|వరంగల్/.test(q) ? "R-WGL" : /khammam|ఖమ్మం/.test(q) ? "R-KHM" : "R-NLG";
      const r = pickRoute(rId) || pickRoute("R-NLG");
      const fares = (bundle.fares && bundle.fares[r.id]) || [];
      return {
        reply: isTe
          ? `[ఆఫ్‌లైన్] టికెట్ ధరలు (₹): ${fares.slice(0, 4).map((f) => `${f.service_type} ₹${f.fare_inr}`).join(", ")}.`
          : `[Offline Mode] Cached fares: ${fares.slice(0, 4).map((f) => `${f.service_type} ₹${f.fare_inr}`).join(", ")}.`,
        intent: "fare_enquiry",
        confidence: 0.92,
        source: "offline_cache",
        lang: isTe ? "te" : "en",
        latency_ms: Math.round((performance.now() - start) * 100) / 100,
        card: {
          type: "fares",
          title: isTe ? "టికెట్ ధరలు (ఆఫ్‌లైన్)" : "Cached Fare Comparison (Offline)",
          subtitle: `${r.distance_km} km • ${r.origin} → ${r.dest}`,
          route_id: r.id,
          fares,
          note: isTe ? r.alt_note_te : r.alt_note_en,
        },
      };
    }

    // 3. Airport Last Bus
    if (/airport|rgia|shamshabad|pushpak|ఎయిర్|పుష్పక్/.test(q)) {
      const r = pickRoute("R-RGIA");
      return {
        reply: isTe
          ? "[ఆఫ్‌లైన్] కోటీ నుండి చివరి సాధారణ బస్సు (251M) రాత్రి 10:30. పుష్పక్ AC బస్సులు (AA/AZ) 24/7 అందుబాటులో ఉంటాయి."
          : "[Offline Mode] Last regular bus (251M) from Koti to RGIA is at 10:30 PM. Pushpak Airport Liner AC (AA/AZ) runs 24/7.",
        intent: "last_bus",
        confidence: 0.93,
        source: "offline_cache",
        lang: isTe ? "te" : "en",
        latency_ms: Math.round((performance.now() - start) * 100) / 100,
        card: {
          type: "last_bus",
          title: isTe ? "చివరి బస్సు & పుష్పక్ 24/7 (ఆఫ్‌లైన్)" : "Last Bus & Pushpak 24/7 (Offline)",
          subtitle: "Koti → RGIA Airport",
          last_regular: "22:30 (10:30 PM) — City Bus 251M",
          is_24x7: true,
          first_bus: "00:00 (24/7)",
          platform: r.platform,
          alternatives: (bundle.services && bundle.services["R-RGIA"]) || [],
          note: isTe ? r.alt_note_te : r.alt_note_en,
        },
      };
    }

    // 4. Medchal Frequency
    if (/medchal|మెడ్చల్|frequency|ఫ్రీక్వెన్సీ|how often/.test(q)) {
      const r = pickRoute("R-MDL");
      return {
        reply: isTe
          ? `[ఆఫ్‌లైన్] సికింద్రాబాద్ నుండి మెడ్చల్ కు ప్రతి ${r.frequency_min} నిమిషాలకు బస్సులు ఉంటాయి. మొదటి బస్సు ${r.first_bus}, చివరి బస్సు ${r.last_bus}.`
          : `[Offline Mode] Secunderabad to Medchal buses run every ${r.frequency_min} mins. First: ${r.first_bus}, Last: ${r.last_bus}.`,
        intent: "bus_frequency",
        confidence: 0.91,
        source: "offline_cache",
        lang: isTe ? "te" : "en",
        latency_ms: Math.round((performance.now() - start) * 100) / 100,
        card: {
          type: "frequency",
          title: isTe ? "బస్ ఫ్రీక్వెన్సీ (ఆఫ్‌లైన్)" : "Cached Frequency (Offline)",
          subtitle: `Every ${r.frequency_min} mins`,
          route_id: r.id,
          frequency_min: r.frequency_min,
          first_bus: r.first_bus,
          last_bus: r.last_bus,
          platform: r.platform,
          services: (bundle.services && bundle.services["R-MDL"]) || [],
          note: isTe ? r.alt_note_te : r.alt_note_en,
        },
      };
    }

    // 5. Warangal Next Bus (or default cached route lookup)
    let rId = "R-WGL";
    if (/khammam|ఖమ్మం|kukatpally|కుకట్/.test(q)) rId = "R-KHM";
    else if (/karimnagar|కరీంనగర్/.test(q)) rId = "R-KMR";
    else if (/vijayawada|విజయవాడ/.test(q)) rId = "R-BZA";
    else if (/nalgonda|నల్గొండ/.test(q)) rId = "R-NLG";
    const r = pickRoute(rId);
    const svcs = (bundle.services && bundle.services[rId]) || [];
    const lead = svcs[0];
    return {
      reply: isTe
        ? `[ఆఫ్‌లైన్] ${r.dest} రూట్: ${lead ? `${lead.service_type} (${lead.bus_no}) - ${lead.platform}` : r.platform}. ప్రతి ${r.frequency_min} ని. కు ఒకసారి. మొదటి బస్సు ${r.first_bus}, చివరిది ${r.last_bus}.`
        : `[Offline Mode] Route ${r.origin} → ${r.dest}: ${lead ? `${lead.service_type} (${lead.bus_no}) from ${lead.platform}` : r.platform}. Frequency: every ${r.frequency_min} min (live GPS tracking requires online mode).`,
      intent: "next_bus",
      confidence: 0.85,
      source: "offline_cache",
      lang: isTe ? "te" : "en",
      latency_ms: Math.round((performance.now() - start) * 100) / 100,
      card: {
        type: "departures",
        title: `${r.origin} → ${r.dest} (Offline)`,
        subtitle: isTe ? r.via_te : r.via_en,
        route_id: r.id,
        distance_km: r.distance_km,
        duration: `${Math.floor(r.duration_min / 60)}h ${r.duration_min % 60}m`,
        platform: r.platform,
        services: svcs.slice(0, 3),
        note: isTe ? "లైవ్ GPS ట్రాకింగ్ కోసం ఆన్‌లైన్ మోడ్ అవసరం." : "Live GPS tracking resumes automatically when online.",
      },
    };
  }

  return { saveBundle, loadBundle, query };
})();
