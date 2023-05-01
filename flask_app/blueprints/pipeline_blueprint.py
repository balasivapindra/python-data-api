"""Pipeline management blueprint providing /api/v1/pipelines endpoints."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from flask_app.services.pipeline_service import PipelineService

pipeline_bp = Blueprint("pipelines", __name__)


@pipeline_bp.route("/", methods=["GET"])
def list_pipelines():
    """List all data pipelines with optional status filter.

    Query parameters:
        status (str): Filter by pipeline status (active, paused, failed).
    """
    status_filter = request.args.get("status")

    service = PipelineService()
    pipelines = service.list_pipelines(status=status_filter)

    return jsonify({"status": "ok", "data": pipelines})


@pipeline_bp.route("/<int:pipeline_id>", methods=["GET"])
def get_pipeline(pipeline_id: int):
    """Get pipeline details including recent run history."""
    service = PipelineService()
    pipeline = service.get_pipeline(pipeline_id)

    if pipeline is None:
        return jsonify({"error": f"Pipeline {pipeline_id} not found"}), 404

    return jsonify({"status": "ok", "data": pipeline})


@pipeline_bp.route("/", methods=["POST"])
def create_pipeline():
    """Create a new data pipeline.

    Request body (JSON):
        name (str): Pipeline name.
        source_topic (str): Kafka topic to consume from.
        destination (str): Target table or dataset.
        schedule (str): Cron expression for scheduling.
    """
    body = request.get_json(force=True)

    required = ("name", "source_topic", "destination")
    missing = [f for f in required if not body.get(f)]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 422

    service = PipelineService()
    pipeline = service.create_pipeline(body)

    return jsonify({"status": "ok", "data": pipeline}), 201


@pipeline_bp.route("/<int:pipeline_id>/trigger", methods=["POST"])
def trigger_pipeline(pipeline_id: int):
    """Manually trigger a pipeline run."""
    service = PipelineService()
    run = service.trigger_pipeline(pipeline_id)

    if run is None:
        return jsonify({"error": f"Pipeline {pipeline_id} not found"}), 404

    return jsonify({"status": "ok", "data": run}), 202
