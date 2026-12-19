# Airtel Customer Experience Analytics (Synthetic Project)

> **Disclaimer:** All subscribers, tickets, usage, churn labels and policy articles are synthetic. This is not Airtel customer data or official Airtel policy. The 48-hour SLA and rupee cost assumptions are illustrative.

## Project overview

An offline, reproducible Python project demonstrating five connected stages:
- **A:** Ingest and validate subscriber, usage and paginated ticket stand-ins.
- **B:** Load clean data into constrained SQLite tables, run SQL summaries and build subscriber features.
- **C:** Measure 48-hour ticket resolution performance and run statistical tests.
- **D:** Train a churn model, audit leakage and select a contact threshold using illustrative rupee costs.
- **E:** Retrieve answers from a fictional policy library, refuse selected unsafe/out-of-scope requests and build a prioritised open-ticket queue.

## How to run

Python 3.10+ is required. The pipeline uses only the Python standard library and runs offline.

Run these commands from the repository root, in order:

```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/airtel-customer-experience-analytics.git
cd airtel-customer-experience-analytics
python --version
```

Optional virtual environment:

**Windows PowerShell**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies and run the complete pipeline:

```bash
python -m pip install -r requirements.txt
python run_all.py
python -m unittest discover -s tests -v
```

Optional Part E console query:

```bash
python -m src.part_e --query "How do I raise a billing dispute?"
```

`run_all.py` regenerates deterministic synthetic stand-ins, executes Parts A–E in dependency order and writes results under `outputs/`.

## Repository outputs

| File | Purpose |
|---|---|
| `outputs/part_a_quality.json` | Ingestion, accepted/rejected/duplicate and simulated retry counts |
| `outputs/clean_subscribers.csv` | Normalized subscriber records |
| `outputs/clean_tickets.csv` | Validated support tickets |
| `outputs/clean_usage.csv` | Six-month usage records |
| `outputs/part_b_metrics.json` | SQLite integrity, row counts and SQL summaries |
| `outputs/airtel_analytics.sqlite` | Relational SQLite database |
| `outputs/features.csv` | Subscriber-level model features and synthetic label |
| `outputs/part_c_statistics.json` | SLA rate, confidence interval and hypothesis tests |
| `outputs/part_d_metrics.json` | Model metrics, leakage audit, selected threshold and cost |
| `outputs/churn_scores.csv` | Holdout churn probabilities and contact flags |
| `outputs/part_e_metrics.json` | Policy assistant evaluation and refusal results |
| `outputs/priority_queue.csv` | Ranked subscribers with open tickets |
| `outputs/run_manifest.json` | Run metadata and output inventory |

## Part A — Data ingestion and quality

### A-1. Ticket ingestion
Tickets are read from a local paginated service stand-in. The script calculates page count from page size and records the configured simulated rate-limit event and bounded retry. No live API is called.

### A-2. Subscriber cleaning
Subscriber IDs are trimmed and uppercased, plan names are normalized, and numeric fields are parsed. Invalid IDs, plans, non-positive bills, unparseable values and out-of-range flags/counts are rejected. Duplicate subscriber IDs are counted; the first valid occurrence is retained.

### A-3. Ticket validation
Tickets must have a unique non-empty ID, refer to a retained subscriber, contain valid timestamps and use allowed priority/status values. A resolved ticket must have a resolution time no earlier than creation. Invalid and duplicate rows are excluded and counted.

### A-4. Quality evidence
`outputs/part_a_quality.json` records raw, accepted, rejected and duplicate counts, usage-row count, pages, requests and simulated retries. The clean CSVs are the data passed to later parts. Use the generated JSON as the source of truth for exact counts.

## Part B — Database and SQL

### B-1. Integrity constraints
SQLite tables use primary keys, foreign keys, `CHECK` constraints and an index for ticket lookup by subscriber. Part B reports `PRAGMA integrity_check` and `PRAGMA foreign_key_check`.

