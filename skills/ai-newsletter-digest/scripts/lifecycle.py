"""Private state for digest recovery and scheduling."""

from contextlib import closing, contextmanager
import json
import os
import sqlite3
import time
from uuid import uuid4

LEASE_SECONDS = 15 * 60


@contextmanager
def database(path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(descriptor)
    with closing(sqlite3.connect(path)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN IMMEDIATE")
        yield db


@contextmanager
def read_database(path, table):
    if not path.exists():
        yield None
        return
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        yield db if table_exists(db, table) else None


def table_exists(db, table):
    return db.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)
    ).fetchone() is not None


def ensure_source_can_change(db):
    if table_exists(db, "active_run") and db.execute(
        "SELECT 1 FROM active_run WHERE digest IS NOT NULL OR expires > ?", (time.time(),)
    ).fetchone():
        raise ValueError("Finish or recover the current digest before changing its mailbox source.")


def cadence(path):
    with read_database(path, "cadence") as db:
        row = db.execute("SELECT status, task_id, claim_id FROM cadence").fetchone() if db else None
        if row and row["claim_id"]:
            return dict(row)
        return {"status": row["status"], "task_id": row["task_id"]} if row else {
            "status": "pending", "task_id": None,
        }


def forget_schedule(path, data):
    with database(path) as db:
        if not table_exists(db, "cadence"):
            return {"cleared": False}
        row = db.execute("SELECT status, task_id, claim_id FROM cadence").fetchone()
        if not row or row["status"] in ("manual", "pending"):
            return {"cleared": False}
        key = "task_id" if row["status"] == "scheduled" else "claim_id"
        if data.get(key) != row[key]:
            raise ValueError("The digest's scheduling record changed before cleanup.")
        db.execute("DELETE FROM cadence")
        return {"cleared": True}


def update_cadence(path, data):
    action = data.get("action")
    if action not in ("manual", "claim", "confirm", "clear"):
        raise ValueError("Choose a valid scheduling action.")
    task_id = data.get("task_id")
    if action == "confirm" and (not isinstance(task_id, str) or not task_id.strip()):
        raise ValueError("Supply the confirmed scheduled task ID.")
    with database(path) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS cadence "
            "(slot INTEGER PRIMARY KEY CHECK (slot = 1), status TEXT NOT NULL, "
            "task_id TEXT, claim_id TEXT)"
        )
        row = db.execute("SELECT status, task_id, claim_id FROM cadence").fetchone()
        status = row["status"] if row else "pending"
        if action == "claim" and status in ("creating", "scheduled"):
            return {**dict(row), "claimed": False}
        if action == "manual" and status == "creating":
            raise ValueError("Resolve the existing scheduled task before switching to manual.")
        if status == "scheduled" and action in ("confirm", "manual") and task_id != row["task_id"]:
            raise ValueError("Supply the confirmed ID of this digest's scheduled task.")
        if action == "clear" and status != "creating":
            raise ValueError("Only a pending creation can be cleared.")
        if status == "creating" and data.get("claim_id") != row["claim_id"]:
            raise ValueError("Resolve the current schedule creation claim.")
        next_status = {"manual": "manual", "claim": "creating", "confirm": "scheduled", "clear": "pending"}
        status = next_status[action]
        task_id = task_id if action == "confirm" else None
        claim_id = uuid4().hex if action == "claim" else None
        db.execute("INSERT OR REPLACE INTO cadence VALUES (1, ?, ?, ?)", (status, task_id, claim_id))
        return {"status": status, "task_id": task_id, "claim_id": claim_id, "claimed": action == "claim"}


def begin_run(path, source, read_preference):
    with database(path) as db:
        mark_as_read = read_preference()
        db.execute(
            "CREATE TABLE IF NOT EXISTS active_run (slot INTEGER PRIMARY KEY CHECK (slot = 1), "
            "source TEXT NOT NULL, token TEXT NOT NULL, expires REAL NOT NULL, mark_read INTEGER NOT NULL, "
            "digest TEXT, ids TEXT)"
        )
        row = db.execute("SELECT * FROM active_run").fetchone()
        now = time.time()
        if row and row["expires"] > now:
            return {"status": "busy"}
        if row and row["digest"] is not None:
            if row["source"] != source:
                raise ValueError("Recover the prepared digest for its original source before starting another run.")
            token = uuid4().hex
            db.execute("UPDATE active_run SET token = ?, expires = ?", (token, now + LEASE_SECONDS))
            return {
                "status": "recover",
                "token": token,
                "digest": row["digest"],
                "message_ids": json.loads(row["ids"]),
                "mark_as_read": bool(row["mark_read"]),
            }
        token = uuid4().hex
        db.execute(
            "INSERT OR REPLACE INTO active_run VALUES (1, ?, ?, ?, ?, NULL, NULL)",
            (source, token, now + LEASE_SECONDS, mark_as_read),
        )
        return {"status": "started", "token": token, "mark_as_read": mark_as_read}


