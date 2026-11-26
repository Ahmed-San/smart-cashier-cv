from __future__ import annotations

import sqlite3

from fastapi.testclient import TestClient

from backend.app.db.database import SCHEMA, get_connection
from backend.app.main import app


def test_create_and_list_product(tmp_path) -> None:
    database_path = tmp_path / "test.db"

    def override_connection():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        connection.executescript(SCHEMA)
        try:
            yield connection
        finally:
            connection.close()

    app.dependency_overrides[get_connection] = override_connection
    try:
        with TestClient(app) as client:
            create_response = client.post(
                "/api/v1/products",
                json={"name": "Orange Juice", "category": "Drinks", "price": "12.50"},
            )
            assert create_response.status_code == 201
            created = create_response.json()
            assert created["name"] == "Orange Juice"
            assert created["price"] == "12.50"

            list_response = client.get("/api/v1/products")
            assert list_response.status_code == 200
            assert len(list_response.json()) == 1
    finally:
        app.dependency_overrides.clear()
