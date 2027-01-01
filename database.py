"""SQLite database, TGSRTC knowledge base, and real-time simulated GPS telemetry."""

from __future__ import annotations

import math
import sqlite3
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import tg_catalog

DB_PATH = Path(__file__).resolve().parent / "tgsrtc.db"
_DB_LOCK = threading.Lock()


STOPS: list[dict[str, Any]] = [
    {
        "code": "MGBS",
        "name_en": "MGBS (Mahatma Gandhi Bus Station)",
        "name_te": "ఎంజీబీఎస్ (మహాత్మా గాంధీ బస్ స్టేషన్)",
        "city": "Hyderabad",
        "lat": 17.3782,
        "lon": 78.4846,
        "platforms": 72,
        "is_hub": 1,
        "amenities": "AC Waiting Hall, Cloak Room, UPI Counters, Help Desk, Drinking Water",
        "aliases": [
            "mgbs", "mahatma gandhi", "imlibun", "hyderabad", "hyd", "cb", "cbs",
            "ఎంజీబీఎస్", "ఎంజిబిఎస్", "మహాత్మా గాంధీ", "హైదరాబాద్", "ఇమ్లిబన్",
            "hyderbad", "haiderabad",
        ],
    },
    {
        "code": "KOTI",
        "name_en": "Koti Bus Terminal",
        "name_te": "కోటీ బస్ టెర్మినల్",
        "city": "Hyderabad",
        "lat": 17.3869,
        "lon": 78.4845,
        "platforms": 12,
        "is_hub": 1,
        "amenities": "City & Airport Feeder Bay, Digital Display, Metro Access (Sultan Bazar)",
        "aliases": ["koti", "కోటీ", "కోటి", "koti bus stand", "sultan bazar", "abids"],
    },
    {
        "code": "JBS",
        "name_en": "JBS (Jubilee Bus Station)",
        "name_te": "జేబీఎస్ (జూబ్లీ బస్ స్టేషన్)",
        "city": "Secunderabad",
        "lat": 17.4486,
        "lon": 78.4979,
        "platforms": 40,
        "is_hub": 1,
        "amenities": "AC Lounge, Metro Link, Ticket Kiosks, Pushpak Airport Point",
        "aliases": ["jbs", "jubilee", "jubilee bus station", "జేబీఎస్", "జెబిఎస్", "జూబ్లీ"],
    },
    {
        "code": "SCB",
        "name_en": "Secunderabad (Rathifile / Station)",
        "name_te": "సికింద్రాబాద్ (రతిఫైల్ / స్టేషన్)",
        "city": "Secunderabad",
        "lat": 17.4344,
        "lon": 78.5013,
        "platforms": 16,
        "is_hub": 1,
        "amenities": "Railway Interchange, Metro Station, 24/7 Inquiry Counter",
        "aliases": [
            "secunderabad", "secbad", "scb", "rathifile", "alpha hotel",
            "సికింద్రాబాద్", "సికిందరాబాద్", "రతిఫైల్", "secndrabad",
        ],
    },
    {
        "code": "KPHB",
        "name_en": "Kukatpally (KPHB)",
        "name_te": "కుకట్‌పల్లి (కేపీహెచ్‌బీ)",
        "city": "Hyderabad",
        "lat": 17.4948,
        "lon": 78.3996,
        "platforms": 8,
        "is_hub": 1,
        "amenities": "District Boarding Point, Metro Interchange, Digital Timings Board",
        "aliases": [
            "kukatpally", "kphb", "kukatpalli", "jntu",
            "కుకట్‌పల్లి", "కూకట్‌పల్లి", "కుకట్పల్లి", "కూకట్పల్లి", "కేపీహెచ్‌బీ",
        ],
    },
    {
        "code": "LBN",
        "name_en": "LB Nagar Ring Road",
        "name_te": "ఎల్బీ నగర్ రింగ్ రోడ్",
        "city": "Hyderabad",
        "lat": 17.3457,
        "lon": 78.5522,
        "platforms": 10,
        "is_hub": 1,
        "amenities": "East Highway Boarding Hub, Metro Terminal, Pushpak Stop",
        "aliases": ["lb nagar", "lbnagar", "l b nagar", "ఎల్బీ నగర్", "ఎల్బి నగర్"],
    },
    {
        "code": "UPL",
        "name_en": "Uppal X Roads",
        "name_te": "ఉప్పల్ క్రాస్ రోడ్స్",
        "city": "Hyderabad",
        "lat": 17.4058,
        "lon": 78.5591,
        "platforms": 8,
        "is_hub": 0,
        "amenities": "Warangal Highway Boarding Hub, Metro Station, Drinking Water",
        "aliases": ["uppal", "ఉప్పల్"],
    },
    {
        "code": "MDP",
        "name_en": "Mehdipatnam",
        "name_te": "మెహదీపట్నం",
        "city": "Hyderabad",
        "lat": 17.3916,
        "lon": 78.4404,
        "platforms": 6,
        "is_hub": 0,
        "amenities": "PVNR Expressway Access, Pushpak Airport Point",
        "aliases": ["mehdipatnam", "మెహదీపట్నం", "మెహిదీపట్నం"],
    },
    {
        "code": "ARM",
        "name_en": "Aramghar X Roads",
        "name_te": "ఆరాంఘర్ క్రాస్ రోడ్స్",
        "city": "Hyderabad",
        "lat": 17.3193,
        "lon": 78.4310,
        "platforms": 4,
        "is_hub": 0,
        "amenities": "Airport Highway Stop, Shelter Seating",
        "aliases": ["aramghar", "ఆరాంఘర్"],
    },
    {
        "code": "RGIA",
        "name_en": "RGIA (Shamshabad Airport)",
        "name_te": "రాజీవ్ గాంధీ అంతర్జాతీయ విమానాశ్రయం (శంషాబాద్)",
        "city": "Shamshabad",
        "lat": 17.2403,
        "lon": 78.4294,
        "platforms": 6,
        "is_hub": 1,
        "amenities": "24/7 Pushpak Liner Bay (Aeroplaza), UPI Ticketing, Flight Info Screen",
        "aliases": [
            "airport", "rgia", "shamshabad", "rajiv gandhi", "aeroplaza",
            "ఎయిర్ పోర్ట్", "ఎయిర్‌పోర్ట్", "విమానాశ్రయం", "శంషాబాద్", "రాజీవ్ గాంధీ",
            "shamshabad airport", "hyderabad airport",
        ],
    },
    {
        "code": "WGL",
        "name_en": "Warangal / Hanamkonda",
        "name_te": "వరంగల్ / హన్మకొండ",
        "city": "Warangal",
        "lat": 17.9689,
        "lon": 79.5941,
        "platforms": 32,
        "is_hub": 1,
        "amenities": "AC Waiting Hall, Refreshments, Express & Deluxe Bays",
        "aliases": ["warangal", "wgl", "hanamkonda", "kazipet", "వరంగల్", "హన్మకొండ", "కాజీపేట"],
    },
    {
        "code": "NLG",
        "name_en": "Nalgonda",
        "name_te": "నల్గొండ",
        "city": "Nalgonda",
        "lat": 17.0575,
        "lon": 79.2690,
        "platforms": 18,
        "is_hub": 1,
        "amenities": "Waiting Hall, Drinking Water, Inquiry Desk",
        "aliases": ["nalgonda", "nlg", "నల్గొండ", "నల్లగొండ"],
    },
    {
        "code": "KHM",
        "name_en": "Khammam",
        "name_te": "ఖమ్మం",
        "city": "Khammam",
        "lat": 17.2473,
        "lon": 80.1514,
        "platforms": 20,
        "is_hub": 1,
        "amenities": "Express & AC Lounge, Online Reservation Counter",
        "aliases": ["khammam", "khm", "ఖమ్మం", "ఖమ్మమ్"],
    },
    {
        "code": "BZA",
        "name_en": "Vijayawada (PNBS)",
        "name_te": "విజయవాడ (పీఎన్‌బీఎస్)",
        "city": "Vijayawada",
        "lat": 16.5062,
        "lon": 80.6480,
        "platforms": 48,
        "is_hub": 1,
        "amenities": "Inter-state Terminal, AC Lounge, Food Court",
        "aliases": ["vijayawada", "bezawada", "pnbs", "bza", "విజయవాడ", "బెజవాడ"],
    },
    {
        "code": "KMR",
        "name_en": "Karimnagar",
        "name_te": "కరీంనగర్",
        "city": "Karimnagar",
        "lat": 18.4386,
        "lon": 79.1288,
        "platforms": 22,
        "is_hub": 1,
        "amenities": "District Hub, AC Waiting Hall, Digital Departure Screen",
        "aliases": ["karimnagar", "kmr", "కరీంనగర్", "కరీమ్‌నగర్"],
    },
    {
        "code": "MDL",
        "name_en": "Medchal",
        "name_te": "మెడ్చల్",
        "city": "Medchal",
        "lat": 17.6297,
        "lon": 78.4814,
        "platforms": 8,
        "is_hub": 0,
        "amenities": "Suburban Terminal, City Bus Bay, Water Kiosk",
        "aliases": ["medchal", "mdl", "మెడ్చల్", "మేడ్చల్"],
    },
    {
        "code": "NZB",
        "name_en": "Nizamabad",
        "name_te": "నిజామాబాద్",
        "city": "Nizamabad",
        "lat": 18.6725,
        "lon": 78.0941,
        "platforms": 20,
        "is_hub": 1,
        "amenities": "Waiting Hall, Cloak Room, UPI Ticket Counter",
        "aliases": ["nizamabad", "nzb", "నిజామాబాద్"],
    },
    {
        "code": "SRY",
        "name_en": "Suryapet",
        "name_te": "సూర్యాపేట",
        "city": "Suryapet",
        "lat": 17.1353,
        "lon": 79.6236,
        "platforms": 14,
        "is_hub": 0,
        "amenities": "NH-65 Midway Halt, Food Court, Restrooms",
        "aliases": ["suryapet", "సూర్యాపేట"],
    },
    {
        "code": "SDP",
        "name_en": "Siddipet",
        "name_te": "సిద్దిపేట",
        "city": "Siddipet",
        "lat": 18.1018,
        "lon": 78.8521,
        "platforms": 12,
        "is_hub": 0,
        "amenities": "Rajiv Rahadari Hub, Drinking Water, Seating",
        "aliases": ["siddipet", "సిద్దిపేట"],
    },
    {
        "code": "MBNR",
        "name_en": "Mahabubnagar",
        "name_te": "మహబూబ్‌నగర్",
        "city": "Mahabubnagar",
        "lat": 16.7488,
        "lon": 77.9855,
        "platforms": 16,
        "is_hub": 1,
        "amenities": "District Terminal, Waiting Lounge",
        "aliases": ["mahabubnagar", "mahbubnagar", "palamuru", "మహబూబ్‌నగర్", "మహబూబ్ నగర్"],
    },
]