### B-2. Relational design
`subscribers` stores one row per subscriber; `usage` stores monthly usage linked to subscribers; `tickets` stores support cases linked to subscribers. Subscriber-to-usage and subscriber-to-ticket relationships are one-to-many.

### B-3. Feature engineering
Usage is aggregated to average and total data per subscriber. Tickets are aggregated to total and open-ticket counts. These aggregates are joined to plan, bill, tenure, auto-pay, complaint and late-payment attributes to create `outputs/features.csv`, one row per subscriber.

### B-4. Database evidence
`outputs/part_b_metrics.json` reports integrity, foreign-key violations, source and feature row counts, ticket status counts and plan-level summaries. A successful integrity check and zero foreign-key violations indicate the generated database passed those checks.

## Part C — Service performance statistics

### C-1. SLA definition
A resolved ticket meets the project's illustrative SLA when elapsed time from creation to resolution is at most 48 hours. The rate is qualifying resolved tickets divided by all valid resolved tickets.

### C-2. Observed result
The verified run shown during project execution reported approximately **79.81%** resolved within 48 hours, compared with the assumed **90%** target (about 10.19 percentage points lower). `outputs/part_c_statistics.json` is authoritative for the committed run.

### C-3. Uncertainty and target test
A Wilson 95% confidence interval is calculated for the observed proportion. A one-sided large-sample normal test compares the rate with 90%, with the alternative that the true rate is lower. Interpret the p-value alongside the interval and sample size.

### C-4. Priority comparison
The script compares high- and low-priority within-48-hour proportions using a pooled two-proportion z-test. This is an association in synthetic observational data, not evidence that priority assignment causes the difference. The test uses a large-sample approximation.

## Part D — Churn modelling

### D-1. Prediction target
A standard-library logistic regression predicts the synthetic `churned_next_month` label. `outputs/churn_scores.csv` contains holdout subscriber IDs, probabilities, actual synthetic labels and contact flags.

### D-2. Leakage audit
The target label and post-outcome fields are excluded from model features. Numeric scaling parameters are fitted on training data only. The audit is reported in `outputs/part_d_metrics.json`. This checks the fields in this exercise; it cannot guarantee the absence of every possible real-world leakage source.

### D-3. Cost-based threshold
Illustrative costs are ₹1,500 per false negative and ₹250 per false positive. Thresholds from 0.05 to 0.95 in 0.05 steps are evaluated on validation data; the minimum-cost threshold is selected. The verified run selected **0.20**. Check the metrics JSON for the committed run's exact threshold.

### D-4. Model results and limitations
The metrics JSON reports validation performance at 0.50 and the selected threshold, test performance, confusion-matrix counts, estimated cost and majority-class baseline accuracy. The verified run reported test cost **₹46,500** at the selected threshold. Logistic regression is lightweight and interpretable but may miss nonlinear patterns. Labels and costs are synthetic/illustrative, and real deployment would require calibration and later-period validation.

## Part E — Policy assistant and prioritisation

### E-1. Validated extraction
A deterministic extractor maps recognised words to a controlled ticket category list and derives a simple priority from urgency phrases. Unknown categories are marked invalid. This is a small demonstration, not a production language parser.

### E-2. Grounded retrieval
The assistant tokenizes the question and fictional policy articles, ranks them by lexical token overlap and returns the best article only when its score meets a minimum. It returns the policy ID with the answer. Low-evidence questions are escalated rather than guessed. Lexical retrieval is transparent and offline but weak on paraphrases.

### E-3. Guard rails
Requests mentioning passwords, OTPs, card numbers, CVV or PINs are refused, as are selected out-of-scope requests. Insufficient policy evidence triggers human escalation. `outputs/part_e_metrics.json` records evaluation cases and refusals. Keyword checks are incomplete and are not a production security boundary.

### E-4. Priority queue
For each subscriber with an open ticket and a churn score, the oldest open ticket is selected. A heuristic score combines churn probability, ticket age and ticket priority; results are sorted into `outputs/priority_queue.csv`. The verified run produced **262 candidates**. This is a triage aid, not a causal estimate of retention impact.

