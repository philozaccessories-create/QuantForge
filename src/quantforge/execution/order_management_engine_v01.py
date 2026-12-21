from __future__ import annotations

import argparse
import json
import math
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path.home() / "QuantForge"
DEFAULT_DB = ROOT / "data/execution/order_management.sqlite"

STATUSES = {
    "CREATED",
    "VALIDATED",
    "SUBMITTED",
    "ACCEPTED",
    "PARTIALLY_FILLED",
    "FILLED",
    "CANCEL_PENDING",
    "CANCELLED",
    "REJECTED",
    "EXPIRED",
    "FAILED",
}

TRANSITIONS = {
    "CREATED": {"VALIDATED", "REJECTED", "FAILED"},
    "VALIDATED": {"SUBMITTED", "REJECTED", "FAILED"},
    "SUBMITTED": {"ACCEPTED", "REJECTED", "FAILED", "EXPIRED"},
    "ACCEPTED": {
        "PARTIALLY_FILLED", "FILLED",
        "CANCEL_PENDING", "CANCELLED", "EXPIRED", "FAILED"
    },
    "PARTIALLY_FILLED": {
        "PARTIALLY_FILLED", "FILLED",
        "CANCEL_PENDING", "CANCELLED", "FAILED"
    },
    "CANCEL_PENDING": {
        "CANCELLED", "PARTIALLY_FILLED", "FILLED", "FAILED"
    },
    "FILLED": set(),
    "CANCELLED": set(),
    "REJECTED": set(),
    "EXPIRED": set(),
    "FAILED": set(),
}


def utc_now():
    return datetime.now(timezone.utc).isoformat()


