# Threat Triage Service

A defensive phishing and malware triage API. A client submits a URL and receives a job ID straight away. The analysis (a verdict, a 0-100 risk score, the evidence, and a plain-English explanation) runs in the background.

> **Status:** early development (Week 1). `POST /scan` validates input and returns a job ID. Jobs are not yet queued, stored, or analyzed.

## Setup (Windows, CMD)

Requires Python 3.12.

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## Run the API

```cmd
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for interactive API docs where you can try each endpoint.

## API

### `POST /scan`

Submit a URL for analysis.

Request:
```json
{"url": "https://example.com"}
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

## Project layout

```
app/
  main.py              creates the FastAPI app
  api/routes_scan.py   the /scan endpoint
  schemas/scan.py      request/response models (validation)
tests/
  test_scan.py         API tests
```
