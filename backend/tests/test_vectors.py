"""Local Qdrant storage behaviour."""

from pathlib import Path

from app.services.vectors import (
    close_qdrant,
    connect_qdrant,
    list_point_ids,
    reset_collection,
    upsert_points,
)
from tests.conftest import make_settings


def test_reset_removes_stored_vectors(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    vector = [1.0] + [0.0] * (settings.embedding_dimensions - 1)
    client = connect_qdrant(settings)
    try:
        upsert_points(client, settings, [("11111111-1111-1111-1111-111111111111", vector)])
        assert len(list_point_ids(client, settings)) == 1

        reset_collection(client, settings)
        assert list_point_ids(client, settings) == set()
    finally:
        close_qdrant(client)

    reopened = connect_qdrant(settings)
    try:
        assert list_point_ids(reopened, settings) == set()
    finally:
        close_qdrant(reopened)