ROUTES: list[dict[str, Any]] = [
    {
        "id": "R-WGL",
        "origin": "MGBS",
        "dest": "WGL",
        "via_en": "Uppal → Bhongir → Aler → Jangaon → Kazipet → Hanamkonda",
        "via_te": "ఉప్పల్ → భువనగిరి → ఆలేరు → జనగామ → కాజీపేట → హన్మకొండ",
        "distance_km": 148,
        "duration_min": 210,
        "frequency_min": 15,
        "first_bus": "04:00",
        "last_bus": "23:45",
        "platform": "12–16",
        "boarding_hub": "MGBS (also Uppal & JBS)",
        "is_24x7": 0,
        "alt_note_en": "Express buses every 15 mins from MGBS & Uppal X Roads; Super Luxury & Garuda Plus from Platforms 15–16.",
        "alt_note_te": "ఎంజీబీఎస్ మరియు ఉప్పల్ నుండి ప్రతి 15 నిమిషాలకు ఎక్స్‌ప్రెస్ బస్సులు అందుబాటులో ఉంటాయి.",
    },
    {
        "id": "R-NLG",
        "origin": "MGBS",
        "dest": "NLG",
        "via_en": "Dilsukhnagar → LB Nagar → Choutuppal → Chityal → Narketpally",
        "via_te": "దిల్‌సుఖ్‌నగర్ → ఎల్బీ నగర్ → చౌటుప్పల్ → చిట్యాల → నార్కెట్‌పల్లి",
        "distance_km": 103,
        "duration_min": 150,
        "frequency_min": 20,
        "first_bus": "04:30",
        "last_bus": "23:15",
        "platform": "28–31",
        "boarding_hub": "MGBS, Dilsukhnagar & LB Nagar",
        "is_24x7": 0,
        "alt_note_en": "Eligible women travel free under Maha Lakshmi scheme on Palle Velugu & Express services.",
        "alt_note_te": "మహాలక్ష్మి పథకం కింద పల్లె వెలుగు మరియు ఎక్స్‌ప్రెస్ బస్సుల్లో మహిళలకు ఉచిత ప్రయాణం.",
    },
    {
        "id": "R-RGIA",
        "origin": "KOTI",
        "dest": "RGIA",
        "via_en": "Afzalgunj → MGBS (CBS) → Bahadurpura → Aramghar → PVNR / NH-44",
        "via_te": "అఫ్జల్‌గంజ్ → ఎంజీబీఎస్ (సీబీఎస్) → బహదూర్‌పుర → ఆరాంఘర్ → శంషాబాద్",
        "distance_km": 27,
        "duration_min": 55,
        "frequency_min": 30,
        "first_bus": "00:00",
        "last_bus": "23:30",
        "platform": "Bay 3 (Koti) / Platform 42 (MGBS)",
        "boarding_hub": "Koti & MGBS (Pushpak Routes AA & AZ)",
        "is_24x7": 1,
        "alt_note_en": "Pushpak Airport Liner runs 24/7 (Routes AA & AZ via MGBS/Afzalgunj). Night discount of ₹50–₹100 applies between 10 PM–6 AM on return trips. Last regular city bus (251M) from Koti departs at 22:30.",
        "alt_note_te": "పుష్పక్ ఎయిర్‌పోర్ట్ లైనర్ బస్సులు (రూట్ AA & AZ) 24/7 అందుబాటులో ఉంటాయి. సాధారణ సిటీ బస్సు (251M) చివరి సమయం రాత్రి 10:30. రాత్రి 10–ఉదయం 6 మధ్య రిటర్న్ టికెట్లపై ₹50–₹100 తగ్గింపు.",
    },
    {
        "id": "R-KHM",
        "origin": "KPHB",
        "dest": "KHM",
        "via_en": "Ameerpet → MGBS → LB Nagar → Choutuppal → Suryapet → Kusumanchi",
        "via_te": "అమీర్‌పేట్ → ఎంజీబీఎస్ → ఎల్బీ నగర్ → చౌటుప్పల్ → సూర్యాపేట → కూసుమంచి",
        "distance_km": 206,
        "duration_min": 270,
        "frequency_min": 45,
        "first_bus": "05:00",
        "last_bus": "22:30",
        "platform": "Bay 2 (KPHB Metro Opp.)",
        "boarding_hub": "Kukatpally (KPHB) Depot Boarding Point",
        "is_24x7": 0,
        "alt_note_en": "Direct buses operate from KPHB via MGBS & Suryapet. More frequent options depart from MGBS Platform 34.",
        "alt_note_te": "కేపీహెచ్‌బీ నుండి నేరుగా ఎంజీబీఎస్ మరియు సూర్యాపేట మీదుగా బస్సులు ఉన్నాయి. ఎంజీబీఎస్ ప్లాట్‌ఫారమ్ 34 నుండి మరిన్ని బస్సులు లభిస్తాయి.",
    },
    {
        "id": "R-BZA",
        "origin": "BZA",
        "dest": "MGBS",
        "via_en": "Nandigama → Kodad → Suryapet → Nakrekal → Choutuppal → LB Nagar → MGBS",
        "via_te": "నందిగామ → కోదాడ → సూర్యాపేట → నకిరేకల్ → చౌటుప్పల్ → ఎల్బీ నగర్ → ఎంజీబీఎస్",
        "distance_km": 274,
        "duration_min": 315,
        "frequency_min": 20,
        "first_bus": "00:30",
        "last_bus": "23:45",
        "platform": "Arrival Platform 48–52 (MGBS)",
        "boarding_hub": "PNBS Vijayawada → MGBS Hyderabad",
        "is_24x7": 1,
        "alt_note_en": "24/7 corridor with Garuda Plus, Rajadhani, Super Luxury, and Lahari AC Sleeper services.",
        "alt_note_te": "గరుడ ప్లస్, రాజధాని, సూపర్ లగ్జరీ మరియు లహరి ఏసీ స్లీపర్ బస్సులు 24 గంటలూ నడుస్తాయి.",
    },
    {
        "id": "R-KMR",
        "origin": "JBS",
        "dest": "KMR",
        "via_en": "Alwal → Shamirpet → Pragnapur → Siddipet → Shanigaram → Karimnagar",
        "via_te": "అల్వాల్ → షామీర్‌పేట్ → ప్రజ్ఞాపూర్ → సిద్దిపేట → శనిగరం → కరీంనగర్",
        "distance_km": 165,
        "duration_min": 225,
        "frequency_min": 15,
        "first_bus": "04:15",
        "last_bus": "23:30",
        "platform": "8–11 (JBS)",
        "boarding_hub": "JBS Secunderabad (select trips from MGBS)",
        "is_24x7": 0,
        "alt_note_en": "Online seat booking available on tgsrtcbus.in and via instant hold in this app.",
        "alt_note_te": "tgsrtcbus.in లో లేదా ఈ యాప్‌లోనే సీట్ హోల్డ్ ద్వారా ఆన్‌లైన్ బుకింగ్ చేసుకోవచ్చు.",
    },
    {
        "id": "R-MDL",
        "origin": "SCB",
        "dest": "MDL",
        "via_en": "JBS → Bowenpally → Suchitra → Kompally → Kandlakoya → Medchal",
        "via_te": "జేబీఎస్ → బోయిన్‌పల్లి → సుచిత్ర → కొంపల్లి → కండ్లకోయ → మెడ్చల్",
        "distance_km": 24,
        "duration_min": 55,
        "frequency_min": 18,
        "first_bus": "05:00",
        "last_bus": "23:15",
        "platform": "City Bay 4 (Rathifile / Secunderabad)",
        "boarding_hub": "Secunderabad Railway Station & JBS",
        "is_24x7": 0,
        "alt_note_en": "City Ordinary (229) & Metro Express (229M/229S) every 15–20 mins during peak hours (25 mins off-peak).",
        "alt_note_te": "పీక్ అవర్స్‌లో ప్రతి 15–20 నిమిషాలకు సిటీ ఆర్డినరీ (229) మరియు మెట్రో ఎక్స్‌ప్రెస్ (229M/229S) బస్సులు అందుబాటులో ఉంటాయి.",
    },
    {
        "id": "R-NZB",
        "origin": "JBS",
        "dest": "NZB",
        "via_en": "Medchal → Tupran → Kamareddy → Dichpally → Nizamabad",
        "via_te": "మెడ్చల్ → తూప్రాన్ → కామారెడ్డి → డిచ్‌పల్లి → నిజామాబాద్",
        "distance_km": 176,
        "duration_min": 240,
        "frequency_min": 25,
        "first_bus": "04:30",
        "last_bus": "23:00",
        "platform": "14–16 (JBS)",
        "boarding_hub": "JBS Secunderabad",
        "is_24x7": 0,
        "alt_note_en": "Super Luxury & Garuda Plus services run regularly along NH-44.",
        "alt_note_te": "NH-44 మీదుగా సూపర్ లగ్జరీ మరియు గరుడ ప్లస్ బస్సులు క్రమం తప్పకుండా నడుస్తాయి.",
    },
    {
        "id": "R-SDP",
        "origin": "JBS",
        "dest": "SDP",
        "via_en": "Shamirpet → Tupran/Pragnapur → Gajwel Cross → Siddipet",
        "via_te": "షామీర్‌పేట్ → ప్రజ్ఞాపూర్ → గజ్వేల్ క్రాస్ → సిద్దిపేట",
        "distance_km": 103,
        "duration_min": 140,
        "frequency_min": 15,
        "first_bus": "05:00",
        "last_bus": "22:45",
        "platform": "8–9 (JBS)",
        "boarding_hub": "JBS Secunderabad",
        "is_24x7": 0,
        "alt_note_en": "Direct express buses via Rajiv Rahadari every 15–20 minutes.",
        "alt_note_te": "రాజీవ్ రహదారి మీదుగా ప్రతి 15–20 నిమిషాలకు డైరెక్ట్ ఎక్స్‌ప్రెస్ బస్సులు ఉన్నాయి.",
    },
    {
        "id": "R-MBNR",
        "origin": "MGBS",
        "dest": "MBNR",
        "via_en": "Aramghar → Shadnagar → Jadcherla → Mahabubnagar",
        "via_te": "ఆరాంఘర్ → షాద్‌నగర్ → జడ్చర్ల → మహబూబ్‌నగర్",
        "distance_km": 102,
        "duration_min": 150,
        "frequency_min": 20,
        "first_bus": "04:45",
        "last_bus": "23:00",
        "platform": "21–24 (MGBS)",
        "boarding_hub": "MGBS & Aramghar",
        "is_24x7": 0,
        "alt_note_en": "Frequent Express & Deluxe services via NH-44.",
        "alt_note_te": "NH-44 మీదుగా ఎక్స్‌ప్రెస్ మరియు డీలక్స్ బస్సులు తరచుగా నడుస్తాయి.",
    },
]