def message_ids(data, key):
    ids = data.get(key)
    if not isinstance(ids, list) or not all(isinstance(item, str) and item.strip() for item in ids):
        raise ValueError(f"{key} must be a list of message IDs.")
    return set(ids)


def saved_digest(path, source, data):
    with read_database(path, "saved_digests") as db:
        if not db:
            return None
        token = data.get("token")
        day = data.get("day")
        row = db.execute(
            "SELECT digest, result FROM saved_digests WHERE source = ? "
            "AND (? IS NULL OR token = ?) AND (? IS NULL OR date(saved_at) = ?) "
            "ORDER BY id DESC LIMIT 1",
            (source, token, token, day, day),
        ).fetchone()
        return {"digest": row["digest"], **json.loads(row["result"])} if row else None


def continue_run(path, source, command, data, fingerprint):
    with database(path) as db:
        if command == "finish-run" and table_exists(db, "saved_digests"):
            result = db.execute(
                "SELECT result FROM saved_digests WHERE source = ? AND token = ?",
                (source, data.get("token")),
            ).fetchone()
            if result:
                return json.loads(result["result"])
        row = db.execute("SELECT * FROM active_run").fetchone()
        if not row or row["token"] != data.get("token") or row["source"] != source:
            raise ValueError("This run no longer holds the digest lease.")
        if command == "release-run":
            if row["digest"] is None:
                db.execute("DELETE FROM active_run")
            else:
                db.execute("UPDATE active_run SET expires = 0")
            return {"released": True}
        now = time.time()
        if row["expires"] <= now:
            raise ValueError("This run's lease expired. Start a new normal run to recover it.")
        if command == "renew-run":
            db.execute("UPDATE active_run SET expires = ?", (now + LEASE_SECONDS,))
            return {"renewed": True}
        if command == "save-digest":
            digest = data.get("digest")
            ids = sorted(message_ids(data, "message_ids"))
            if not isinstance(digest, str) or not digest.strip():
                raise ValueError("Supply the prepared digest text.")
            if row["digest"] is not None and (digest != row["digest"] or ids != json.loads(row["ids"])):
                raise ValueError("This run already has a prepared digest.")
            db.execute(
                "UPDATE active_run SET digest = ?, ids = ?, expires = ?",
                (digest, json.dumps(ids), now + LEASE_SECONDS),
            )
            return {"recoverable": True}
        return finish_run(db, row, data, fingerprint)


def finish_run(db, row, data, fingerprint):
    if row["digest"] is None:
        raise ValueError("Save the digest before finalizing processing.")
    confirmed = message_ids(data, "confirmed_ids")
    failed = message_ids(data, "failed_ids")
    if confirmed & failed or confirmed | failed != set(json.loads(row["ids"])):
        raise ValueError("Account for every pending ID before finalizing processing.")
    db.execute(
        "CREATE TABLE IF NOT EXISTS processed (source TEXT NOT NULL, "
        "message_key TEXT NOT NULL, PRIMARY KEY (source, message_key))"
    )
    source = row["source"]
    db.executemany(
        "INSERT OR IGNORE INTO processed VALUES (?, ?)",
        [(source, fingerprint(source, message_id)) for message_id in confirmed],
    )
    result = {"token": row["token"], "processed": len(confirmed), "failed": len(failed)}
    db.execute(
        "CREATE TABLE IF NOT EXISTS saved_digests (id INTEGER PRIMARY KEY, source TEXT NOT NULL, "
        "token TEXT NOT NULL UNIQUE, saved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, "
        "digest TEXT NOT NULL, result TEXT NOT NULL)"
    )
    db.execute(
        "INSERT INTO saved_digests (source, token, digest, result) VALUES (?, ?, ?, ?)",
        (source, row["token"], row["digest"], json.dumps(result)),
    )
    db.execute("DELETE FROM active_run")
    return result
