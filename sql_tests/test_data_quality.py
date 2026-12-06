"""SQL tests: build a fresh SQLite DB per test session, then assert
business rules and data-quality checks with real SQL.

In a job you'd point the same queries at a staging Postgres/MySQL DB
to check that the backend wrote correct data after a UI or API action.
"""
import sqlite3
from pathlib import Path

import pytest

pytestmark = pytest.mark.sql
HERE = Path(__file__).parent


@pytest.fixture(scope="module")
def db():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((HERE / "schema.sql").read_text())
    conn.executescript((HERE / "seed.sql").read_text())
    yield conn
    conn.close()


def scalar(db, sql, *params):
    return db.execute(sql, params).fetchone()[0]


def test_every_order_belongs_to_a_real_customer(db):
    orphans = scalar(db, """
        SELECT COUNT(*) FROM orders o
        LEFT JOIN customers c ON c.id = o.customer_id
        WHERE c.id IS NULL""")
    assert orphans == 0


def test_customer_emails_are_unique_and_lowercase(db):
    dupes = scalar(db, "SELECT COUNT(*) - COUNT(DISTINCT LOWER(email)) FROM customers")
    assert dupes == 0
    not_lower = scalar(db, "SELECT COUNT(*) FROM customers WHERE email <> LOWER(email)")
    assert not_lower == 0


def test_order_total_matches_line_items(db):
    mismatches = db.execute("""
        SELECT o.id, o.order_total, SUM(oi.quantity * oi.unit_price)
        FROM orders o JOIN order_items oi ON oi.order_id = o.id
        GROUP BY o.id
        HAVING ABS(o.order_total - SUM(oi.quantity * oi.unit_price)) > 0.01
    """).fetchall()
    assert mismatches == [], f"order totals don't match items: {mismatches}"


def test_no_order_without_items(db):
    empty = scalar(db, """
        SELECT COUNT(*) FROM orders o
        WHERE NOT EXISTS (SELECT 1 FROM order_items oi WHERE oi.order_id = o.id)""")
    assert empty == 0


def test_customers_who_never_ordered(db):
    rows = db.execute("""
        SELECT c.name FROM customers c
        LEFT JOIN orders o ON o.customer_id = c.id
        WHERE o.id IS NULL""").fetchall()
    assert rows == [("Rahul Verma",)]


def test_top_customer_by_spend_window_function(db):
    top = db.execute("""
        SELECT name, spend_rank FROM (
            SELECT c.name, RANK() OVER (ORDER BY SUM(o.order_total) DESC) AS spend_rank
            FROM customers c JOIN orders o ON o.customer_id = c.id
            WHERE o.status <> 'CANCELLED'
            GROUP BY c.id)
        WHERE spend_rank = 1""").fetchall()
    assert top == [("Vikram Shah", 1)]


def test_database_rejects_negative_price(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO products (name, price, stock) VALUES ('Bad', -5, 1)")


def test_database_rejects_unknown_status(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO orders VALUES (99, 1, 'LOST', 10, '2026-07-01')")


@pytest.mark.xfail(reason="Known data bug: item 2 sold below catalogue price (see docs/bug_reports.md BUG-103)",
                   strict=True)
def test_items_sold_at_catalogue_price(db):
    wrong_price = db.execute("""
        SELECT oi.id FROM order_items oi JOIN products p ON p.id = oi.product_id
        WHERE oi.unit_price <> p.price""").fetchall()
    assert wrong_price == []
