# Threat Triage Service

A defensive phishing and malware triage API. A client submits a URL and receives a job ID straight away. The analysis (a verdict, a 0-100 risk score, the evidence, and a plain-English explanation) runs in the background.

> **Status:** early development (Week 1). `POST /scan` requires an API key, validates input, and returns a job ID. Jobs are not yet queued, stored, or analyzed.

## Setup (Windows, CMD)

Requires Python 3.12.

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

### Create an API key

The API only accepts requests that carry a valid key. The server stores just the key's SHA-256 hash, never the key itself.

1. Copy the settings template:
   ```cmd
   copy .env.example .env
   ```
2. Generate a key and its hash:
   ```cmd
   python -c "import secrets, hashlib; k='tt_'+secrets.token_urlsafe(32); print('KEY: ', k); print('HASH:', hashlib.sha256(k.encode()).hexdigest())"
   ```
3. Paste the **HASH** into `.env` as `API_KEY_HASH=...`.
4. Keep the **KEY** private (for example in a password manager). Clients send it with each request.

`.env` is gitignored and must never be committed. The app refuses to start if `API_KEY_HASH` is not set.

## Run the API

```cmd
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for interactive API docs where you can try each endpoint. Click **Authorize** and paste your key first.

## API

### Authentication

Every request must include your key in the `X-API-Key` header:

```
X-API-Key: tt_your_key_here
```

A missing or wrong key returns `401 Unauthorized`. The server hashes the key it receives and compares it to the stored hash in constant time, which prevents timing attacks. In production the API must run over HTTPS, because headers travel unencrypted over plain HTTP.

### `POST /scan`

Submit a URL for analysis.

Request (with the `X-API-Key` header):
```json
{"url": "https://example.com"}
```

Example with curl (curl is built into Windows 10 and 11):
```cmd
curl -X POST http://127.0.0.1:8000/scan -H "X-API-Key: tt_your_key_here" -H "Content-Type: application/json" -d "{\"url\": \"https://example.com\"}"
```

Response (`202 Accepted`):
```json
{"job_id": "3f2a9c1e-...", "status": "queued"}
```

`202` means the job was accepted for later processing. Results will be retrieved with `GET /scan/{job_id}` (not built yet).

**Input validation:** the request is rejected with `422` if:
- the URL is not `http` or `https` (for example `javascript:`, `file://`, `ftp://`)
- the URL is malformed or too long
- the body contains fields other than `url`

## Tests

```cmd
python -m pytest
```

Tests use their own made-up key (set in `tests/conftest.py`), so they don't need your `.env`.

## Project layout

```
app/
  main.py              creates the FastAPI app
  config.py            settings loaded from .env (pydantic-settings)
  api/routes_scan.py   the /scan endpoint
  api/deps.py          shared dependencies (API-key check)
  schemas/scan.py      request/response models (validation)
tests/
  conftest.py          test setup (test API key)
  test_scan.py         API and auth tests
.env.example           template for .env (copy it and fill in real values)
```
