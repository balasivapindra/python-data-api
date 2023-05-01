"""Data service for dataset and record operations."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from flask_app.extensions import db


class DatasetModel(db.Model):
    """SQLAlchemy model for datasets."""
    __tablename__ = "datasets"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    source = db.Column(db.String(100), nullable=False)
    schema_def = db.Column(db.JSON, nullable=True)
    record_count = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))


class DataService:
    """Business logic for dataset management."""

    def list_datasets(
        self,
        page: int = 1,
        per_page: int = 20,
        source: str | None = None,
    ) -> dict[str, Any]:
        """List datasets with pagination."""
        query = DatasetModel.query

        if source:
            query = query.filter_by(source=source)

        pagination = query.order_by(DatasetModel.id.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            "items": [self._serialize(d) for d in pagination.items],
            "total": pagination.total,
            "pages": pagination.pages,
        }

    def get_dataset(self, dataset_id: int) -> dict[str, Any] | None:
        """Get a single dataset by ID."""
        dataset = db.session.get(DatasetModel, dataset_id)
        if dataset is None:
            return None
        return self._serialize(dataset)

    def create_dataset(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a new dataset."""
        dataset = DatasetModel(
            name=data["name"],
            source=data.get("source", "manual"),
            schema_def=data.get("schema"),
        )
        db.session.add(dataset)
        db.session.commit()
        return self._serialize(dataset)

    def list_records(
        self,
        dataset_id: int,
        page: int = 1,
        per_page: int = 50,
    ) -> dict[str, Any]:
        """List records within a dataset (stub for demonstration)."""
        return {
            "items": [],
            "total": 0,
        }

    @staticmethod
    def _serialize(dataset: DatasetModel) -> dict[str, Any]:
        return {
            "id": dataset.id,
            "name": dataset.name,
            "source": dataset.source,
            "schema": dataset.schema_def,
            "record_count": dataset.record_count,
            "created_at": dataset.created_at.isoformat() if dataset.created_at else None,
            "updated_at": dataset.updated_at.isoformat() if dataset.updated_at else None,
        }
