"""Tests for scan endpoint."""
import secrets
import pytest
from fastapi.testclient import TestClient
from backend.app import app
from backend.db import SessionLocal
import json

client = TestClient(app)

# Get auth token
def configure_dev_login(monkeypatch):
    password = secrets.token_urlsafe(24)
    monkeypatch.setenv("DEV_LOGIN_USERNAME", "pytest-user")
    monkeypatch.setenv("DEV_LOGIN_PASSWORD", password)
    return password


def get_token(monkeypatch):
    password = configure_dev_login(monkeypatch)
    response = client.post(
        "/auth/login",
        json={"username": "pytest-user", "password": password}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


class TestScanEndpoint:

    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_login(self, monkeypatch):
        """Test user login."""
        password = configure_dev_login(monkeypatch)
        response = client.post(
            "/auth/login",
            json={"username": "pytest-user", "password": password}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid(self, monkeypatch):
        """Test login with invalid credentials."""
        configure_dev_login(monkeypatch)
        response = client.post(
            "/auth/login",
            json={"username": "pytest-user", "password": "wrongpass"}
        )
        assert response.status_code == 401

    def test_scan_endpoint_requires_auth(self):
        """Test that scan endpoint requires authentication."""
        response = client.post("/api/v1/scan")
        assert response.status_code == 403

    def test_scan_with_base64_image(self, monkeypatch):
        """Test scan endpoint with base64 image."""
        token = get_token(monkeypatch)
        headers = {"Authorization": f"Bearer {token}"}

        response = client.post(
            "/api/v1/scan",
            headers=headers,
            data={
                "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "scan_id" in data
        assert "items" in data
        assert data["points_awarded"] == 10

    def test_get_features(self):
        """Test features endpoint."""
        response = client.get("/api/v1/features")
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "FoodGene Features"
        assert len(data["features"]) == 5
