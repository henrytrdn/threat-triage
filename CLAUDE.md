# Threat Triage Service

## Project overview
A phishing and malware triage service. A user submits a URL, email (.eml), or file through an API. The system analyzes it, produces a verdict (benign / suspicious / malicious), a 0-100 risk score, the evidence behind it, and a plain-English explanation written by an LLM.

This is a portfolio project to demonstrate skills in: backend APIs and databases, networking, cybersecurity, and applied AI. It is purely **defensive**. Quality, testing, documentation, and measurable results matter more than feature count.

## About me (the developer)
- I am new to this project's setup and tooling. Explain what you are doing and why, in simple terms, before and while making changes.
- Work in small steps. Do one milestone task at a time, then stop so I can review and run it.
- When introducing a new tool, library, or concept, give a short explanation of its role.
- Prefer simple, readable code over clever code. Add comments where the "why" is not obvious.
- Ask before making big structural decisions or adding dependencies not listed here.

## Environment
- OS: Windows. Shell: CMD. Python 3.12 in a virtual environment (`.venv`).
- The system default Python is 3.14, so always create the venv with the py launcher: `py -3.12 -m venv .venv`. Some planned libraries (yara-python, XGBoost) may lack 3.14 wheels.
- Activate the venv before running anything: `.venv\Scripts\activate`
- Install the project and dev tools: `pip install -e ".[dev]"`
- Use `python -m pytest` to run tests.
- Docker Desktop will be used for Postgres and Redis (from week 1).
- Use Windows-compatible commands and paths in anything you tell me to run.
- Git is initialized. Commit in small logical steps with clear messages. Never commit `.env`, `.venv`, datasets, models, or samples.

## Architecture (request flow)
```
Client -> FastAPI (auth, validation, rate limits)
       -> Redis queue -> Celery workers
       -> Analyzers (URL / Email / File), run in locked-down containers
       -> Feature extraction
       -> ML classifier + rule engine (+ YARA) + threat-intel lookups
       -> Score aggregation (0-100 + verdict)
       -> LLM explanation (grounded only in the evidence)
       -> Postgres (results + audit log)
       -> Dashboard / API response
```
1. FastAPI receives `POST /scan`, authenticates (API key), validates input with Pydantic, applies rate limits, creates a job, and immediately returns `{job_id, status: "queued"}`. It does no slow work itself.
2. Redis holds the job queue, rate-limit counters, and cached lookups. Celery workers (a pool of reusable processes) pull jobs and run them.
3. Analyzers gather evidence. Untrusted content is only handled in isolated Docker containers.
4. Scoring combines rules, YARA hits, threat-intel results, and an ML probability.
5. The LLM only explains structured evidence. It never decides the verdict.
6. Results are stored in Postgres. Clients poll `GET /scan/{job_id}`.

## Tech stack
- API: Python, FastAPI, Pydantic (pydantic-settings for config)
- Queue and workers: Redis, Celery
- Database: Postgres, SQLAlchemy, Alembic migrations
- ML: scikit-learn, XGBoost or LightGBM, MLflow for experiment tracking
- Detection: YARA (yara-python), oletools, Python `email` library, python-whois, dnspython
- Threat intel: URLhaus and MalwareBazaar (abuse.ch), VirusTotal API, OpenPhish feed
- Isolation and deployment: Docker, Docker Compose
- Frontend (late): simple React or HTMX dashboard
- Ops: pytest, GitHub Actions CI, Prometheus and Grafana

## Planned folder structure
Create folders only when they are needed. Do not scaffold empty folders ahead of time.
```
threat-triage/
  CLAUDE.md, README.md, .gitignore, .env.example, docker-compose.yml, pyproject.toml
  app/        main.py, config.py, api/ (routes_scan.py, deps.py), schemas/, db/ (models.py, session.py, migrations/)
  worker/     celery_app.py, tasks.py
  analyzers/  url/, email/, file/, intel/
  scoring/    rules.py, aggregate.py
  ml/         features.py, train.py, evaluate.py, models/ (gitignored)
  llm/        explain.py, prompts.py
  rules/      YARA rule files
  tests/      mirrors the code folders
  docs/       architecture diagram, threat model
  scripts/    data download, feed sync
  data/       datasets and feeds (gitignored)
  samples/    harmless test files only (gitignored)
```
Keep detection logic in `analyzers/` independent of web code in `app/`. Keep ML training in `ml/` separate from serving-time scoring in `scoring/`.