FARES: list[dict[str, Any]] = [
    # Nalgonda (Scenario 2 — grounded in real TGSRTC fare tiers)
    {"route_id": "R-NLG", "service_type": "Palle Velugu", "fare_inr": 100, "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Budget village-link service"},
    {"route_id": "R-NLG", "service_type": "Express", "fare_inr": 130, "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Fast inter-city service"},
    {"route_id": "R-NLG", "service_type": "Deluxe", "fare_inr": 170, "seating": "2+2 Non-AC", "ac": 0, "maha_lakshmi": 0, "notes": "Extra legroom & cushions"},
    {"route_id": "R-NLG", "service_type": "Super Luxury", "fare_inr": 210, "seating": "2+2 Push-back", "ac": 0, "maha_lakshmi": 0, "notes": "High-back reclining seats"},
    {"route_id": "R-NLG", "service_type": "Rajadhani AC", "fare_inr": 310, "seating": "2+2 AC Seater", "ac": 1, "maha_lakshmi": 0, "notes": "Air-conditioned comfort"},
    {"route_id": "R-NLG", "service_type": "AC Sleeper (Lahari)", "fare_inr": 440, "seating": "2+1 AC Sleeper", "ac": 1, "maha_lakshmi": 0, "notes": "Limited overnight berths"},

    # Warangal
    {"route_id": "R-WGL", "service_type": "Express", "fare_inr": 195, "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Every 15 mins from MGBS"},
    {"route_id": "R-WGL", "service_type": "Deluxe", "fare_inr": 245, "seating": "2+2 Non-AC", "ac": 0, "maha_lakshmi": 0, "notes": "Comfortable non-stop option"},
    {"route_id": "R-WGL", "service_type": "Super Luxury", "fare_inr": 295, "seating": "2+2 Push-back", "ac": 0, "maha_lakshmi": 0, "notes": "USB charging & reclining"},
    {"route_id": "R-WGL", "service_type": "Garuda Plus AC", "fare_inr": 430, "seating": "2+2 Volvo/Scania AC", "ac": 1, "maha_lakshmi": 0, "notes": "Multi-axle luxury AC"},
    {"route_id": "R-WGL", "service_type": "AC Sleeper (Lahari)", "fare_inr": 620, "seating": "2+1 AC Sleeper", "ac": 1, "maha_lakshmi": 0, "notes": "Overnight sleeper"},

    # Airport (Pushpak)
    {"route_id": "R-RGIA", "service_type": "City Ordinary (251M)", "fare_inr": 35, "seating": "City Seating", "ac": 0, "maha_lakshmi": 1, "notes": "Last bus 22:30 from Koti"},
    {"route_id": "R-RGIA", "service_type": "Pushpak Airport Liner", "fare_inr": 250, "seating": "2+2 AC Low-floor", "ac": 1, "maha_lakshmi": 0, "notes": "24/7 UPI/cash onboard, luggage racks"},
    {"route_id": "R-RGIA", "service_type": "Pushpak Night (Return)", "fare_inr": 200, "seating": "2+2 AC Low-floor", "ac": 1, "maha_lakshmi": 0, "notes": "10 PM–6 AM discounted return fare"},

    # Khammam
    {"route_id": "R-KHM", "service_type": "Express", "fare_inr": 265, "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Direct via Suryapet"},
    {"route_id": "R-KHM", "service_type": "Deluxe", "fare_inr": 325, "seating": "2+2 Non-AC", "ac": 0, "maha_lakshmi": 0, "notes": "Fewer intermediate halts"},
    {"route_id": "R-KHM", "service_type": "Super Luxury", "fare_inr": 390, "seating": "2+2 Push-back", "ac": 0, "maha_lakshmi": 0, "notes": "Popular KPHB–Khammam choice"},
    {"route_id": "R-KHM", "service_type": "Rajadhani AC", "fare_inr": 540, "seating": "2+2 AC Seater", "ac": 1, "maha_lakshmi": 0, "notes": "AC express coach"},

    # Vijayawada -> MGBS
    {"route_id": "R-BZA", "service_type": "Super Luxury", "fare_inr": 480, "seating": "2+2 Push-back", "ac": 0, "maha_lakshmi": 0, "notes": "Frequent inter-state service"},
    {"route_id": "R-BZA", "service_type": "Rajadhani AC", "fare_inr": 620, "seating": "2+2 AC Seater", "ac": 1, "maha_lakshmi": 0, "notes": "Premium AC seater"},
    {"route_id": "R-BZA", "service_type": "Garuda Plus AC", "fare_inr": 760, "seating": "2+2 Multi-axle AC", "ac": 1, "maha_lakshmi": 0, "notes": "Non-stop fast highway"},
    {"route_id": "R-BZA", "service_type": "AC Sleeper (Lahari)", "fare_inr": 1050, "seating": "2+1 AC Sleeper", "ac": 1, "maha_lakshmi": 0, "notes": "Luxury sleeper berths"},

    # Karimnagar
    {"route_id": "R-KMR", "service_type": "Express", "fare_inr": 215, "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "High-frequency express"},
    {"route_id": "R-KMR", "service_type": "Deluxe", "fare_inr": 265, "seating": "2+2 Non-AC", "ac": 0, "maha_lakshmi": 0, "notes": "Reserved seating option"},
    {"route_id": "R-KMR", "service_type": "Super Luxury", "fare_inr": 320, "seating": "2+2 Push-back", "ac": 0, "maha_lakshmi": 0, "notes": "Reclining push-back seats"},
    {"route_id": "R-KMR", "service_type": "Rajadhani AC", "fare_inr": 465, "seating": "2+2 AC Seater", "ac": 1, "maha_lakshmi": 0, "notes": "Electric/AC service"},

    # Secunderabad -> Medchal
    {"route_id": "R-MDL", "service_type": "City Ordinary (229)", "fare_inr": 25, "seating": "City Bus", "ac": 0, "maha_lakshmi": 1, "notes": "All stops along NH-44"},
    {"route_id": "R-MDL", "service_type": "Metro Express (229M)", "fare_inr": 35, "seating": "Limited Stop", "ac": 0, "maha_lakshmi": 1, "notes": "Faster peak-hour option"},

    # Nizamabad, Siddipet, Mahabubnagar
    {"route_id": "R-NZB", "service_type": "Express", "fare_inr": 230, "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Regular JBS departure"},
    {"route_id": "R-NZB", "service_type": "Super Luxury", "fare_inr": 340, "seating": "2+2 Push-back", "ac": 0, "maha_lakshmi": 0, "notes": "Online reservation open"},
    {"route_id": "R-SDP", "service_type": "Express", "fare_inr": 135, "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Every 15–20 mins"},
    {"route_id": "R-SDP", "service_type": "Deluxe", "fare_inr": 175, "seating": "2+2 Non-AC", "ac": 0, "maha_lakshmi": 0, "notes": "Direct Rajiv Rahadari"},
    {"route_id": "R-MBNR", "service_type": "Express", "fare_inr": 135, "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Via Shadnagar & Jadcherla"},
    {"route_id": "R-MBNR", "service_type": "Super Luxury", "fare_inr": 215, "seating": "2+2 Push-back", "ac": 0, "maha_lakshmi": 0, "notes": "Comfortable highway coach"},
]


SERVICES: list[dict[str, Any]] = [
    # Warangal (Scenario 1)
    {"id": "WGL-101", "bus_no": "TS09 Z 2408", "route_id": "R-WGL", "service_type": "Super Luxury", "dep_offset_min": 14, "platform": "Platform 15 (MGBS)", "total_seats": 36, "booked_seats": 22, "fare_inr": 295, "duration_min": 200, "next_stop": "Uppal X Roads"},
    {"id": "WGL-102", "bus_no": "TS09 Z 3115", "route_id": "R-WGL", "service_type": "Express", "dep_offset_min": 28, "platform": "Platform 12 (MGBS)", "total_seats": 48, "booked_seats": 31, "fare_inr": 195, "duration_min": 220, "next_stop": "Uppal X Roads"},
    {"id": "WGL-103", "bus_no": "TS09 Z 8821", "route_id": "R-WGL", "service_type": "Garuda Plus AC", "dep_offset_min": 45, "platform": "Platform 16 (MGBS)", "total_seats": 40, "booked_seats": 18, "fare_inr": 430, "duration_min": 185, "next_stop": "Bhongir"},

    # Nalgonda (Scenario 2)
    {"id": "NLG-201", "bus_no": "TS05 Z 1142", "route_id": "R-NLG", "service_type": "Express", "dep_offset_min": 18, "platform": "Platform 28 (MGBS)", "total_seats": 48, "booked_seats": 28, "fare_inr": 130, "duration_min": 150, "next_stop": "LB Nagar"},
    {"id": "NLG-202", "bus_no": "TS05 Z 4409", "route_id": "R-NLG", "service_type": "Deluxe", "dep_offset_min": 36, "platform": "Platform 29 (MGBS)", "total_seats": 40, "booked_seats": 21, "fare_inr": 170, "duration_min": 145, "next_stop": "LB Nagar"},
    {"id": "NLG-203", "bus_no": "TS05 Z 7093", "route_id": "R-NLG", "service_type": "Super Luxury", "dep_offset_min": 55, "platform": "Platform 30 (MGBS)", "total_seats": 36, "booked_seats": 14, "fare_inr": 210, "duration_min": 135, "next_stop": "Choutuppal"},

    # Airport / Pushpak (Scenario 3)
    {"id": "RGIA-AA", "bus_no": "TS09 UA 9104", "route_id": "R-RGIA", "service_type": "Pushpak Airport Liner (AA)", "dep_offset_min": 12, "platform": "Bay 3 (Koti) / PF 42 (MGBS)", "total_seats": 34, "booked_seats": 11, "fare_inr": 250, "duration_min": 55, "next_stop": "Aramghar"},
    {"id": "RGIA-AZ", "bus_no": "TS09 UA 9218", "route_id": "R-RGIA", "service_type": "Pushpak Airport Liner (AZ)", "dep_offset_min": 42, "platform": "Platform 42 (MGBS)", "total_seats": 34, "booked_seats": 8, "fare_inr": 250, "duration_min": 50, "next_stop": "Bahadurpura"},
    {"id": "RGIA-251M", "bus_no": "TS09 Z 5521", "route_id": "R-RGIA", "service_type": "City Ordinary (251M)", "dep_offset_min": 25, "platform": "Bay 1 (Koti)", "total_seats": 45, "booked_seats": 32, "fare_inr": 35, "duration_min": 75, "next_stop": "Afzalgunj"},

    # Kukatpally -> Khammam (Scenario 4)
    {"id": "KHM-204", "bus_no": "TS04 Z 4512", "route_id": "R-KHM", "service_type": "Express (KHM-204)", "dep_offset_min": 22, "platform": "Bay 2 (KPHB Metro)", "total_seats": 48, "booked_seats": 29, "fare_inr": 265, "duration_min": 275, "next_stop": "Ameerpet"},
    {"id": "KHM-318", "bus_no": "TS04 Z 6087", "route_id": "R-KHM", "service_type": "Super Luxury (KHM-318)", "dep_offset_min": 65, "platform": "Bay 2 (KPHB Metro)", "total_seats": 36, "booked_seats": 16, "fare_inr": 390, "duration_min": 255, "next_stop": "MGBS"},
    {"id": "KHM-502", "bus_no": "TS04 Z 8840", "route_id": "R-KHM", "service_type": "Rajadhani AC (KHM-502)", "dep_offset_min": 110, "platform": "Bay 2 (KPHB Metro)", "total_seats": 40, "booked_seats": 19, "fare_inr": 540, "duration_min": 240, "next_stop": "LB Nagar"},

    # Vijayawada -> MGBS (Scenario 5 — live en-route buses)
    {"id": "BZA-701", "bus_no": "TS09 Z 9942", "route_id": "R-BZA", "service_type": "Garuda Plus AC", "dep_offset_min": -190, "platform": "Arrival PF 50 (MGBS)", "total_seats": 40, "booked_seats": 34, "fare_inr": 760, "duration_min": 300, "next_stop": "Choutuppal"},
    {"id": "BZA-702", "bus_no": "TS09 Z 8731", "route_id": "R-BZA", "service_type": "Rajadhani AC", "dep_offset_min": -115, "platform": "Arrival PF 49 (MGBS)", "total_seats": 40, "booked_seats": 27, "fare_inr": 620, "duration_min": 315, "next_stop": "Suryapet"},
    {"id": "BZA-703", "bus_no": "TS09 Z 7619", "route_id": "R-BZA", "service_type": "Super Luxury", "dep_offset_min": -260, "platform": "Arrival PF 48 (MGBS)", "total_seats": 36, "booked_seats": 31, "fare_inr": 480, "duration_min": 330, "next_stop": "LB Nagar"},

    # Karimnagar Express (Scenario 6 — seat availability & booking)
    {"id": "KMR-EXP-1", "bus_no": "TS02 Z 3304", "route_id": "R-KMR", "service_type": "Karimnagar Express", "dep_offset_min": 24, "platform": "Platform 8 (JBS)", "total_seats": 40, "booked_seats": 29, "fare_inr": 215, "duration_min": 225, "next_stop": "Shamirpet"},
    {"id": "KMR-SL-2", "bus_no": "TS02 Z 5190", "route_id": "R-KMR", "service_type": "Super Luxury", "dep_offset_min": 48, "platform": "Platform 10 (JBS)", "total_seats": 36, "booked_seats": 19, "fare_inr": 320, "duration_min": 205, "next_stop": "Siddipet"},
    {"id": "KMR-AC-3", "bus_no": "TS02 Z 9012", "route_id": "R-KMR", "service_type": "Rajadhani AC", "dep_offset_min": 75, "platform": "Platform 11 (JBS)", "total_seats": 40, "booked_seats": 12, "fare_inr": 465, "duration_min": 195, "next_stop": "Siddipet"},

    # Secunderabad -> Medchal (Scenario 7)
    {"id": "MDL-229", "bus_no": "TS09 Z 1841", "route_id": "R-MDL", "service_type": "City Ordinary (229)", "dep_offset_min": 7, "platform": "City Bay 4 (Secunderabad)", "total_seats": 45, "booked_seats": 24, "fare_inr": 25, "duration_min": 55, "next_stop": "Bowenpally"},
    {"id": "MDL-229M", "bus_no": "TS09 Z 2067", "route_id": "R-MDL", "service_type": "Metro Express (229M)", "dep_offset_min": 22, "platform": "City Bay 4 (Secunderabad)", "total_seats": 42, "booked_seats": 19, "fare_inr": 35, "duration_min": 45, "next_stop": "Suchitra"},
    {"id": "MDL-229S", "bus_no": "TS09 Z 2299", "route_id": "R-MDL", "service_type": "Metro Express (229S)", "dep_offset_min": 40, "platform": "City Bay 4 (Secunderabad)", "total_seats": 42, "booked_seats": 11, "fare_inr": 35, "duration_min": 45, "next_stop": "Kompally"},

    # Extras
    {"id": "NZB-401", "bus_no": "TS16 Z 4120", "route_id": "R-NZB", "service_type": "Super Luxury", "dep_offset_min": 32, "platform": "Platform 15 (JBS)", "total_seats": 36, "booked_seats": 20, "fare_inr": 340, "duration_min": 230, "next_stop": "Kamareddy"},
    {"id": "SDP-501", "bus_no": "TS36 Z 1902", "route_id": "R-SDP", "service_type": "Express", "dep_offset_min": 16, "platform": "Platform 8 (JBS)", "total_seats": 48, "booked_seats": 26, "fare_inr": 135, "duration_min": 140, "next_stop": "Pragnapur"},
    {"id": "MBNR-601", "bus_no": "TS06 Z 3045", "route_id": "R-MBNR", "service_type": "Express", "dep_offset_min": 20, "platform": "Platform 22 (MGBS)", "total_seats": 48, "booked_seats": 25, "fare_inr": 135, "duration_min": 150, "next_stop": "Shadnagar"},
]


CONTACTS: list[dict[str, Any]] = [
    {
        "category_en": "General Enquiry & E-Ticketing / Refunds",
        "category_te": "సాధారణ విచారణ & ఇ-టికెటింగ్ / రీఫండ్స్",
        "number": "040-69440000",
        "hours": "24/7 Toll Call Centre",
        "type": "primary",
    },
    {
        "category_en": "Alternate TGSRTC Call Centre",
        "category_te": "ప్రత్యామ్నాయ TGSRTC కాల్ సెంటర్",
        "number": "040-23450033",
        "hours": "24/7 Support Line",
        "type": "primary",
    },
    {
        "category_en": "Hyderabad City Bus Pass Helpline",
        "category_te": "హైదరాబాద్ సిటీ బస్ పాస్ హెల్ప్‌లైన్",
        "number": "8008204216",
        "hours": "08:00 AM – 08:00 PM (Working Days)",
        "type": "pass",
    },
    {
        "category_en": "Official Support Email",
        "category_te": "అధికారిక సపోర్ట్ ఇమెయిల్",
        "number": "online.support@tgsrtcbus.in",
        "hours": "Online Ticket & Refund Queries",
        "type": "email",
    },
    {
        "category_en": "Online Booking & Gamyam Tracking Portal",
        "category_te": "ఆన్‌లైన్ బుకింగ్ & గమ్యం లైవ్ ట్రాకింగ్",
        "number": "tgsrtcbus.in",
        "hours": "Web & TGSRTC Gamyam App",
        "type": "web",
    },
    {
        "category_en": "Women Safety / Emergency Helpline",
        "category_te": "మహిళా భద్రత / అత్యవసర హెల్ప్‌లైన్",
        "number": "181 / 100",
        "hours": "24/7 Emergency Response",
        "type": "emergency",
    },
]


# Waypoints for smooth live GPS corridor simulation
CORRIDOR_PATHS: dict[str, list[dict[str, Any]]] = {
    "R-BZA": [
        {"name": "Vijayawada (PNBS)", "name_te": "విజయవాడ (పీఎన్‌బీఎస్)", "lat": 16.5062, "lon": 80.6480},
        {"name": "Kodad", "name_te": "కోదాడ", "lat": 16.9981, "lon": 79.9617},
        {"name": "Suryapet", "name_te": "సూర్యాపేట", "lat": 17.1353, "lon": 79.6236},
        {"name": "Nakrekal", "name_te": "నకిరేకల్", "lat": 17.1636, "lon": 79.4294},
        {"name": "Choutuppal", "name_te": "చౌటుప్పల్", "lat": 17.2535, "lon": 78.8980},
        {"name": "LB Nagar", "name_te": "ఎల్బీ నగర్", "lat": 17.3457, "lon": 78.5522},
        {"name": "MGBS Hyderabad", "name_te": "ఎంజీబీఎస్ హైదరాబాద్", "lat": 17.3782, "lon": 78.4846},
    ],
    "R-WGL": [
        {"name": "MGBS Hyderabad", "name_te": "ఎంజీబీఎస్ హైదరాబాద్", "lat": 17.3782, "lon": 78.4846},
        {"name": "Uppal X Roads", "name_te": "ఉప్పల్", "lat": 17.4058, "lon": 78.5591},
        {"name": "Bhongir", "name_te": "భువనగిరి", "lat": 17.5103, "lon": 78.8889},
        {"name": "Jangaon", "name_te": "జనగామ", "lat": 17.7239, "lon": 79.1520},
        {"name": "Warangal / Hanamkonda", "name_te": "వరంగల్ / హన్మకొండ", "lat": 17.9689, "lon": 79.5941},
    ],
    "R-NLG": [
        {"name": "MGBS Hyderabad", "name_te": "ఎంజీబీఎస్ హైదరాబాద్", "lat": 17.3782, "lon": 78.4846},
        {"name": "LB Nagar", "name_te": "ఎల్బీ నగర్", "lat": 17.3457, "lon": 78.5522},
        {"name": "Choutuppal", "name_te": "చౌటుప్పల్", "lat": 17.2535, "lon": 78.8980},
        {"name": "Chityal", "name_te": "చిట్యాల", "lat": 17.2314, "lon": 79.1246},
        {"name": "Nalgonda", "name_te": "నల్గొండ", "lat": 17.0575, "lon": 79.2690},
    ],
    "R-KHM": [
        {"name": "Kukatpally (KPHB)", "name_te": "కుకట్‌పల్లి (కేపీహెచ్‌బీ)", "lat": 17.4948, "lon": 78.3996},
        {"name": "MGBS Hyderabad", "name_te": "ఎంజీబీఎస్", "lat": 17.3782, "lon": 78.4846},
        {"name": "LB Nagar", "name_te": "ఎల్బీ నగర్", "lat": 17.3457, "lon": 78.5522},
        {"name": "Suryapet", "name_te": "సూర్యాపేట", "lat": 17.1353, "lon": 79.6236},
        {"name": "Khammam", "name_te": "ఖమ్మం", "lat": 17.2473, "lon": 80.1514},
    ],
    "R-KMR": [
        {"name": "JBS Secunderabad", "name_te": "జేబీఎస్ సికింద్రాబాద్", "lat": 17.4486, "lon": 78.4979},
        {"name": "Shamirpet", "name_te": "షామీర్‌పేట్", "lat": 17.5964, "lon": 78.5734},
        {"name": "Siddipet", "name_te": "సిద్దిపేట", "lat": 18.1018, "lon": 78.8521},
        {"name": "Karimnagar", "name_te": "కరీంనగర్", "lat": 18.4386, "lon": 79.1288},
    ],
    "R-MDL": [
        {"name": "Secunderabad", "name_te": "సికింద్రాబాద్", "lat": 17.4344, "lon": 78.5013},
        {"name": "Bowenpally", "name_te": "బోయిన్‌పల్లి", "lat": 17.4682, "lon": 78.4806},
        {"name": "Kompally", "name_te": "కొంపల్లి", "lat": 17.5359, "lon": 78.4842},
        {"name": "Medchal", "name_te": "మెడ్చల్", "lat": 17.6297, "lon": 78.4814},
    ],
    "R-RGIA": [
        {"name": "Koti", "name_te": "కోటీ", "lat": 17.3869, "lon": 78.4845},
        {"name": "MGBS", "name_te": "ఎంజీబీఎస్", "lat": 17.3782, "lon": 78.4846},
        {"name": "Aramghar", "name_te": "ఆరాంఘర్", "lat": 17.3193, "lon": 78.4310},
        {"name": "RGIA Airport", "name_te": "శంషాబాద్ ఎయిర్‌పోర్ట్", "lat": 17.2403, "lon": 78.4294},
    ],
}


LIVE_FLEET_SPECS: list[dict[str, Any]] = [
    {"bus_id": "LIVE-BZA-1", "service_id": "BZA-701", "route_id": "R-BZA", "bus_no": "TS09 Z 9942", "service_type": "Garuda Plus AC", "label": "Vijayawada → MGBS", "label_te": "విజయవాడ → ఎంజీబీఎస్", "base_progress": 0.68, "speed_kmph": 72, "delay_min": 4, "cycle_sec": 420, "platform": "Arrival PF 50", "seats_free": 6, "total_seats": 40},
    {"bus_id": "LIVE-BZA-2", "service_id": "BZA-702", "route_id": "R-BZA", "bus_no": "TS09 Z 8731", "service_type": "Rajadhani AC", "label": "Vijayawada → MGBS", "label_te": "విజయవాడ → ఎంజీబీఎస్", "base_progress": 0.36, "speed_kmph": 64, "delay_min": 0, "cycle_sec": 460, "platform": "Arrival PF 49", "seats_free": 13, "total_seats": 40},
    {"bus_id": "LIVE-WGL-1", "service_id": "WGL-101", "route_id": "R-WGL", "bus_no": "TS09 Z 2408", "service_type": "Super Luxury", "label": "MGBS → Warangal", "label_te": "ఎంజీబీఎస్ → వరంగల్", "base_progress": 0.42, "speed_kmph": 58, "delay_min": 0, "cycle_sec": 360, "platform": "Platform 15", "seats_free": 14, "total_seats": 36},
    {"bus_id": "LIVE-NLG-1", "service_id": "NLG-202", "route_id": "R-NLG", "bus_no": "TS05 Z 4409", "service_type": "Deluxe", "label": "MGBS → Nalgonda", "label_te": "ఎంజీబీఎస్ → నల్గొండ", "base_progress": 0.54, "speed_kmph": 55, "delay_min": 2, "cycle_sec": 300, "platform": "Platform 29", "seats_free": 19, "total_seats": 40},
    {"bus_id": "LIVE-KHM-1", "service_id": "KHM-204", "route_id": "R-KHM", "bus_no": "TS04 Z 4512", "service_type": "Express (KHM-204)", "label": "Kukatpally → Khammam", "label_te": "కుకట్‌పల్లి → ఖమ్మం", "base_progress": 0.61, "speed_kmph": 59, "delay_min": 5, "cycle_sec": 400, "platform": "Bay 2 (KPHB)", "seats_free": 19, "total_seats": 48},
    {"bus_id": "LIVE-KMR-1", "service_id": "KMR-EXP-1", "route_id": "R-KMR", "bus_no": "TS02 Z 3304", "service_type": "Karimnagar Express", "label": "JBS → Karimnagar", "label_te": "జేబీఎస్ → కరీంనగర్", "base_progress": 0.47, "speed_kmph": 61, "delay_min": 0, "cycle_sec": 350, "platform": "Platform 8 (JBS)", "seats_free": 11, "total_seats": 40},
    {"bus_id": "LIVE-MDL-1", "service_id": "MDL-229M", "route_id": "R-MDL", "bus_no": "TS09 Z 2067", "service_type": "Metro Express (229M)", "label": "Secunderabad → Medchal", "label_te": "సికింద్రాబాద్ → మెడ్చల్", "base_progress": 0.31, "speed_kmph": 38, "delay_min": 0, "cycle_sec": 210, "platform": "City Bay 4", "seats_free": 23, "total_seats": 42},
    {"bus_id": "LIVE-RGIA-1", "service_id": "RGIA-AA", "route_id": "R-RGIA", "bus_no": "TS09 UA 9104", "service_type": "Pushpak Airport Liner", "label": "Koti → RGIA Airport", "label_te": "కోటీ → శంషాబాద్ ఎయిర్‌పోర్ట్", "base_progress": 0.58, "speed_kmph": 62, "delay_min": 0, "cycle_sec": 200, "platform": "Bay 3 / PF 42", "seats_free": 23, "total_seats": 34},
]


def _all_stops() -> list[dict[str, Any]]:
    seen = {s["code"] for s in STOPS}
    return list(STOPS) + [s for s in tg_catalog.EXTRA_STOPS if s["code"] not in seen]


def _all_corridors() -> dict[str, list[dict[str, Any]]]:
    merged = dict(CORRIDOR_PATHS)
    merged.update(tg_catalog.EXTRA_CORRIDOR_PATHS)
    return merged


def _all_live_specs() -> list[dict[str, Any]]:
    out = []
    for s in LIVE_FLEET_SPECS:
        item = dict(s)
        if item["route_id"] == "R-MDL":
            item.setdefault("category", "local_city")
        elif item["route_id"] == "R-RGIA":
            item.setdefault("category", "airport")
        elif item["route_id"] == "R-BZA":
            item.setdefault("category", "interstate")
        else:
            item.setdefault("category", "district")
        out.append(item)
    out.extend(tg_catalog.EXTRA_LIVE_FLEET)
    return out


ALL_CORRIDORS = _all_corridors()
ALL_LIVE_SPECS = _all_live_specs()


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize schema and seed fresh TGSRTC data."""
    with _DB_LOCK:
        conn = _connect()
        try:
            cur = conn.cursor()
            cur.executescript(
                """
                CREATE TABLE IF NOT EXISTS stops (
                    code TEXT PRIMARY KEY,
                    name_en TEXT NOT NULL,
                    name_te TEXT NOT NULL,
                    city TEXT NOT NULL,
                    lat REAL NOT NULL,
                    lon REAL NOT NULL,
                    platforms INTEGER NOT NULL,
                    is_hub INTEGER NOT NULL,
                    amenities TEXT NOT NULL,
                    aliases_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS routes (
                    id TEXT PRIMARY KEY,
                    origin TEXT NOT NULL,
                    dest TEXT NOT NULL,
                    via_en TEXT NOT NULL,
                    via_te TEXT NOT NULL,
                    distance_km INTEGER NOT NULL,
                    duration_min INTEGER NOT NULL,
                    frequency_min INTEGER NOT NULL,
                    first_bus TEXT NOT NULL,
                    last_bus TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    boarding_hub TEXT NOT NULL,
                    is_24x7 INTEGER NOT NULL,
                    alt_note_en TEXT NOT NULL,
                    alt_note_te TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS fares (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    route_id TEXT NOT NULL,
                    service_type TEXT NOT NULL,
                    fare_inr INTEGER NOT NULL,
                    seating TEXT NOT NULL,
                    ac INTEGER NOT NULL,
                    maha_lakshmi INTEGER NOT NULL,
                    notes TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS services (
                    id TEXT PRIMARY KEY,
                    bus_no TEXT NOT NULL,
                    route_id TEXT NOT NULL,
                    service_type TEXT NOT NULL,
                    dep_offset_min INTEGER NOT NULL,
                    platform TEXT NOT NULL,
                    total_seats INTEGER NOT NULL,
                    booked_seats INTEGER NOT NULL,
                    fare_inr INTEGER NOT NULL,
                    duration_min INTEGER NOT NULL,
                    next_stop TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS seat_holds (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    service_id TEXT NOT NULL,
                    seat_no INTEGER NOT NULL,
                    passenger_name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(service_id, seat_no)
                );

                CREATE TABLE IF NOT EXISTS contacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category_en TEXT NOT NULL,
                    category_te TEXT NOT NULL,
                    number TEXT NOT NULL,
                    hours TEXT NOT NULL,
                    type TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bus_directory (
                    route_no TEXT PRIMARY KEY,
                    service_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    zone TEXT NOT NULL,
                    origin TEXT NOT NULL,
                    dest TEXT NOT NULL,
                    via TEXT NOT NULL,
                    bus_type TEXT NOT NULL,
                    fare_inr INTEGER NOT NULL,
                    freq_min INTEGER NOT NULL,
                    first_bus TEXT NOT NULL,
                    last_bus TEXT NOT NULL,
                    maha_lakshmi INTEGER NOT NULL,
                    duration_min INTEGER NOT NULL,
                    platform TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS query_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query_text TEXT NOT NULL,
                    lang TEXT NOT NULL,
                    intent TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    source TEXT NOT NULL,
                    latency_ms REAL NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            import json

            cur.execute("DELETE FROM stops")
            for s in _all_stops():
                cur.execute(
                    "INSERT INTO stops VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (
                        s["code"], s["name_en"], s["name_te"], s["city"],
                        s["lat"], s["lon"], s["platforms"], s["is_hub"],
                        s["amenities"], json.dumps(s["aliases"], ensure_ascii=False),
                    ),
                )

            cur.execute("DELETE FROM bus_directory")
            for d in tg_catalog.BUS_DIRECTORY:
                cur.execute(
                    "INSERT OR REPLACE INTO bus_directory VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        d["route_no"], d["service_name"], d["category"], d["zone"],
                        d["origin"], d["dest"], d["via"], d["bus_type"], d["fare_inr"],
                        d["freq_min"], d["first_bus"], d["last_bus"], d["maha_lakshmi"],
                        d["duration_min"], d["platform"],
                    ),
                )

            cur.execute("DELETE FROM routes")
            for r in ROUTES:
                cur.execute(
                    "INSERT INTO routes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        r["id"], r["origin"], r["dest"], r["via_en"], r["via_te"],
                        r["distance_km"], r["duration_min"], r["frequency_min"],
                        r["first_bus"], r["last_bus"], r["platform"], r["boarding_hub"],
                        r["is_24x7"], r["alt_note_en"], r["alt_note_te"],
                    ),
                )

            cur.execute("DELETE FROM fares")
            for f in FARES:
                cur.execute(
                    "INSERT INTO fares (route_id, service_type, fare_inr, seating, ac, maha_lakshmi, notes) VALUES (?,?,?,?,?,?,?)",
                    (f["route_id"], f["service_type"], f["fare_inr"], f["seating"], f["ac"], f["maha_lakshmi"], f["notes"]),
                )

            cur.execute("DELETE FROM services")
            for svc in SERVICES:
                cur.execute(
                    "INSERT INTO services VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        svc["id"], svc["bus_no"], svc["route_id"], svc["service_type"],
                        svc["dep_offset_min"], svc["platform"], svc["total_seats"],
                        svc["booked_seats"], svc["fare_inr"], svc["duration_min"], svc["next_stop"],
                    ),
                )

            cur.execute("DELETE FROM contacts")
            for c in CONTACTS:
                cur.execute(
                    "INSERT INTO contacts (category_en, category_te, number, hours, type) VALUES (?,?,?,?,?)",
                    (c["category_en"], c["category_te"], c["number"], c["hours"], c["type"]),
                )

            # Seed deterministic initial reserved seats for Karimnagar Express (keeps seat grid realistic)
            cur.execute("SELECT COUNT(*) FROM seat_holds WHERE service_id='KMR-EXP-1'")
            if cur.fetchone()[0] == 0:
                now_str = datetime.now().isoformat(timespec="seconds")
                preset_booked = [
                    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 17, 18,
                    19, 21, 22, 23, 25, 26, 27, 29, 30, 31, 33, 34, 37,
                ]
                for seat_no in preset_booked:
                    cur.execute(
                        "INSERT OR IGNORE INTO seat_holds (service_id, seat_no, passenger_name, created_at) VALUES (?,?,?,?)",
                        ("KMR-EXP-1", seat_no, "Reserved", now_str),
                    )
            conn.commit()
        finally:
            conn.close()


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def get_stops() -> list[dict[str, Any]]:
    import json
    conn = _connect()
    try:
        rows = conn.execute("SELECT * FROM stops").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["aliases"] = json.loads(d.pop("aliases_json"))
            out.append(d)
        return out
    finally:
        conn.close()


def get_stop_map() -> dict[str, dict[str, Any]]:
    return {s["code"]: s for s in get_stops()}


def get_routes() -> list[dict[str, Any]]:
    conn = _connect()
    try:
        return [dict(r) for r in conn.execute("SELECT * FROM routes").fetchall()]
    finally:
        conn.close()


def get_route(route_id: str) -> dict[str, Any] | None:
    conn = _connect()
    try:
        row = conn.execute("SELECT * FROM routes WHERE id=?", (route_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def find_route_by_pair(origin_code: str | None, dest_code: str | None) -> dict[str, Any] | None:
    """Resolve route handling Hyderabad metro hub equivalents (MGBS/KOTI/JBS/SCB/KPHB)."""
    hyderabad_hubs = {"MGBS", "KOTI", "JBS", "SCB", "KPHB", "LBN", "UPL", "MDP", "ARM"}
    routes = get_routes()
    # Exact match
    if origin_code and dest_code:
        for r in routes:
            if r["origin"] == origin_code and r["dest"] == dest_code:
                return r
        # Reverse match
        for r in routes:
            if r["origin"] == dest_code and r["dest"] == origin_code:
                rev = dict(r)
                rev["reversed"] = True
                rev["origin"], rev["dest"] = r["dest"], r["origin"]
                return rev
        # Hub-equivalence match (e.g. Hyderabad -> Karimnagar matches JBS -> KMR)
        if origin_code in hyderabad_hubs:
            for r in routes:
                if r["origin"] in hyderabad_hubs and r["dest"] == dest_code:
                    return r
                if r["dest"] in hyderabad_hubs and r["origin"] == dest_code:
                    rev = dict(r)
                    rev["reversed"] = True
                    rev["origin"], rev["dest"] = r["dest"], r["origin"]
                    return rev
        if dest_code in hyderabad_hubs:
            for r in routes:
                if r["origin"] == origin_code and r["dest"] in hyderabad_hubs:
                    return r
                if r["dest"] == origin_code and r["origin"] in hyderabad_hubs:
                    rev = dict(r)
                    rev["reversed"] = True
                    rev["origin"], rev["dest"] = r["dest"], r["origin"]
                    return rev
    # Destination-only fallback
    if dest_code:
        for r in routes:
            if r["dest"] == dest_code:
                return r
        for r in routes:
            if r["origin"] == dest_code:
                rev = dict(r)
                rev["reversed"] = True
                rev["origin"], rev["dest"] = r["dest"], r["origin"]
                return rev
    # Origin-only fallback (e.g. Vijayawada live bus)
    if origin_code:
        for r in routes:
            if r["origin"] == origin_code:
                return r
    return None


def get_fares(route_id: str) -> list[dict[str, Any]]:
    conn = _connect()
    try:
        rows = conn.execute("SELECT * FROM fares WHERE route_id=? ORDER BY fare_inr ASC", (route_id,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_services(route_id: str) -> list[dict[str, Any]]:
    now = datetime.now()
    conn = _connect()
    try:
        rows = conn.execute("SELECT * FROM services WHERE route_id=? ORDER BY dep_offset_min ASC", (route_id,)).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            dep_dt = now + timedelta(minutes=d["dep_offset_min"])
            arr_dt = dep_dt + timedelta(minutes=d["duration_min"])
            d["departure_time"] = dep_dt.strftime("%I:%M %p")
            d["arrival_time"] = arr_dt.strftime("%I:%M %p")
            holds_cnt = conn.execute("SELECT COUNT(*) FROM seat_holds WHERE service_id=?", (d["id"],)).fetchone()[0]
            if d["id"] == "KMR-EXP-1":
                d["booked_seats"] = holds_cnt
            else:
                d["booked_seats"] = min(d["total_seats"], d["booked_seats"] + holds_cnt)
            d["available_seats"] = max(0, d["total_seats"] - d["booked_seats"])
            out.append(d)
        return out
    finally:
        conn.close()


def get_seat_map(service_id: str = "KMR-EXP-1") -> dict[str, Any]:
    conn = _connect()
    try:
        svc = conn.execute("SELECT * FROM services WHERE id=?", (service_id,)).fetchone()
        if not svc:
            return {"error": "Service not found"}
        booked_rows = conn.execute(
            "SELECT seat_no, passenger_name FROM seat_holds WHERE service_id=?", (service_id,)
        ).fetchall()
        booked_map = {r["seat_no"]: r["passenger_name"] for r in booked_rows}
        total = svc["total_seats"]
        seats = []
        for n in range(1, total + 1):
            seats.append({
                "seat_no": n,
                "status": "booked" if n in booked_map else "available",
                "type": "window" if n % 4 in (1, 0) else "aisle",
                "ladies": n in (1, 2, 5, 6),
                "holder": booked_map.get(n),
            })
        avail_count = sum(1 for s in seats if s["status"] == "available")
        return {
            "service_id": service_id,
            "bus_no": svc["bus_no"],
            "service_type": svc["service_type"],
            "platform": svc["platform"],
            "fare_inr": svc["fare_inr"],
            "total_seats": total,
            "available_seats": avail_count,
            "booked_seats": total - avail_count,
            "seats": seats,
        }
    finally:
        conn.close()


def hold_seat(service_id: str, seat_no: int, passenger_name: str = "Commuter") -> dict[str, Any]:
    with _DB_LOCK:
        conn = _connect()
        try:
            svc = conn.execute("SELECT * FROM services WHERE id=?", (service_id,)).fetchone()
            if not svc:
                return {"ok": False, "error": "Service not found"}
            if seat_no < 1 or seat_no > svc["total_seats"]:
                return {"ok": False, "error": "Invalid seat number"}
            existing = conn.execute(
                "SELECT 1 FROM seat_holds WHERE service_id=? AND seat_no=?", (service_id, seat_no)
            ).fetchone()
            if existing:
                return {"ok": False, "error": f"Seat {seat_no} is already booked."}
            conn.execute(
                "INSERT INTO seat_holds (service_id, seat_no, passenger_name, created_at) VALUES (?,?,?,?)",
                (service_id, seat_no, passenger_name[:40] or "Commuter", datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
        finally:
            conn.close()
    return {"ok": True, "seat_no": seat_no, "pnr": f"TG{int(time.time()) % 1000000:06d}", "seat_map": get_seat_map(service_id)}


def get_contacts() -> list[dict[str, Any]]:
    conn = _connect()
    try:
        return [dict(r) for r in conn.execute("SELECT * FROM contacts").fetchall()]
    finally:
        conn.close()


def find_nearest_stops(lat: float, lon: float, limit: int = 5) -> list[dict[str, Any]]:
    stops = get_stops()
    routes = get_routes()
    scored = []
    for s in stops:
        dist = haversine_km(lat, lon, s["lat"], s["lon"])
        connected = [
            r["id"] for r in routes if r["origin"] == s["code"] or r["dest"] == s["code"]
        ]
        # Estimate travel time (walk if < 2km else auto/drive)
        eta_min = max(2, round(dist * 12)) if dist < 2.0 else max(5, round(dist * 3.0))
        mode = "walk" if dist < 2.0 else "drive"
        scored.append({
            **s,
            "distance_km": round(dist, 2),
            "eta_min": eta_min,
            "mode": mode,
            "routes": connected,
        })
    scored.sort(key=lambda x: x["distance_km"])
    return scored[:limit]


def _interpolate_path(path: list[dict[str, Any]], progress: float) -> tuple[float, float, dict[str, Any], dict[str, Any]]:
    progress = max(0.02, min(0.98, progress))
    segs = len(path) - 1
    scaled = progress * segs
    idx = min(segs - 1, int(scaled))
    local_t = scaled - idx
    p0, p1 = path[idx], path[idx + 1]
    lat = p0["lat"] + (p1["lat"] - p0["lat"]) * local_t
    lon = p0["lon"] + (p1["lon"] - p0["lon"]) * local_t
    return lat, lon, p0, p1


def get_live_buses(category: str | None = None) -> list[dict[str, Any]]:
    """Compute smoothly animated real-time positions & ETAs from wall-clock time."""
    t_now = time.time()
    now_dt = datetime.now()
    buses = []
    for spec in ALL_LIVE_SPECS:
        if category and category != "all" and spec.get("category") != category:
            continue
        path = ALL_CORRIDORS.get(spec["route_id"])
        if not path:
            continue
        route = get_route(spec["route_id"])
        if route:
            dur = route["duration_min"]
            dist_km = route["distance_km"]
        else:
            # Estimate duration/distance from corridor endpoints
            d_km = haversine_km(path[0]["lat"], path[0]["lon"], path[-1]["lat"], path[-1]["lon"]) * 1.24
            dist_km = max(12, round(d_km))
            dur = max(35, round(dist_km / (0.42 if spec.get("category") == "local_city" else 0.78)))
        # Gentle forward looping progress between 0.12 and 0.94 so buses never stall
        raw_p = (spec["base_progress"] + (t_now / spec["cycle_sec"])) % 1.0
        progress = 0.12 + 0.82 * raw_p
        lat, lon, prev_pt, next_pt = _interpolate_path(path, progress)
        eta_min = max(4, round(dur * (1.0 - progress) + spec["delay_min"]))
        eta_time = (now_dt + timedelta(minutes=eta_min)).strftime("%I:%M %p")
        remaining_km = max(1, round(dist_km * (1.0 - progress)))
        jitter = round(math.sin(t_now / 7.0 + spec["base_progress"] * 10) * 4)
        speed = max(20, spec["speed_kmph"] + jitter)

        seats_free = spec["seats_free"]
        if spec["service_id"] == "KMR-EXP-1":
            sm = get_seat_map("KMR-EXP-1")
            seats_free = sm.get("available_seats", seats_free)

        buses.append({
            "bus_id": spec["bus_id"],
            "service_id": spec["service_id"],
            "route_id": spec["route_id"],
            "category": spec.get("category", "district"),
            "bus_no": spec["bus_no"],
            "service_type": spec["service_type"],
            "label": spec["label"],
            "label_te": spec["label_te"],
            "lat": round(lat, 5),
            "lon": round(lon, 5),
            "progress_pct": round(progress * 100),
            "last_checkpoint": prev_pt["name"],
            "last_checkpoint_te": prev_pt["name_te"],
            "next_checkpoint": next_pt["name"],
            "next_checkpoint_te": next_pt["name_te"],
            "remaining_km": remaining_km,
            "eta_min": eta_min,
            "eta_time": eta_time,
            "delay_min": spec["delay_min"],
            "status": "On Time" if spec["delay_min"] <= 2 else f"Delayed {spec['delay_min']} min",
            "status_te": "సమయానికి ఉంది" if spec["delay_min"] <= 2 else f"{spec['delay_min']} ని. ఆలస్యం",
            "speed_kmph": speed,
            "platform": spec["platform"],
            "seats_free": seats_free,
            "total_seats": spec["total_seats"],
            "path": path,
            "updated_at": now_dt.strftime("%H:%M:%S"),
        })
    return buses


def get_directory(q: str = "", category: str = "all", zone: str = "", limit: int = 100) -> list[dict[str, Any]]:
    """Search across all Telangana districts, Pushpak airport routes, inter-state & Hyderabad local city buses."""
    conn = _connect()
    try:
        rows = [dict(r) for r in conn.execute("SELECT * FROM bus_directory").fetchall()]
    finally:
        conn.close()

    stop_map = get_stop_map()
    q_low = (q or "").strip().lower()
    out = []
    for r in rows:
        if category and category != "all" and r["category"] != category:
            continue
        if zone and zone != "all" and r["zone"].lower() != zone.lower():
            continue
        orig_s = stop_map.get(r["origin"], {})
        dest_s = stop_map.get(r["dest"], {})
        r["origin_name_en"] = orig_s.get("name_en", r["origin"])
        r["origin_name_te"] = orig_s.get("name_te", r["origin"])
        r["dest_name_en"] = dest_s.get("name_en", r["dest"])
        r["dest_name_te"] = dest_s.get("name_te", r["dest"])
        # Link live corridor id if available
        live_match = next((b["route_id"] for b in ALL_LIVE_SPECS if b["service_id"] == r["route_no"]), None)
        r["live_route_id"] = live_match
        if q_low:
            hay = " ".join([
                r["route_no"], r["service_name"], r["zone"], r["via"], r["bus_type"],
                r["origin_name_en"], r["origin_name_te"], r["dest_name_en"], r["dest_name_te"],
            ]).lower()
            if q_low not in hay:
                continue
        out.append(r)
    return out[:limit]


def get_directory_zones() -> list[str]:
    conn = _connect()
    try:
        rows = conn.execute("SELECT DISTINCT zone FROM bus_directory ORDER BY zone").fetchall()
        return [r[0] for r in rows]
    finally:
        conn.close()


def lookup_bus_by_number(raw_text: str) -> dict[str, Any] | None:
    """Detect explicit TGSRTC city/district route numbers like 10H, 49M, 218, 127K, 290U, Pushpak AJ."""
    import re
    norm = re.sub(r"[^a-z0-9\-]", " ", (raw_text or "").lower())
    tokens = set(norm.split())
    directory = get_directory(limit=200)
    # Match Pushpak letters specifically
    for letter in ("aa", "ac", "aj", "al", "ak"):
        if "pushpak" in norm and letter in tokens:
            return next((d for d in directory if d["route_no"] == f"PUSHPAK-{letter.upper()}"), None)
    for d in directory:
        rn = d["route_no"].lower()
        # Only match short iconic city numbers / explicit alphanumeric codes safely
        if rn in tokens:
            return d
        if re.match(r"^\d{1,3}[a-z]?$", rn) and re.search(rf"(?<![a-z0-9]){re.escape(rn)}(?![a-z0-9])", norm):
            return d
    return None


def build_dynamic_pair(origin_code: str, dest_code: str) -> dict[str, Any] | None:
    """Generate realistic TGSRTC route, tariff-based fares, and departures for ANY pair of the 71 stops."""
    stop_map = get_stop_map()
    o = stop_map.get(origin_code)
    d = stop_map.get(dest_code)
    if not o or not d or origin_code == dest_code:
        return None

    # First check if a curated directory service directly connects them (either direction)
    directory = get_directory(limit=200)
    direct = next(
        (x for x in directory if (x["origin"] == origin_code and x["dest"] == dest_code) or (x["origin"] == dest_code and x["dest"] == origin_code)),
        None,
    )

    air_km = haversine_km(o["lat"], o["lon"], d["lat"], d["lon"])
    road_km = max(5, round(air_km * 1.26))
    is_city_local = road_km <= 42 and (o["city"] in ("Hyderabad", "Secunderabad", "Medchal–Malkajgiri", "Rangareddy", "Sangareddy") and d["city"] in ("Hyderabad", "Secunderabad", "Medchal–Malkajgiri", "Rangareddy", "Sangareddy"))

    if direct:
        dur = direct["duration_min"]
        via_en = direct["via"]
        freq = direct["freq_min"]
        first_b, last_b = direct["first_bus"], direct["last_bus"]
        platform = direct["platform"]
        route_no = direct["route_no"]
        bus_type = direct["bus_type"]
    elif is_city_local:
        dur = max(20, round(road_km * 2.4))
        via_en = f"{o['name_en']} → City Arterial Connector → {d['name_en']}"
        freq = 15 if road_km < 20 else 20
        first_b, last_b = "05:00", "23:00"
        platform = f"City Bay ({o['code']})"
        route_no = f"CITY-{o['code']}{d['code']}"
        bus_type = "City Ordinary / Metro Express"
    else:
        dur = max(45, round(road_km / 0.72))
        via_en = f"{o['name_en']} → Highway Link (via MGBS/JBS if connecting) → {d['name_en']}"
        freq = 30 if road_km < 180 else 60
        first_b, last_b = "04:45", "22:30"
        platform = f"District Bay ({o['code']})"
        route_no = f"TS-{o['code']}-{d['code']}"
        bus_type = "Express / Deluxe / Super Luxury"

    # Tariff-based realistic fare estimation (INR)
    if is_city_local:
        fares = [
            {"service_type": "City Ordinary", "fare_inr": max(15, round(road_km * 1.1 / 5) * 5), "seating": "City Bus", "ac": 0, "maha_lakshmi": 1, "notes": "All stops (Maha Lakshmi FREE for women)"},
            {"service_type": "Metro Express", "fare_inr": max(20, round(road_km * 1.5 / 5) * 5), "seating": "Limited Stop", "ac": 0, "maha_lakshmi": 1, "notes": "Faster city commute"},
            {"service_type": "Metro Luxury AC / e-Metro", "fare_inr": max(35, round(road_km * 2.5 / 5) * 5), "seating": "AC City Bus", "ac": 1, "maha_lakshmi": 0, "notes": "Air-conditioned city bus"},
        ]
    else:
        fares = [
            {"service_type": "Palle Velugu", "fare_inr": max(30, round(road_km * 1.05 / 5) * 5), "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Village & town link"},
            {"service_type": "Express", "fare_inr": max(45, round(road_km * 1.32 / 5) * 5), "seating": "3+2 Non-AC", "ac": 0, "maha_lakshmi": 1, "notes": "Fast inter-district express"},
            {"service_type": "Deluxe", "fare_inr": max(65, round(road_km * 1.65 / 5) * 5), "seating": "2+2 Non-AC", "ac": 0, "maha_lakshmi": 0, "notes": "Comfortable cushion seats"},
            {"service_type": "Super Luxury", "fare_inr": max(85, round(road_km * 1.98 / 5) * 5), "seating": "2+2 Push-back", "ac": 0, "maha_lakshmi": 0, "notes": "Reclining seats"},
        ]
        if road_km >= 100:
            fares.append({"service_type": "Rajadhani AC", "fare_inr": max(180, round(road_km * 2.65 / 10) * 10), "seating": "2+2 AC Seater", "ac": 1, "maha_lakshmi": 0, "notes": "AC highway coach"})
        if road_km >= 180:
            fares.append({"service_type": "Garuda Plus / Lahari AC", "fare_inr": max(320, round(road_km * 3.25 / 10) * 10), "seating": "2+1 AC Sleeper / Multi-axle", "ac": 1, "maha_lakshmi": 0, "notes": "Overnight luxury AC"})

    now = datetime.now()
    services = []
    for idx, off in enumerate((12, 12 + freq, 12 + freq * 2)):
        dep_dt = now + timedelta(minutes=off)
        f_item = fares[min(idx, len(fares) - 1)]
        services.append({
            "id": f"{route_no}-{idx+1}",
            "bus_no": f"TS09 Z {2100 + (abs(hash(route_no)) + idx * 173) % 7000}",
            "route_id": direct["route_no"] if direct else f"DYN-{o['code']}-{d['code']}",
            "service_type": f"{bus_type} ({route_no})" if idx == 0 else f_item["service_type"],
            "dep_offset_min": off,
            "departure_time": dep_dt.strftime("%I:%M %p"),
            "arrival_time": (dep_dt + timedelta(minutes=dur)).strftime("%I:%M %p"),
            "platform": platform,
            "total_seats": 45 if is_city_local else 40,
            "available_seats": 18 + (idx * 5) % 16,
            "fare_inr": f_item["fare_inr"],
            "duration_min": dur,
        })

    return {
        "route": {
            "id": direct["route_no"] if direct else f"DYN-{o['code']}-{d['code']}",
            "origin": origin_code,
            "dest": dest_code,
            "via_en": via_en,
            "via_te": f"{o['name_te']} → {d['name_te']}",
            "distance_km": road_km,
            "duration_min": dur,
            "frequency_min": freq,
            "first_bus": first_b,
            "last_bus": last_b,
            "platform": platform,
            "boarding_hub": o["name_en"],
            "is_24x7": 1 if (direct and direct["category"] == "airport") else 0,
            "alt_note_en": "Estimated via TGSRTC statewide tariff & real road distance (live feed ready for official Gamyam/GTFS integration).",
            "alt_note_te": "TGSRTC రాష్ట్రవ్యాప్త టారిఫ్ మరియు అసలు రోడ్డు దూరం ఆధారంగా లెక్కించబడింది (అధికారిక Gamyam API కి సిద్ధంగా ఉంది).",
        },
        "fares": fares,
        "services": services,
        "is_direct_directory": bool(direct),
        "directory_entry": direct,
    }


def log_query(query_text: str, lang: str, intent: str, confidence: float, source: str, latency_ms: float) -> None:
    try:
        with _DB_LOCK:
            conn = _connect()
            try:
                conn.execute(
                    "INSERT INTO query_logs (query_text, lang, intent, confidence, source, latency_ms, created_at) VALUES (?,?,?,?,?,?,?)",
                    (query_text[:300], lang, intent, round(confidence, 4), source, round(latency_ms, 2), datetime.now().isoformat(timespec="seconds")),
                )
                conn.commit()
            finally:
                conn.close()
    except Exception:
        pass


def get_offline_bundle() -> dict[str, Any]:
    """Export compact snapshot cached by Service Worker / localStorage for Offline Mode."""
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "stops": get_stops(),
        "routes": get_routes(),
        "fares": {r["id"]: get_fares(r["id"]) for r in get_routes()},
        "services": {r["id"]: get_services(r["id"]) for r in get_routes()},
        "contacts": get_contacts(),
        "corridor_paths": CORRIDOR_PATHS,
    }


if __name__ == "__main__":
    init_db()
    print(f"Initialized TGSRTC database at {DB_PATH} with {len(STOPS)} stops, {len(ROUTES)} routes, {len(SERVICES)} services.")