class OrderManager:
    def __init__(self, db_path=DEFAULT_DB):
        self.db_path = Path(db_path).expanduser()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    client_order_id TEXT PRIMARY KEY,
                    strategy_id TEXT NOT NULL,
                    signal_id TEXT,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    order_type TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    reference_price REAL NOT NULL,
                    stop_loss REAL NOT NULL,
                    take_profit REAL NOT NULL,
                    status TEXT NOT NULL,
                    broker_order_id TEXT,
                    filled_quantity REAL NOT NULL DEFAULT 0,
                    average_fill_price REAL,
                    rejection_reason TEXT,
                    created_at_utc TEXT NOT NULL,
                    updated_at_utc TEXT NOT NULL,
                    metadata_json TEXT NOT NULL
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS order_events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_order_id TEXT NOT NULL,
                    previous_status TEXT,
                    new_status TEXT NOT NULL,
                    event_time_utc TEXT NOT NULL,
                    details TEXT,
                    FOREIGN KEY(client_order_id)
                        REFERENCES orders(client_order_id)
                )
            """)

            db.execute("""
                CREATE INDEX IF NOT EXISTS idx_orders_status
                ON orders(status)
            """)

    @staticmethod
    def validate_order(order):
        required = [
            "strategy_id", "symbol", "side", "order_type",
            "quantity", "reference_price", "stop_loss", "take_profit",
        ]

        for field in required:
            if field not in order or order[field] is None:
                raise ValueError(f"Missing required field: {field}")

        if not str(order["strategy_id"]).strip():
            raise ValueError("strategy_id cannot be empty.")

        if not str(order["symbol"]).strip():
            raise ValueError("symbol cannot be empty.")

        side = str(order["side"]).upper()
        order_type = str(order["order_type"]).upper()

        if side not in {"BUY", "SELL"}:
            raise ValueError("side must be BUY or SELL.")

        if order_type not in {"MARKET", "LIMIT", "STOP"}:
            raise ValueError("order_type must be MARKET, LIMIT or STOP.")

        numeric_fields = [
            "quantity", "reference_price", "stop_loss", "take_profit"
        ]

        for field in numeric_fields:
            try:
                value = float(order[field])
            except (TypeError, ValueError):
                raise ValueError(f"{field} must be numeric.")

            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"{field} must be finite and positive.")

        quantity = float(order["quantity"])
        entry = float(order["reference_price"])
        stop = float(order["stop_loss"])
        target = float(order["take_profit"])

        if side == "BUY":
            if not stop < entry:
                raise ValueError("BUY stop-loss must be below reference price.")
            if not target > entry:
                raise ValueError("BUY take-profit must be above reference price.")
        else:
            if not stop > entry:
                raise ValueError("SELL stop-loss must be above reference price.")
            if not target < entry:
                raise ValueError("SELL take-profit must be below reference price.")

        return {
            **order,
            "strategy_id": str(order["strategy_id"]).strip(),
            "symbol": str(order["symbol"]).strip().upper(),
            "side": side,
            "order_type": order_type,
            "quantity": quantity,
            "reference_price": entry,
            "stop_loss": stop,
            "take_profit": target,
        }

    def create_order(self, order, client_order_id=None):
        order = self.validate_order(order)

        # Reusing an ID returns the existing order instead of creating
        # a duplicate. This is the first layer of idempotency.
        client_order_id = client_order_id or str(uuid.uuid4())

        now = utc_now()
        metadata = json.dumps(order.get("metadata", {}), default=str)

        with self._connect() as db:
            existing = db.execute(
                "SELECT * FROM orders WHERE client_order_id = ?",
                (client_order_id,),
            ).fetchone()

            if existing:
                return dict(existing)

            db.execute("""
                INSERT INTO orders (
                    client_order_id, strategy_id, signal_id, symbol,
                    side, order_type, quantity, reference_price,
                    stop_loss, take_profit, status, created_at_utc,
                    updated_at_utc, metadata_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                client_order_id,
                order["strategy_id"],
                order.get("signal_id"),
                order["symbol"],
                order["side"],
                order["order_type"],
                order["quantity"],
                order["reference_price"],
                order["stop_loss"],
                order["take_profit"],
                "CREATED",
                now,
                now,
                metadata,
            ))

            db.execute("""
                INSERT INTO order_events (
                    client_order_id, previous_status, new_status,
                    event_time_utc, details
                )
                VALUES (?, NULL, 'CREATED', ?, 'Order instruction created')
            """, (client_order_id, now))

        return self.get_order(client_order_id)

    def transition(
        self,
        client_order_id,
        new_status,
        details=None,
        broker_order_id=None,
        filled_quantity=None,
        average_fill_price=None,
        rejection_reason=None,
    ):
        new_status = new_status.upper()

        if new_status not in STATUSES:
            raise ValueError(f"Unknown status: {new_status}")

        now = utc_now()

        with self._connect() as db:
            current = db.execute(
                "SELECT * FROM orders WHERE client_order_id = ?",
                (client_order_id,),
            ).fetchone()

            if current is None:
                raise ValueError("Order not found.")

            previous = current["status"]

            if new_status not in TRANSITIONS[previous]:
                raise ValueError(
                    f"Invalid transition: {previous} -> {new_status}"
                )

            updates = {
                "status": new_status,
                "updated_at_utc": now,
            }

            if broker_order_id is not None:
                updates["broker_order_id"] = broker_order_id

            if rejection_reason is not None:
                updates["rejection_reason"] = rejection_reason

            if filled_quantity is not None:
                filled_quantity = float(filled_quantity)

                if not math.isfinite(filled_quantity):
                    raise ValueError("filled_quantity must be finite.")

                if filled_quantity < 0 or filled_quantity > current["quantity"]:
                    raise ValueError("Invalid filled_quantity.")

                if filled_quantity < current["filled_quantity"]:
                    raise ValueError("Filled quantity cannot decrease.")

                if new_status == "FILLED" and filled_quantity != current["quantity"]:
                    raise ValueError("FILLED requires the full order quantity.")

                updates["filled_quantity"] = filled_quantity

            if average_fill_price is not None:
                average_fill_price = float(average_fill_price)

                if not math.isfinite(average_fill_price) or average_fill_price <= 0:
                    raise ValueError("average_fill_price must be positive.")

                updates["average_fill_price"] = average_fill_price

            if new_status == "PARTIALLY_FILLED":
                if updates.get("filled_quantity", current["filled_quantity"]) <= 0:
                    raise ValueError("Partial fill requires a positive filled quantity.")

            if new_status == "FILLED":
                if updates.get("filled_quantity", current["filled_quantity"]) != current["quantity"]:
                    raise ValueError("Full fill quantity is required.")

                if updates.get("average_fill_price", current["average_fill_price"]) is None:
                    raise ValueError("Fill price is required.")

            assignments = ", ".join(f"{key} = ?" for key in updates)
            values = list(updates.values()) + [client_order_id]

            db.execute(
                f"UPDATE orders SET {assignments} WHERE client_order_id = ?",
                values,
            )

            db.execute("""
                INSERT INTO order_events (
                    client_order_id, previous_status, new_status,
                    event_time_utc, details
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                client_order_id, previous, new_status, now, details
            ))

        return self.get_order(client_order_id)

    def get_order(self, client_order_id):
        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM orders WHERE client_order_id = ?",
                (client_order_id,),
            ).fetchone()

        if row is None:
            raise ValueError("Order not found.")

        result = dict(row)
        result["metadata"] = json.loads(result.pop("metadata_json"))
        return result

    def list_orders(self, status=None):
        with self._connect() as db:
            if status:
                rows = db.execute(
                    "SELECT * FROM orders WHERE status = ? ORDER BY created_at_utc",
                    (status.upper(),),
                ).fetchall()
            else:
                rows = db.execute(
                    "SELECT * FROM orders ORDER BY created_at_utc"
                ).fetchall()

        return [dict(row) for row in rows]

    def get_events(self, client_order_id):
        with self._connect() as db:
            rows = db.execute("""
                SELECT * FROM order_events
                WHERE client_order_id = ?
                ORDER BY event_id
            """, (client_order_id,)).fetchall()

        return [dict(row) for row in rows]


def self_test():
    import tempfile

    with tempfile.TemporaryDirectory() as directory:
        manager = OrderManager(Path(directory) / "test.sqlite")

        order = {
            "strategy_id": "test_strategy",
            "signal_id": "signal_001",
            "symbol": "EURUSD",
            "side": "BUY",
            "order_type": "MARKET",
            "quantity": 0.10,
            "reference_price": 1.1000,
            "stop_loss": 1.0950,
            "take_profit": 1.1100,
            "metadata": {"source": "self_test"},
        }

        created = manager.create_order(
            order, client_order_id="test-order-001"
        )

        assert created["status"] == "CREATED"

        # Repeating the same ID must not create another order.
        duplicate = manager.create_order(
            order, client_order_id="test-order-001"
        )
        assert duplicate["client_order_id"] == created["client_order_id"]
        assert len(manager.list_orders()) == 1

        manager.transition("test-order-001", "VALIDATED")
        manager.transition("test-order-001", "SUBMITTED")
        manager.transition(
            "test-order-001", "ACCEPTED",
            broker_order_id="paper-001"
        )
        manager.transition(
            "test-order-001",
            "PARTIALLY_FILLED",
            filled_quantity=0.05,
            average_fill_price=1.1001,
        )
        manager.transition(
            "test-order-001",
            "FILLED",
            filled_quantity=0.10,
            average_fill_price=1.1002,
        )

        final = manager.get_order("test-order-001")
        assert final["status"] == "FILLED"
        assert final["filled_quantity"] == 0.10
        assert len(manager.get_events("test-order-001")) == 6

        # Invalid BUY stop placement must be rejected.
        invalid = dict(order)
        invalid["stop_loss"] = 1.1050

        try:
            manager.create_order(invalid)
            raise AssertionError("Invalid order was accepted.")
        except ValueError:
            pass

        # Terminal states cannot be reopened.
        try:
            manager.transition("test-order-001", "ACCEPTED")
            raise AssertionError("Invalid transition was accepted.")
        except ValueError:
            pass

    print("PASS: Order validation")
    print("PASS: Duplicate submission protection")
    print("PASS: Order state transitions")
    print("PASS: Partial and full fill tracking")
    print("PASS: Order event history")
    print("PASS: Invalid transitions rejected")
    print("ORDER MANAGEMENT ENGINE SELF-TEST PASSED")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--db", default=str(DEFAULT_DB))
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    manager = OrderManager(args.db)

    if args.list:
        print(json.dumps(manager.list_orders(), indent=4, default=str))
    else:
        print(f"Order database ready: {manager.db_path}")


if __name__ == "__main__":
    main()
