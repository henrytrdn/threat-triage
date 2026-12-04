# Tests for the /scan endpoint.
import pytest
from fastapi.testclient import TestClient
from app.main import app
import uuid
from tests.conftest import TEST_API_KEY

AUTH = {"X-API-Key": TEST_API_KEY}
client = TestClient(app)

def is_valid_uuid(val):
    try:
        uuid.UUID(str(val))
        return True
    except ValueError:
        return False

# URL Tests
def test_valid_url():
    response = client.post("/scan", json={"url": "https://example.com"}, headers=AUTH)
    assert response.status_code == 202
    assert response.json()["status"] == "queued"
    assert is_valid_uuid(response.json()["job_id"])

@pytest.mark.parametrize("payload", [
    {"url": "javascript:malicious"},
    {"url": "file://malicious.com"},
    {"url": "ftp://ftp.example.com"},
    {"url": "https//example.com"},
    {"url": "https://example.com", "admin": True},
    {"url": "https://example.com/" + "a" * 3000},
    {},
])
def test_invalid_url(payload):
    assert client.post("/scan", json=payload, headers=AUTH).status_code == 422

def test_unique_job_id():
    response_1 = client.post("/scan", json={"url": "https://example1.com"}, headers=AUTH)
    response_2 = client.post("/scan", json={"url": "https://example2.com"}, headers=AUTH)
    assert response_1.json()["job_id"] != response_2.json()["job_id"]

# Authentication Tests
def test_no_header_authentication():
    assert client.post("/scan", json={"url": "https://example.com"}).status_code == 401

def test_wrong_key_authentication():
    assert client.post("/scan", json={"url": "https://example.com"}, headers={"X-API-Key": "tt_wrong"}).status_code == 401