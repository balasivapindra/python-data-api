"""Data API blueprint providing /api/v1/data endpoints."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from flask_app.services.data_service import DataService

data_bp = Blueprint("data", __name__)


@data_bp.route("/", methods=["GET"])
def list_datasets():
    """List available datasets with pagination.

    Query parameters:
        page (int): Page number (default 1).
        per_page (int): Items per page (default 20, max 100).
        source (str): Filter by data source.
    """
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    source = request.args.get("source")

    service = DataService()
    result = service.list_datasets(page=page, per_page=per_page, source=source)

    return jsonify({
        "status": "ok",
        "data": result["items"],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": result["total"],
            "pages": result["pages"],
        },
    })


@data_bp.route("/<int:dataset_id>", methods=["GET"])
def get_dataset(dataset_id: int):
    """Get a single dataset by ID."""
    service = DataService()
    dataset = service.get_dataset(dataset_id)

    if dataset is None:
        return jsonify({"error": f"Dataset {dataset_id} not found"}), 404

    return jsonify({"status": "ok", "data": dataset})


@data_bp.route("/", methods=["POST"])
def create_dataset():
    """Create a new dataset record.

    Request body (JSON):
        name (str): Dataset name.
        source (str): Data source identifier.
        schema (dict): Column schema definition.
    """
    body = request.get_json(force=True)

    if not body.get("name"):
        return jsonify({"error": "name is required"}), 422

    service = DataService()
    dataset = service.create_dataset(body)

    return jsonify({"status": "ok", "data": dataset}), 201


@data_bp.route("/<int:dataset_id>/records", methods=["GET"])
def list_records(dataset_id: int):
    """List records within a dataset."""
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 50, type=int), 200)

    service = DataService()
    result = service.list_records(dataset_id, page=page, per_page=per_page)

    return jsonify({
        "status": "ok",
        "data": result["items"],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": result["total"],
        },
    })
