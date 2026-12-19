# Airtel Customer Experience Analytics — Synthetic End-to-End Project

**Offline, reproducible, standard-library-only Python project.** All data and policies are fictional.
This is not Airtel customer data or actual Airtel policy.

## Run
Python 3.10+:
```bash
python run_all.py
python -m unittest discover -s tests -v
```
No internet, API keys, or third-party packages are required. The pipeline regenerates synthetic
stand-ins (1,200 subscribers, six months of usage, three months of tickets) ending 2026-10-31.

## Flow
Generator → **A** clean ingestion → **B** constrained SQLite + feature table → **C** SLA statistics
→ **D** churn model + leakage audit + rupee threshold → **E** policy assistant + priority queue.

## Parts
- **A:** Simulated paginated/rate-limited ticket API, retry accounting, subscriber cleanup,
  schema validation, deduplication, quarantine counts. Outputs `clean_subscribers.csv`,
  `clean_tickets.csv`, `clean_usage.csv`, `part_a_quality.json`.
- **B:** SQLite primary/foreign keys and CHECK constraints; SQL aggregates; one-row-per-subscriber
  feature table. Outputs `airtel_analytics.sqlite`, `features.csv`, `part_b_metrics.json`.
- **C:** Operational SLA assumption: 90% resolved within 48 hours. Wilson 95% interval,
  one-sided test against 90%, high-vs-low two-proportion test. Output `part_c_statistics.json`.
- **D:** Standard-library logistic regression, stable 60/20/20 split, leakage audit, validation
  threshold search. Cost assumptions: false negative ₹1,500; false positive ₹250.
  Outputs `churn_scores.csv`, `part_d_metrics.json`.
- **E:** Validated field extraction, lexical policy retrieval, sensitive/out-of-scope refusal,
  CLI console and combined-risk outreach queue. Outputs `part_e_metrics.json`, `priority_queue.csv`.

## Trade-off ledger (measured results are in outputs/)
| Part | Alternatives and measured comparison | Choice | Cost |
|---|---|---|---|
| A validation | Accepted/rejected/duplicate counts in `part_a_quality.json`; permissive import vs strict checks | Normalize safe formatting; quarantine invalid IDs/values | Excludes malformed-but-potentially-repairable rows |
| A API | One request per page vs retry-once simulation; requests/retries in quality JSON | Bounded retry | Adds latency; stand-in is not a live API |
| B storage | Normalized source rows vs denormalized feature rows in `part_b_metrics.json` | Relational SQLite + derived feature table | Aggregates must be refreshed after source changes |
| C SLA | Observed 48-hour rate and CI vs assumed 90% target | One clear 48-hour threshold | Hides priority-specific expectations |
| D threshold | Validation cost at 0.50 vs minimum-cost threshold in `part_d_metrics.json` | Rupee-cost threshold | Depends on illustrative costs and probability calibration |
| D model | Logistic model vs majority baseline metrics | Interpretable logistic regression | May sacrifice lift versus complex ensembles |
| E retrieval | Lexical overlap score and refusal counts in `part_e_metrics.json` | Offline lexical retrieval + refusal | Weaker paraphrase/semantic understanding |
| E queue | Churn probability vs combined ticket-age/priority score in queue | Combined score | Heuristic ranking, not causal impact |

## Important limitations
The 90%/48-hour SLA and rupee costs are project assumptions, not Airtel commitments. Churn labels
are synthetic. Statistical p-values use large-sample normal approximations. The API is a local
stand-in. The policy library is fictional. Do not deploy this project for real customer decisions.
