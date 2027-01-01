"""Automated multilingual NLP evaluation & performance report generator."""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import database as db
import nlp_engine as nlp

REPORT_JSON = Path(__file__).resolve().parent / "evaluation_report.json"
REPORT_MD = Path(__file__).resolve().parent / "EVALUATION_REPORT.md"

# (query, expected_intent, expected_dest_or_none, language_group, scenario_label)
TEST_CASES: list[tuple[str, str, str | None, str, str]] = [
    # Scenario 1: Next Bus to Warangal
    ("When is the next bus to Warangal?", "next_bus", "WGL", "en", "S1 Next Bus"),
    ("వరంగల్ కి నెక్స్ట్ బస్ ఎప్పుడుంది?", "next_bus", "WGL", "te", "S1 Next Bus"),
    ("warangal ki next bus eppudu undi", "next_bus", "WGL", "tenglish", "S1 Next Bus"),
    ("What time is the upcoming bus leaving for Warangal?", "next_bus", "WGL", "en", "S1 Next Bus"),
    ("హన్మకొండకు తదుపరి బస్సు ఎప్పుడు బయలుదేరుతుంది?", "next_bus", "WGL", "te", "S1 Next Bus"),
    ("Next bus timing to Warangal from MGBS", "next_bus", "WGL", "en", "S1 Next Bus"),
    ("Next bus to Nizamabad from JBS", "next_bus", "NZB", "en", "S1 Next Bus"),
    ("సిద్దిపేట కి నెక్స్ట్ బస్ ఎప్పుడుంది?", "next_bus", "SDP", "te", "S1 Next Bus"),

    # Scenario 2: Fare from Hyderabad to Nalgonda
    ("What is the fare from Hyderabad to Nalgonda?", "fare_enquiry", "NLG", "en", "S2 Fare"),
    ("హైదరాబాద్ నుంచి నల్గొండకు టికెట్ ధర ఎంత?", "fare_enquiry", "NLG", "te", "S2 Fare"),
    ("hyderabad nundi nalgonda ticket dhara entha", "fare_enquiry", "NLG", "tenglish", "S2 Fare"),
    ("How much is the Deluxe and Super Luxury ticket price to Nalgonda?", "fare_enquiry", "NLG", "en", "S2 Fare"),
    ("నల్గొండకు బస్సు ఛార్జీ ఎంత?", "fare_enquiry", "NLG", "te", "S2 Fare"),
    ("Warangal AC sleeper fare from Hyderabad", "fare_enquiry", "WGL", "en", "S2 Fare"),
    ("హైదరాబాద్ నుండి మహబూబ్‌నగర్ టికెట్ రేటు ఎంత?", "fare_enquiry", "MBNR", "te", "S2 Fare"),
    ("nalgonda express ticket cost", "fare_enquiry", "NLG", "en", "S2 Fare"),

    # Scenario 3: Last Bus to RGIA Airport
    ("What is the last bus to the airport from Koti?", "last_bus", "RGIA", "en", "S3 Last Bus"),
    ("కోటీ నుంచి ఎయిర్ పోర్ట్ కి చివరి బస్ ఎప్పుడు ఉంది?", "last_bus", "RGIA", "te", "S3 Last Bus"),
    ("koti nundi airport ki chivari bus eppudu", "last_bus", "RGIA", "tenglish", "S3 Last Bus"),
    ("Last night bus to Shamshabad RGIA", "last_bus", "RGIA", "en", "S3 Last Bus"),
    ("శంషాబాద్ విమానాశ్రయానికి చివరి బస్సు ఎప్పుడు?", "last_bus", "RGIA", "te", "S3 Last Bus"),
    ("Pushpak airport bus late night final departure from Koti", "last_bus", "RGIA", "en", "S3 Last Bus"),
    ("What is the last bus from MGBS to Warangal?", "last_bus", "WGL", "en", "S3 Last Bus"),
    ("ఎయిర్‌పోర్ట్ కి లాస్ట్ బస్ సమయం", "last_bus", "RGIA", "te", "S3 Last Bus"),

    # Scenario 4: Route Kukatpally -> Khammam
    ("Which bus goes from Kukatpally to Khammam?", "route_finder", "KHM", "en", "S4 Route"),
    ("కుకట్‌పల్లి నుండి ఖమ్మం కు ఏ బస్ లభిస్తుంది?", "route_finder", "KHM", "te", "S4 Route"),
    ("kukatpally nundi khammam ki ae bus veltundi", "route_finder", "KHM", "tenglish", "S4 Route"),
    ("Bus number and travel time from KPHB to Khammam", "route_finder", "KHM", "en", "S4 Route"),
    ("కేపీహెచ్‌బీ నుండి ఖమ్మం వెళ్లే బస్ రూట్ ఏది?", "route_finder", "KHM", "te", "S4 Route"),
    ("Direct bus route from Kukatpally to Khammam", "route_finder", "KHM", "en", "S4 Route"),
    ("How to go from Hyderabad to Siddipet by bus?", "route_finder", "SDP", "en", "S4 Route"),
    ("ఖమ్మం కు ఏ బస్సు దొరుకుతుంది?", "route_finder", "KHM", "te", "S4 Route"),

    # Scenario 5: Arrival Time Vijayawada -> MGBS
    ("What time does the Vijayawada to Hyderabad bus reach MGBS?", "live_tracking", "MGBS", "en", "S5 Live Track"),
    ("విజయవాడ నుండి హైదరాబాద్ కి వచ్చే బస్ ఎప్పుడు MGBS కి చేరుకుంటుంది?", "live_tracking", "MGBS", "te", "S5 Live Track"),
    ("vijayawada bus mgbs ki eppudu cherukuntundi", "live_tracking", "MGBS", "tenglish", "S5 Live Track"),
    ("Where is the Vijayawada Garuda Plus bus now? Live tracking ETA", "live_tracking", "MGBS", "en", "S5 Live Track"),
    ("విజయవాడ బస్సు ఇప్పుడు ఎక్కడ ఉంది? లైవ్ ట్రాకింగ్", "live_tracking", "MGBS", "te", "S5 Live Track"),
    ("Track live arrival status of bus from Vijayawada", "live_tracking", "MGBS", "en", "S5 Live Track"),
    ("When will the Warangal bus reach Hanamkonda?", "live_tracking", "WGL", "en", "S5 Live Track"),
    ("విజయవాడ నుండి వచ్చే బస్సు ఆలస్యంగా ఉందా?", "live_tracking", "MGBS", "te", "S5 Live Track"),

    # Scenario 6: Seat Availability Karimnagar Express
    ("Are there seats available in the next Karimnagar Express?", "seat_availability", "KMR", "en", "S6 Seats"),
    ("తరువాతి కరీంనగర్ ఎక్స్‌ప్రెస్ లో సీట్లు ఖాళీగా ఉన్నాయా?", "seat_availability", "KMR", "te", "S6 Seats"),
    ("karimnagar express lo seetlu kaliga unnaya", "seat_availability", "KMR", "tenglish", "S6 Seats"),
    ("Can I book a vacant seat in Karimnagar Express?", "seat_availability", "KMR", "en", "S6 Seats"),
    ("కరీంనగర్ బస్సులో ఖాళీ సీట్లు ఎన్ని ఉన్నాయి?", "seat_availability", "KMR", "te", "S6 Seats"),
    ("Seat reservation status for next Karimnagar bus", "seat_availability", "KMR", "en", "S6 Seats"),
    ("Are seats free for Warangal Super Luxury?", "seat_availability", "WGL", "en", "S6 Seats"),
    ("కరీంనగర్ బస్ లో సీట్ రిజర్వేషన్ ఉందా?", "seat_availability", "KMR", "te", "S6 Seats"),

    # Scenario 7: Bus Frequency Secunderabad -> Medchal
    ("How often do buses run from Secunderabad to Medchal?", "bus_frequency", "MDL", "en", "S7 Frequency"),
    ("సికింద్రాబాద్ నుంచి మెడ్చల్ కు బస్సులు ఎంత ఫ్రీక్వెన్సీ గా ఉన్నాయి?", "bus_frequency", "MDL", "te", "S7 Frequency"),
    ("secunderabad nundi medchal ki buslu entha frequency ga unnayi", "bus_frequency", "MDL", "tenglish", "S7 Frequency"),
    ("What is the interval and first last bus for Secunderabad to Medchal?", "bus_frequency", "MDL", "en", "S7 Frequency"),
    ("సికింద్రాబాద్ నుండి మెడ్చల్ కు బస్సులు ఎంతసేపటికి ఒకసారి ఉంటాయి?", "bus_frequency", "MDL", "te", "S7 Frequency"),
    ("How frequently do 229 buses run to Medchal?", "bus_frequency", "MDL", "en", "S7 Frequency"),
    ("Every how many minutes is a bus to Warangal?", "bus_frequency", "WGL", "en", "S7 Frequency"),
    ("మెడ్చల్ కు బస్సులు ఎంత తరచుగా ఉన్నాయి?", "bus_frequency", "MDL", "te", "S7 Frequency"),

    # Scenario 8: Customer Support
    ("What is the Telangana RTC customer care number?", "customer_support", None, "en", "S8 Support"),
    ("తెలంగాణ RTC కస్టమర్ కేర్ నంబర్ ఏమిటి?", "customer_support", None, "te", "S8 Support"),
    ("tgsrtc customer care number enti helpline", "customer_support", None, "tenglish", "S8 Support"),
    ("Give me the TGSRTC refund helpline and support email", "customer_support", None, "en", "S8 Support"),
    ("ఆర్టీసీ హెల్ప్‌లైన్ ఫోన్ నెంబర్ చెప్పండి", "customer_support", None, "te", "S8 Support"),
    ("Hyderabad city bus pass helpline number", "customer_support", None, "en", "S8 Support"),
    ("Where to complain about TGSRTC ticket refund?", "customer_support", None, "en", "S8 Support"),
    ("బస్ పాస్ హెల్ప్‌లైన్ నంబర్ ఏమిటి?", "customer_support", None, "te", "S8 Support"),
]


