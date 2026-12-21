from pathlib import Path
from datetime import datetime, timezone
import argparse
import sqlite3
import json
import uuid

ROOT = Path.home() / "QuantForge"
REGISTRY_DIR = ROOT / "data/registry"
DB_PATH = REGISTRY_DIR / "quantforge_registry.sqlite"

REGISTRY_DIR.mkdir(parents=True, exist_ok=True)


def connect():
    db = sqlite3.connect(DB_PATH)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def initialize():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS component_runs (
            run_id TEXT PRIMARY KEY,
            component TEXT NOT NULL,
            version TEXT NOT NULL,
            status TEXT NOT NULL,
            started_at_utc TEXT NOT NULL,
            registered_at_utc TEXT NOT NULL,
            input_path TEXT,
            output_path TEXT,
            report_path TEXT,
            validation_status TEXT NOT NULL DEFAULT 'NOT_VALIDATED',
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS artifacts (
            artifact_id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL,
            artifact_type TEXT NOT NULL,
            artifact_path TEXT NOT NULL,
            registered_at_utc TEXT NOT NULL,
            FOREIGN KEY(run_id) REFERENCES component_runs(run_id)
        );

        CREATE INDEX IF NOT EXISTS idx_runs_component
        ON component_runs(component);

        CREATE INDEX IF NOT EXISTS idx_runs_status
        ON component_runs(status);

        CREATE INDEX IF NOT EXISTS idx_artifacts_run
        ON artifacts(run_id);
        """)

    print("REGISTRY INITIALIZED")
    print("Database:", DB_PATH)


def register(args):
    for name, value in (
        ("input", args.input),
        ("output", args.output),
        ("report", args.report),
    ):
        if value and not Path(value).expanduser().exists():
            raise FileNotFoundError(f"{name} path does not exist: {value}")

    now = datetime.now(timezone.utc).isoformat()
    run_id = args.run_id or str(uuid.uuid4())

    with connect() as db:
        db.execute("""
            INSERT INTO component_runs (
                run_id, component, version, status,
                started_at_utc, registered_at_utc,
                input_path, output_path, report_path,
                validation_status, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            run_id,
            args.component,
            args.version,
            args.status,
            args.started or now,
            now,
            args.input,
            args.output,
            args.report,
            args.validation,
            args.notes,
        ))

        for artifact_type, path in (
            ("INPUT", args.input),
            ("OUTPUT", args.output),
            ("REPORT", args.report),
        ):
            if path:
                db.execute("""
                    INSERT INTO artifacts (
                        artifact_id, run_id, artifact_type,
                        artifact_path, registered_at_utc
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    str(uuid.uuid4()),
                    run_id,
                    artifact_type,
                    str(Path(path).expanduser()),
                    now,
                ))

    print("RUN REGISTERED")
    print("Run ID:", run_id)
    print("Component:", args.component)
    print("Version:", args.version)
    print("Status:", args.status)
    print("Validation:", args.validation)


def show_runs(args):
    with connect() as db:
        rows = db.execute("""
            SELECT run_id, component, version, status,
                   validation_status, registered_at_utc
            FROM component_runs
            ORDER BY registered_at_utc DESC
            LIMIT ?
        """, (args.limit,)).fetchall()

    if not rows:
        print("No registered runs yet.")
        return

    print("\nQUANTFORGE COMPONENT REGISTRY")
    print("=" * 110)

    for row in rows:
        print(
            f"\nRun: {row[0]}\n"
            f"Component: {row[1]} | Version: {row[2]}\n"
            f"Status: {row[3]} | Validation: {row[4]}\n"
            f"Registered: {row[5]}"
        )


def show_details(args):
    with connect() as db:
        run = db.execute("""
            SELECT * FROM component_runs WHERE run_id = ?
        """, (args.run_id,)).fetchone()

        artifacts = db.execute("""
            SELECT artifact_type, artifact_path
            FROM artifacts WHERE run_id = ?
        """, (args.run_id,)).fetchall()

    if not run:
        raise ValueError(f"Run not found: {args.run_id}")

    print("\nRUN DETAILS")
    print("=" * 60)
    for key, value in zip(
        [
            "run_id", "component", "version", "status",
            "started_at_utc", "registered_at_utc",
            "input_path", "output_path", "report_path",
            "validation_status", "notes"
        ],
        run
    ):
        print(f"{key}: {value}")

    print("\nARTIFACTS")
    for artifact in artifacts:
        print(f"{artifact[0]}: {artifact[1]}")


def self_test():
    initialize()

    with connect() as db:
        tables = {
            row[0] for row in db.execute("""
                SELECT name FROM sqlite_master
                WHERE type = 'table'
            """)
        }

    required = {"component_runs", "artifacts"}

    if not required.issubset(tables):
        raise RuntimeError("Registry schema test failed")

    print("\nSELF-TEST PASSED")
    print("Tables:", sorted(required))
    print("Database:", DB_PATH)


def main():
    parser = argparse.ArgumentParser(
        description="QuantForge component and run registry"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init")
    sub.add_parser("test")

    reg = sub.add_parser("register")
    reg.add_argument("--component", required=True)
    reg.add_argument("--version", required=True)
    reg.add_argument("--status", default="COMPLETED")
    reg.add_argument("--validation", default="NOT_VALIDATED")
    reg.add_argument("--started")
    reg.add_argument("--run-id")
    reg.add_argument("--input")
    reg.add_argument("--output")
    reg.add_argument("--report")
    reg.add_argument("--notes", default="")

    listing = sub.add_parser("list")
    listing.add_argument("--limit", type=int, default=30)

    detail = sub.add_parser("show")
    detail.add_argument("--run-id", required=True)

    args = parser.parse_args()

    if args.command == "init":
        initialize()
    elif args.command == "test":
        self_test()
    elif args.command == "register":
        register(args)
    elif args.command == "list":
        show_runs(args)
    elif args.command == "show":
        show_details(args)


if __name__ == "__main__":
    main()
