"""Pipeline service for managing data pipeline definitions and runs."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from flask_app.extensions import db


class PipelineModel(db.Model):
    """SQLAlchemy model for data pipelines."""
    __tablename__ = "pipelines"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    source_topic = db.Column(db.String(255), nullable=False)
    destination = db.Column(db.String(255), nullable=False)
    schedule = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="active")
    last_run_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class PipelineRunModel(db.Model):
    """SQLAlchemy model for pipeline execution runs."""
    __tablename__ = "pipeline_runs"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    pipeline_id = db.Column(db.Integer, db.ForeignKey("pipelines.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="running")
    records_processed = db.Column(db.Integer, nullable=False, default=0)
    started_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    error_message = db.Column(db.Text, nullable=True)


class PipelineService:
    """Business logic for pipeline management."""

    def list_pipelines(self, status: str | None = None) -> list[dict[str, Any]]:
        """List all pipelines with optional status filter."""
        query = PipelineModel.query

        if status:
            query = query.filter_by(status=status)

        pipelines = query.order_by(PipelineModel.id.desc()).all()
        return [self._serialize_pipeline(p) for p in pipelines]

    def get_pipeline(self, pipeline_id: int) -> dict[str, Any] | None:
        """Get pipeline details including recent runs."""
        pipeline = db.session.get(PipelineModel, pipeline_id)
        if pipeline is None:
            return None

        recent_runs = (
            PipelineRunModel.query
            .filter_by(pipeline_id=pipeline_id)
            .order_by(PipelineRunModel.started_at.desc())
            .limit(10)
            .all()
        )

        result = self._serialize_pipeline(pipeline)
        result["recent_runs"] = [self._serialize_run(r) for r in recent_runs]
        return result

    def create_pipeline(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a new pipeline definition."""
        pipeline = PipelineModel(
            name=data["name"],
            source_topic=data["source_topic"],
            destination=data["destination"],
            schedule=data.get("schedule"),
        )
        db.session.add(pipeline)
        db.session.commit()
        return self._serialize_pipeline(pipeline)

    def trigger_pipeline(self, pipeline_id: int) -> dict[str, Any] | None:
        """Manually trigger a pipeline run."""
        pipeline = db.session.get(PipelineModel, pipeline_id)
        if pipeline is None:
            return None

        run = PipelineRunModel(
            pipeline_id=pipeline_id,
            status="running",
        )
        pipeline.last_run_at = datetime.now(timezone.utc)

        db.session.add(run)
        db.session.commit()

        return self._serialize_run(run)

    @staticmethod
    def _serialize_pipeline(pipeline: PipelineModel) -> dict[str, Any]:
        return {
            "id": pipeline.id,
            "name": pipeline.name,
            "source_topic": pipeline.source_topic,
            "destination": pipeline.destination,
            "schedule": pipeline.schedule,
            "status": pipeline.status,
            "last_run_at": pipeline.last_run_at.isoformat() if pipeline.last_run_at else None,
            "created_at": pipeline.created_at.isoformat() if pipeline.created_at else None,
        }

    @staticmethod
    def _serialize_run(run: PipelineRunModel) -> dict[str, Any]:
        return {
            "id": run.id,
            "pipeline_id": run.pipeline_id,
            "status": run.status,
            "records_processed": run.records_processed,
            "started_at": run.started_at.isoformat() if run.started_at else None,
            "completed_at": run.completed_at.isoformat() if run.completed_at else None,
            "error_message": run.error_message,
        }