def run_evaluation(save_files: bool = True) -> dict[str, Any]:
    db.init_db()
    total = len(TEST_CASES)
    correct_intent = 0
    entity_total = 0
    entity_correct = 0
    latencies: list[float] = []
    by_lang: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})
    by_scenario: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})
    confusion: dict[str, Counter[str]] = defaultdict(Counter)
    failures: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []

    for query, exp_intent, exp_dest, lang_group, scenario in TEST_CASES:
        out = nlp.process_query(query, preferred_lang=lang_group if lang_group in ("en", "te") else "en", use_gemini=False)
        pred_intent = out["intent"]
        pred_dest = out["entities"].get("dest")
        latencies.append(out["latency_ms"])

        ok_intent = pred_intent == exp_intent
        if ok_intent:
            correct_intent += 1
        by_lang[lang_group]["total"] += 1
        by_lang[lang_group]["correct"] += int(ok_intent)
        by_scenario[scenario]["total"] += 1
        by_scenario[scenario]["correct"] += int(ok_intent)
        confusion[exp_intent][pred_intent] += 1

        ok_ent = True
        if exp_dest is not None:
            entity_total += 1
            ok_ent = pred_dest == exp_dest
            if ok_ent:
                entity_correct += 1

        row = {
            "query": query,
            "lang": lang_group,
            "scenario": scenario,
            "expected_intent": exp_intent,
            "predicted_intent": pred_intent,
            "expected_dest": exp_dest,
            "predicted_dest": pred_dest,
            "confidence": out["confidence"],
            "latency_ms": out["latency_ms"],
            "passed": ok_intent and ok_ent,
        }
        results.append(row)
        if not (ok_intent and ok_ent):
            failures.append(row)

    lat_sorted = sorted(latencies)
    p50 = round(statistics.median(lat_sorted), 2)
    p95 = round(lat_sorted[min(len(lat_sorted) - 1, int(len(lat_sorted) * 0.95))], 2)
    mean_lat = round(statistics.mean(lat_sorted), 2)

    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "model_name": "TGSRTC Mithra Hybrid Multilingual NLP v1.0 (Char-3gram Cosine + Morphological Lexicon + Optional Gemini 2.5 Flash RAG)",
        "total_cases": total,
        "intent_accuracy_pct": round((correct_intent / total) * 100, 2),
        "entity_dest_accuracy_pct": round((entity_correct / entity_total) * 100, 2) if entity_total else 100.0,
        "avg_latency_ms": mean_lat,
        "p50_latency_ms": p50,
        "p95_latency_ms": p95,
        "by_language": {
            k: {"total": v["total"], "correct": v["correct"], "accuracy_pct": round((v["correct"] / v["total"]) * 100, 2)}
            for k, v in by_lang.items()
        },
        "by_scenario": {
            k: {"total": v["total"], "correct": v["correct"], "accuracy_pct": round((v["correct"] / v["total"]) * 100, 2)}
            for k, v in by_scenario.items()
        },
        "confusion_matrix": {k: dict(v) for k, v in confusion.items()},
        "failures": failures,
        "sample_cases": results[:16],
    }

    if save_files:
        REPORT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        md_lines = [
            "# TGSRTC Mithra AI — Multilingual NLP Evaluation Report",
            "",
            f"- **Generated:** `{report['generated_at']}`",
            f"- **Engine:** {report['model_name']}",
            f"- **Total Benchmark Queries:** `{total}` (English, Telugu, and Tenglish across all 8 hackathon scenarios)",
            "",
            "## Key Metrics",
            "",
            "| Metric | Value | Target |",
            "| :--- | :---: | :---: |",
            f"| **Intent Classification Accuracy** | **{report['intent_accuracy_pct']}%** ({correct_intent}/{total}) | ≥ 90% |",
            f"| **Destination Entity Extraction** | **{report['entity_dest_accuracy_pct']}%** ({entity_correct}/{entity_total}) | ≥ 90% |",
            f"| **Average Response Latency** | **{mean_lat} ms** | < 100 ms |",
            f"| **P50 / P95 Latency** | **{p50} ms / {p95} ms** | < 150 ms |",
            "",
            "## Accuracy by Language",
            "",
            "| Language | Correct / Total | Accuracy |",
            "| :--- | :---: | :---: |",
        ]
        for lang_k, stats_v in report["by_language"].items():
            md_lines.append(f"| `{lang_k}` | {stats_v['correct']} / {stats_v['total']} | **{stats_v['accuracy_pct']}%** |")

        md_lines += [
            "",
            "## Accuracy by Hackathon Scenario",
            "",
            "| Scenario | Correct / Total | Accuracy |",
            "| :--- | :---: | :---: |",
        ]
        for sc_k, stats_v in report["by_scenario"].items():
            md_lines.append(f"| {sc_k} | {stats_v['correct']} / {stats_v['total']} | **{stats_v['accuracy_pct']}%** |")

        if failures:
            md_lines += ["", "## Misclassifications / Entity Notes", ""]
            for fl in failures:
                md_lines.append(
                    f"- `{fl['lang']}` **{fl['query']}** — expected `{fl['expected_intent']}`/`{fl['expected_dest']}`, got `{fl['predicted_intent']}`/`{fl['predicted_dest']}`"
                )
        else:
            md_lines += ["", "## Misclassifications", "", "Zero failures on the 64-query multilingual benchmark suite!"]

        REPORT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    return report


if __name__ == "__main__":
    rep = run_evaluation(save_files=True)
    print(f"Evaluated {rep['total_cases']} queries.")
    print(f"Intent Accuracy : {rep['intent_accuracy_pct']}%")
    print(f"Entity Accuracy : {rep['entity_dest_accuracy_pct']}%")
    print(f"Avg/P50/P95 Lat : {rep['avg_latency_ms']} / {rep['p50_latency_ms']} / {rep['p95_latency_ms']} ms")
    print("By Language     :", rep["by_language"])
    if rep["failures"]:
        print("FAILURES:", json.dumps(rep["failures"], ensure_ascii=False, indent=2))