## Trade-off ledger

| Part | Alternatives compared | Choice | Evidence | Cost of choice |
|---|---|---|---|---|
| A | Live API vs offline stand-in; permissive import vs validation | Local paginated stand-in, bounded simulated retry and validation | `part_a_quality.json` | Does not test live API/authentication; strict rejection may discard repairable rows |
| B | Flat files vs normalized relational tables plus derived features | Constrained SQLite tables and a feature table | `part_b_metrics.json` | Features must be rebuilt after source changes |
| C | Mean resolution time vs 48-hour pass rate with uncertainty | 48-hour rate, Wilson interval and proportion tests | `part_c_statistics.json` | One threshold can hide category-specific experience; tests use approximations |
| D | Majority baseline vs logistic regression; 0.50 vs cost-selected threshold | Logistic regression and validation cost threshold | `part_d_metrics.json` | Simple model may miss nonlinearities; cost assumptions and calibration affect threshold |
| E | Semantic/hosted retrieval vs offline lexical retrieval; answer vs abstain | Lexical retrieval with refusal and escalation | `part_e_metrics.json` | Weak paraphrase handling; keyword guard rails are incomplete |
| E queue | Churn-only ranking vs combined ticket/churn heuristic | Combined score | `priority_queue.csv` | Heuristic is not causal and needs operational/fairness review |

## Decision memo

**To:** Customer Experience Leadership  
**From:** Customer Experience Analytics Team  
**Subject:** Synthetic pilot findings and recommended actions  
**Snapshot:** 31 October 2026

### Decision
Treat this repository as a reproducible prototype and use it to shape a human-reviewed pilot. Do not use synthetic churn predictions, thresholds, queue rankings or fictional policy answers to make real customer decisions.

### Evidence
- The verified synthetic run measured approximately 79.81% of resolved tickets within the illustrative 48-hour target, below the assumed 90% target.
- The churn threshold selected on validation data was 0.20 under illustrative false-negative and false-positive costs; the verified test cost was ₹46,500.
- The policy assistant retrieved some fictional policy answers and refused selected unsafe/out-of-scope prompts.
- The verified priority queue contained 262 synthetic candidates with open tickets.

The committed output files are the source of truth. If a later run changes a metric, update this memo from the newly generated files; do not hand-edit metric outputs.

### Recommended actions
1. Investigate ticket categories and priority groups with lower 48-hour resolution rates; validate findings with service owners.
2. Before training on real churn, define the outcome window, verify labels, remove post-outcome information and test on a later time period.
3. Have Finance and Retention validate missed-churn and unnecessary-contact costs, channel capacity and customer fatigue before selecting a production threshold.
4. Keep a human in the loop for outreach and monitor contact outcomes, opt-outs, fairness and service recovery.
5. Replace the fictional policy library with approved, version-controlled policy documents and strengthen privacy, security and escalation controls.
6. Establish data ownership, refresh cadence, monitoring, audit logs and rollback procedures before production deployment.

### Risks and caveats
All data and policy text are synthetic. The SLA and rupee costs are assumptions, not Airtel commitments. The churn label is simulated; the model is a baseline; retrieval is lexical; and guard rails are keyword-based. These results demonstrate workflow reproducibility, not real-world business performance or causal impact.

## Final submission checklist

Before submitting, confirm that the repository contains every item in the official brief: the four supplied files verbatim; all scripts; `queries.sql`; `schema.sql`; generated and cleaned data; all required output files; both test files; `pytest.ini`; `requirements.txt`; `.gitignore`; and this README. The current project foundation may not yet include every one of those assignment-specific files.

The exact original wording of the 17 required answers was not included in the information available while drafting this README. The A-1 to E-4 sections above document the implemented workflow; if the official brief has different question wording, map each answer to that wording before submission.

## Disclaimer
Educational synthetic demonstration only. Not affiliated with or endorsed by Airtel.