## Component details
**URL analyzer:** lexical features (length, entropy, subdomain depth, digit ratio, suspicious TLDs, lookalike/punycode brand domains), WHOIS domain age, DNS records, TLS certificate age/issuer, redirect chain, and (later, in a sandbox) page analysis such as cross-domain credential forms and hidden iframes.

**Email analyzer:** parse .eml, check SPF/DKIM/DMARC results, compare From vs Reply-To vs Return-Path, extract URLs and attachments and pass them to the other analyzers, flag urgency and credential-harvesting language.

**File analyzer (static analysis only):** SHA-256, magic-byte file type, entropy, PE headers/imports/strings, Office macro and embedded-object extraction (oletools), YARA matching, hash reputation lookups.

**Threat intel:** check locally synced feeds first (fast, private), then rate-limited APIs (VirusTotal) only when needed. Cache every result in Redis with an expiry. A "not found" result means *unknown*, never *safe*.

**Scoring:** combine rules, YARA, threat intel, and calibrated ML probability into a 0-100 score and a verdict. Store every contributing signal so each verdict is traceable.

**LLM explanation:** input is structured evidence JSON; output is a short analyst-friendly summary that cites only that evidence. Every claim must map to a real evidence field.

## Security requirements (non-negotiable)
- **Defensive only.** Do not write malware, exploits, phishing pages, or anything that generates or improves malicious content.
- **Static analysis only.** Never execute submitted files. Dynamic detonation is out of scope.
- **No real malware in the project folder.** For tests use harmless files only, such as the EICAR test string. Real samples are only ever handled inside an isolated VM, never on my main machine or in a synced folder (OneDrive).
- **Treat all submitted content as hostile**, including page text and email bodies.
- **Prompt-injection defense:** content from pages and emails must never be able to change the LLM's instructions. Include tests for this.
- **SSRF protection:** when fetching URLs, block private, loopback, and link-local IP ranges, re-check after redirects, and limit redirects, size, and time.
- **Input limits:** file size caps, zip-bomb and decompression-bomb protection, strict content-type checks.
- **Container isolation:** analyzers run with no network except via a controlled egress proxy, a read-only filesystem, dropped capabilities, and CPU/memory limits.
- **Secrets:** API keys live in `.env` (gitignored) and are read through `config.py`. Never hardcode them or log them. Maintain `.env.example`.
- **Auth and abuse:** API keys hashed in the database (never plaintext), rate limiting, and an audit log of who submitted what and when.
- Respect the terms and rate limits of external APIs. Fetching suspicious URLs reveals my IP, so route fetches through a dedicated egress proxy or VPN.

## Data sources
- Phishing URLs: PhishTank (if accessible), OpenPhish, URLhaus
- Benign domains: Tranco list
- Malware hashes: MalwareBazaar (hashes and metadata only)
- Emails: Nazario phishing corpus, Enron dataset as benign baseline
- Split train/test **by time** (train on older, test on newer) to avoid leakage. Report precision, recall, false-positive rate, and ROC/PR curves, and compare against a rules-only baseline.

## Milestones
| Week | Goal |
|---|---|
| 1 | FastAPI skeleton, auth, Postgres schema, Redis queue, Celery worker, docker-compose |
| 2 | URL analyzer with lexical and domain features |
| 3 | Train and evaluate the URL classifier (MLflow) |
| 4 | Email parsing, SPF/DKIM/DMARC checks |
| 5 | File static analysis, YARA, hash reputation |
| 6 | Score aggregation, LLM explanation layer, prompt-injection tests |
| 7 | Dashboard, metrics (Prometheus/Grafana), load testing |
| 8 | Hardening, documentation, written threat model, demo video |

Realistic minimum scope if time is short: URL analyzer + email analyzer + explanation layer. File analysis is optional.

## Current status
- [x] Claude Code installed; project folder created; git initialized; venv created
- [ ] Week 1, step 1: minimal FastAPI app with `POST /scan` (accepts a URL, validates it, returns a job ID) and a pytest test

## Definition of done for each task
- Code runs on Windows in the venv.
- A pytest test covers the new behavior, and the full test suite passes.
- Any new dependency is added to `pyproject.toml`.
- I understand what was changed (summarize it simply).
- README or docs are updated when behavior or setup changes.

## What I want to be able to say in interviews
- Why each design choice was made and what the trade-offs were.
- How the service protects itself from hostile input (threat model).
- Measured results: detection metrics, latency, throughput.
- Honest limitations (evasion, concept drift, unknown vs safe).