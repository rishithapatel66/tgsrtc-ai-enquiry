"""Multi-threaded HTTP + SSE + Webhook API Server for TGSRTC Mithra AI."""

from __future__ import annotations

import json
import mimetypes
import os
import sys
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
REPORT_JSON = BASE_DIR / "evaluation_report.json"

sys.path.insert(0, str(BASE_DIR))
import database as db
import evaluate_model
import live_api
import nlp_engine as nlp

PORT = int(os.environ.get("PORT", "8080"))


class TGSRTCHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        # Clean concise request logs
        if "/api/buses/live/stream" in (args[0] if args else ""):
            return
        print(f"[{self.log_date_time_string()}] {format % args}")

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 1_000_000:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/api/health":
            self._send_json({
                "status": "ok",
                "service": "TGSRTC Mithra AI Enquiry System",
                "gemini": nlp.get_gemini_status(),
                "live_feed": live_api.get_feed_summary(),
                "stops_count": len(db.get_stops()),
                "routes_count": len(db.get_routes()),
                "directory_count": len(db.get_directory(limit=500)),
                "districts_covered": 33,
                "live_buses_count": len(db.ALL_LIVE_SPECS),
            })
            return

        if path == "/api/live/reclaim/status":
            self._send_json(live_api.get_feed_summary())
            return

        if path == "/api/tts":
            text = (qs.get("text", [""])[0] or "").strip()
            lang = (qs.get("lang", ["en"])[0] or "en").strip()
            if not text:
                self._send_json({"error": "Missing text parameter"}, status=400)
                return
            audio = live_api.synthesize_tts_mp3(text, lang=lang)
            if not audio:
                self._send_json({"error": "Cloud TTS unavailable, use browser speechSynthesis fallback"}, status=503)
                return
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Content-Length", str(len(audio)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(audio)
            return

        if path == "/api/live/reclaim/buses":
            route = qs.get("route", [None])[0]
            bus = qs.get("bus", [None])[0]
            lat = float(qs["lat"][0]) if "lat" in qs and qs["lat"][0] else None
            lon = float(qs["lon"][0]) if "lon" in qs and qs["lon"][0] else None
            radius_m = int(qs["radius_m"][0]) if "radius_m" in qs and qs["radius_m"][0] else None
            limit = int(qs.get("limit", ["20"])[0])
            data = live_api.fetch_live_buses(route=route, bus=bus, lat=lat, lon=lon, radius_m=radius_m, limit=limit)
            if not data:
                self._send_json({"online": False, "buses": [], "error": "Upstream live feed unavailable"}, status=503)
                return
            self._send_json({"online": True, **data})
            return

        if path == "/api/live/reclaim/plan":
            orig = qs.get("from", [""])[0]
            dest = qs.get("to", [""])[0]
            data = live_api.plan_trip(orig, dest, max_opts=4)
            if not data:
                self._send_json({"online": False, "options": []}, status=503)
                return
            self._send_json({"online": True, **data})
            return

        if path == "/api/live/reclaim/departures":
            stop = qs.get("stop", ["MGBS"])[0]
            to = qs.get("to", [None])[0]
            data = live_api.get_departures(stop, to=to, limit=8)
            if not data:
                self._send_json({"online": False}, status=503)
                return
            self._send_json({"online": True, **data})
            return

        if path == "/api/live/reclaim/route":
            route = qs.get("route", ["10H"])[0]
            data = live_api.get_route_info(route, limit_stops=25)
            if not data:
                self._send_json({"online": False}, status=503)
                return
            self._send_json({"online": True, **data})
            return

        if path == "/api/live/reclaim/stops":
            q = qs.get("q", [""])[0]
            lat = float(qs["lat"][0]) if "lat" in qs and qs["lat"][0] else None
            lon = float(qs["lon"][0]) if "lon" in qs and qs["lon"][0] else None
            data = live_api.find_stops(q=q, lat=lat, lon=lon, limit=10)
            if not data:
                self._send_json({"online": False, "stops": [], "places": []}, status=503)
                return
            stops_list = data.get("stops") or data.get("places") or []
            self._send_json({"online": True, **data, "stops": stops_list, "places": stops_list})
            return

        if path == "/api/buses/live":
            cat = qs.get("category", ["all"])[0]
            buses = db.get_live_buses(category=cat)
            self._send_json({"buses": buses, "corridors": db.ALL_CORRIDORS, "total_active": len(db.ALL_LIVE_SPECS)})
            return

        if path == "/api/directory":
            q = qs.get("q", [""])[0]
            cat = qs.get("category", ["all"])[0]
            zone = qs.get("zone", [""])[0]
            limit = min(250, max(1, int(qs.get("limit", ["120"])[0])))
            items = db.get_directory(q=q, category=cat, zone=zone, limit=limit)
            self._send_json({
                "items": items,
                "count": len(items),
                "total_stops": len(db.get_stops()),
                "districts_covered": 33,
                "zones": db.get_directory_zones(),
            })
            return

        if path == "/api/buses/live/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            try:
                for _ in range(120):
                    data = json.dumps({"buses": db.get_live_buses()}, ensure_ascii=False)
                    self.wfile.write(f"data: {data}\n\n".encode("utf-8"))
                    self.wfile.flush()
                    time.sleep(2.5)
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass
            return

        if path == "/api/stops":
            self._send_json({"stops": db.get_stops()})
            return

        if path == "/api/stops/nearest":
            try:
                lat = float(qs.get("lat", ["17.3850"])[0])
                lon = float(qs.get("lon", ["78.4867"])[0])
                limit = min(10, max(1, int(qs.get("limit", ["5"])[0])))
            except ValueError:
                self._send_json({"error": "Invalid coordinates"}, status=400)
                return
            self._send_json({
                "query": {"lat": lat, "lon": lon},
                "stops": db.find_nearest_stops(lat, lon, limit=limit),
            })
            return

        if path == "/api/routes":
            routes = db.get_routes()
            self._send_json({"routes": routes, "corridors": db.CORRIDOR_PATHS})
            return

        if path == "/api/fares":
            route_id = qs.get("route_id", ["R-NLG"])[0]
            self._send_json({"route_id": route_id, "fares": db.get_fares(route_id)})
            return

        if path == "/api/seats":
            service_id = qs.get("service_id", ["KMR-EXP-1"])[0]
            self._send_json(db.get_seat_map(service_id))
            return

        if path == "/api/contacts":
            self._send_json({"contacts": db.get_contacts()})
            return

        if path == "/api/offline-bundle":
            self._send_json(db.get_offline_bundle())
            return

        if path == "/api/evaluation":
            if REPORT_JSON.exists() and qs.get("refresh", ["0"])[0] != "1":
                self._send_json(json.loads(REPORT_JSON.read_text(encoding="utf-8")))
            else:
                self._send_json(evaluate_model.run_evaluation(save_files=True))
            return

        if path == "/api/config/gemini":
            self._send_json(nlp.get_gemini_status())
            return

        # Serve static files (with SPA fallback to index.html)
        if path == "/":
            file_path = STATIC_DIR / "index.html"
        else:
            rel = path.lstrip("/")
            candidate = (STATIC_DIR / rel).resolve()
            if str(candidate).startswith(str(STATIC_DIR.resolve())) and candidate.is_file():
                file_path = candidate
            else:
                file_path = STATIC_DIR / "index.html"

        if not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return

        content = file_path.read_bytes()
        ctype, _ = mimetypes.guess_type(str(file_path))
        if file_path.suffix == ".js":
            ctype = "application/javascript"
        elif file_path.suffix == ".json":
            ctype = "application/manifest+json" if file_path.name == "manifest.json" else "application/json"
        self.send_response(200)
        self.send_header("Content-Type", f"{ctype or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-cache" if file_path.suffix in (".js", ".css", ".html") else "public, max-age=3600")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            body = self._read_json()
        except Exception:
            self._send_json({"error": "Invalid JSON body"}, status=400)
            return

        if path == "/api/chat":
            query = str(body.get("query", "")).strip()
            if not query:
                self._send_json({"error": "Empty query"}, status=400)
                return
            pref_lang = body.get("lang")
            lat = body.get("lat")
            lon = body.get("lon")
            use_gemini = bool(body.get("use_gemini", True))
            use_live_api = bool(body.get("use_live_api", True))
            res = nlp.process_query(
                query=query,
                preferred_lang=pref_lang,
                user_lat=float(lat) if lat is not None else None,
                user_lon=float(lon) if lon is not None else None,
                use_gemini=use_gemini,
                use_live_api=use_live_api,
            )
            self._send_json(res)
            return

        if path == "/api/bookings/hold":
            service_id = str(body.get("service_id", "KMR-EXP-1"))
            try:
                seat_no = int(body.get("seat_no", 0))
            except (TypeError, ValueError):
                self._send_json({"ok": False, "error": "Invalid seat number"}, status=400)
                return
            passenger_name = str(body.get("passenger_name", "Commuter"))
            result = db.hold_seat(service_id, seat_no, passenger_name)
            self._send_json(result, status=200 if result.get("ok") else 409)
            return

        if path == "/api/config/gemini":
            api_key = body.get("api_key")
            model = body.get("model")
            status = nlp.set_gemini_config(api_key=api_key, model=model)
            self._send_json(status)
            return

        if path == "/api/webhook/telegram":
            # Accepts standard Telegram Bot Update JSON OR simple {"text": "..."} from simulator
            msg = body.get("message") or {}
            text = str(msg.get("text") or body.get("text") or "").strip()
            chat_id = (msg.get("chat") or {}).get("id") or body.get("chat_id") or 10001
            res = nlp.process_query(text, preferred_lang=body.get("lang"))
            telegram_reply = {
                "method": "sendMessage",
                "chat_id": chat_id,
                "text": res["reply"],
                "parse_mode": "HTML",
                "reply_markup": {
                    "inline_keyboard": [[
                        {"text": "📍 Live Map", "url": "https://tgsrtcbus.in"},
                        {"text": "📞 040-69440000", "callback_data": "support"},
                    ]]
                },
                "meta": {
                    "intent": res["intent"],
                    "confidence": res["confidence"],
                    "latency_ms": res["latency_ms"],
                    "lang": res["lang"],
                    "source": res["source"],
                },
            }
            self._send_json(telegram_reply)
            return

        if path == "/api/webhook/whatsapp":
            # Accepts Meta WhatsApp Cloud API Webhook JSON OR simple {"text": "..."} from simulator
            text = str(body.get("text") or "").strip()
            wa_from = str(body.get("from") or "919848000000")
            if not text and "entry" in body:
                try:
                    entry = body["entry"][0]["changes"][0]["value"]["messages"][0]
                    text = entry["text"]["body"]
                    wa_from = entry["from"]
                except Exception:
                    pass
            res = nlp.process_query(text, preferred_lang=body.get("lang"))
            wa_reply = {
                "messaging_product": "whatsapp",
                "to": wa_from,
                "type": "text",
                "text": {"preview_url": False, "body": res["reply"]},
                "meta": {
                    "intent": res["intent"],
                    "confidence": res["confidence"],
                    "latency_ms": res["latency_ms"],
                    "lang": res["lang"],
                    "source": res["source"],
                },
            }
            self._send_json(wa_reply)
            return

        self._send_json({"error": f"Unknown endpoint: {path}"}, status=404)


def main() -> None:
    db.init_db()
    if not REPORT_JSON.exists():
        evaluate_model.run_evaluation(save_files=True)
    server = ThreadingHTTPServer(("0.0.0.0", PORT), TGSRTCHandler)
    print(f"TGSRTC Mithra AI server listening at http://localhost:{PORT}")
    print(f"Gemini RAG configured: {nlp.get_gemini_status()['enabled']} (model: {nlp.get_gemini_status()['model']})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.server_close()


if __name__ == "__main__":
    main()
