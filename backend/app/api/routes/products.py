from __future__ import annotations

from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
import sqlite3

from backend.app.db.database import get_connection
from backend.app.schemas.product import ProductCreate

router = APIRouter(prefix="/products", tags=["products"])


def _serialize(row: sqlite3.Row) -> dict[str, object]:
    return {
        "id": row["id"],
        "name": row["name"],
        "category": row["category"],
        "price": Decimal(row["price"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


@router.get("")
def list_products(
    connection: sqlite3.Connection = Depends(get_connection),
) -> list[dict[str, object]]:
    rows = connection.execute("SELECT * FROM products ORDER BY name COLLATE NOCASE").fetchall()
    return [_serialize(row) for row in rows]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    connection: sqlite3.Connection = Depends(get_connection),
) -> dict[str, object]:
    cursor = connection.execute(
        "INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
        (payload.name, payload.category, str(payload.price)),
    )
    connection.commit()
    row = connection.execute("SELECT * FROM products WHERE id = ?", (cursor.lastrowid,)).fetchone()
    if row is None:
        raise HTTPException(status_code=500, detail="Product could not be read after creation")
    return _serialize(row)


@router.get("/{product_id}")
def get_product(
    product_id: int,
    connection: sqlite3.Connection = Depends(get_connection),
) -> dict[str, object]:
    row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return _serialize(row)
