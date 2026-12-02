import logging
import os
from typing import Any
import psycopg2
from psycopg2.extras import execute_values

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

DB_CONFIG = {
    "dbname": os.getenv("DB_NAME", "app_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
}


def fetch_raw_records() -> list[dict[str, Any]]:
    """Simulates fetching raw JSON records from an external supplier feed."""
    return [
        {"id": "SKU-101", "title": "Wireless Mechanical Keyboard", "category": "Peripherals", "price": 89.90, "stock": True},
        {"id": "SKU-102", "title": "27-inch IPS Monitor", "category": "Displays", "price": 249.00, "stock": True},
        {"id": "SKU-103", "title": "USB-C Docking Station", "category": "Accessories", "price": -15.00, "stock": False},
        {"id": "SKU-101", "title": "Wireless Mechanical Keyboard", "category": "Peripherals", "price": 84.50, "stock": True},
    ]


def clean_records(raw_data: list[dict[str, Any]]) -> list[tuple[Any, ...]]:
    """Deduplicates by ID and filters out invalid prices."""
    deduped: dict[str, tuple[Any, ...]] = {}
    for item in raw_data:
        price = float(item.get("price", -1))
        if price < 0 or not item.get("id") or not item.get("title"):
            logging.warning("Skipping invalid record: %s", item)
            continue
        deduped[item["id"]] = (
            item["id"].strip(),
            item["title"].strip(),
            item.get("category", "General").strip(),
            round(price, 2),
            bool(item.get("stock", True)),
        )
    return list(deduped.values())


def upsert_products(rows: list[tuple[Any, ...]]) -> None:
    if not rows:
        logging.info("No valid records to insert.")
        return

    query = """
        INSERT INTO products (external_id, title, category, price, in_stock)
        VALUES %s
        ON CONFLICT (external_id) DO UPDATE SET
            title = EXCLUDED.title,
            category = EXCLUDED.category,
            price = EXCLUDED.price,
            in_stock = EXCLUDED.in_stock,
            updated_at = CURRENT_TIMESTAMP;
    """
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            execute_values(cur, query, rows)
        conn.commit()
    logging.info("Successfully upserted %d records into PostgreSQL.", len(rows))


if __name__ == "__main__":
    raw = fetch_raw_records()
    cleaned = clean_records(raw)
    upsert_products(cleaned)