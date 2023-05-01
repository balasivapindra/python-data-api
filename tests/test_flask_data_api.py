"""Tests for the Flask data API."""

from __future__ import annotations

import pytest


class TestHealthEndpoints:
    """Tests for Flask health check endpoints."""

    def test_health_check(self, flask_client):
        """GET /health returns healthy status."""
        response = flask_client.get("/health")
        assert response.status_code == 200
        assert response.get_json()["status"] == "healthy"


class TestDataEndpoints:
    """Tests for Flask data blueprint endpoints."""

    def test_list_datasets_empty(self, flask_client):
        """GET /api/v1/data/ returns empty list initially."""
        response = flask_client.get("/api/v1/data/")
        assert response.status_code == 200
        body = response.get_json()
        assert body["status"] == "ok"
        assert body["data"] == []

    def test_create_dataset(self, flask_client):
        """POST /api/v1/data/ creates a new dataset."""
        response = flask_client.post(
            "/api/v1/data/",
            json={"name": "test-dataset", "source": "kafka", "schema": {"columns": ["id", "value"]}},
        )
        assert response.status_code == 201
        body = response.get_json()
        assert body["data"]["name"] == "test-dataset"
        assert body["data"]["source"] == "kafka"

    def test_create_dataset_missing_name(self, flask_client):
        """POST /api/v1/data/ rejects missing name."""
        response = flask_client.post("/api/v1/data/", json={"source": "kafka"})
        assert response.status_code == 422

    def test_get_dataset(self, flask_client):
        """GET /api/v1/data/{id} returns a dataset."""
        # Create first
        flask_client.post("/api/v1/data/", json={"name": "lookup-test", "source": "manual"})
        response = flask_client.get("/api/v1/data/1")
        assert response.status_code == 200
        assert response.get_json()["data"]["name"] == "lookup-test"

    def test_get_dataset_not_found(self, flask_client):
        """GET /api/v1/data/{id} returns 404 for missing dataset."""
        response = flask_client.get("/api/v1/data/999")
        assert response.status_code == 404


class TestPipelineEndpoints:
    """Tests for Flask pipeline blueprint endpoints."""

    def test_list_pipelines_empty(self, flask_client):
        """GET /api/v1/pipelines/ returns empty list initially."""
        response = flask_client.get("/api/v1/pipelines/")
        assert response.status_code == 200
        assert response.get_json()["data"] == []

    def test_create_pipeline(self, flask_client):
        """POST /api/v1/pipelines/ creates a new pipeline."""
        response = flask_client.post(
            "/api/v1/pipelines/",
            json={
                "name": "trade-ingestion",
                "source_topic": "trades",
                "destination": "trade_events",
                "schedule": "*/5 * * * *",
            },
        )
        assert response.status_code == 201
        body = response.get_json()
        assert body["data"]["name"] == "trade-ingestion"
        assert body["data"]["status"] == "active"

    def test_create_pipeline_missing_fields(self, flask_client):
        """POST /api/v1/pipelines/ rejects missing required fields."""
        response = flask_client.post("/api/v1/pipelines/", json={"name": "incomplete"})
        assert response.status_code == 422
