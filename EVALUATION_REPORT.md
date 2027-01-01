# TGSRTC Mithra AI — Multilingual NLP Evaluation Report

- **Generated:** `2026-12-30T14:29:39`
- **Engine:** TGSRTC Mithra Hybrid Multilingual NLP v1.0 (Char-3gram Cosine + Morphological Lexicon + Optional Gemini 2.5 Flash RAG)
- **Total Benchmark Queries:** `64` (English, Telugu, and Tenglish across all 8 hackathon scenarios)

## Key Metrics

| Metric | Value | Target |
| :--- | :---: | :---: |
| **Intent Classification Accuracy** | **100.0%** (64/64) | ≥ 90% |
| **Destination Entity Extraction** | **100.0%** (56/56) | ≥ 90% |
| **Average Response Latency** | **7.52 ms** | < 100 ms |
| **P50 / P95 Latency** | **6.33 ms / 19.69 ms** | < 150 ms |

## Accuracy by Language

| Language | Correct / Total | Accuracy |
| :--- | :---: | :---: |
| `en` | 32 / 32 | **100.0%** |
| `te` | 24 / 24 | **100.0%** |
| `tenglish` | 8 / 8 | **100.0%** |

## Accuracy by Hackathon Scenario

| Scenario | Correct / Total | Accuracy |
| :--- | :---: | :---: |
| S1 Next Bus | 8 / 8 | **100.0%** |
| S2 Fare | 8 / 8 | **100.0%** |
| S3 Last Bus | 8 / 8 | **100.0%** |
| S4 Route | 8 / 8 | **100.0%** |
| S5 Live Track | 8 / 8 | **100.0%** |
| S6 Seats | 8 / 8 | **100.0%** |
| S7 Frequency | 8 / 8 | **100.0%** |
| S8 Support | 8 / 8 | **100.0%** |

## Misclassifications

Zero failures on the 64-query multilingual benchmark suite!
