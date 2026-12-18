"""Manage private preferences and processing history for the newsletter digest."""

import argparse
from calendar import monthrange
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile

sys.dont_write_bytecode = True
from lifecycle import (
    begin_run, cadence, continue_run, database, ensure_source_can_change, forget_schedule,
    read_database, saved_digest, update_cadence,
)

SETTINGS_FIELDS = {
    "provider", "source", "label_id", "label_name",
    "batch_size", "mark_as_read", "industry", "selection", "storage_scope",
}


def positive_integer(value):
    if type(value) is not int or value < 1:
        raise ValueError("Batch size must be a positive integer.")
    return value


def required_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string.")
    return value


def fingerprint(*parts):
    return hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()


def provider_from(data):
    return required_text(data.get("provider"), "Provider").strip().casefold()


def source_from(data):
    provider = provider_from(data)
    mailbox = required_text(data.get("mailbox"), "Mailbox").strip()
    location = required_text(data.get("label_id"), "Label or folder ID")
    if "@" in mailbox:
        mailbox = mailbox.casefold()
    return fingerprint(provider, mailbox, location)


def validate_selection(selection):
    if not isinstance(selection, dict) or selection.get("order") not in ("newest", "oldest"):
        raise ValueError("Choose newest-first or oldest-first reading order.")
    if selection.keys() - {"order", "lookback"}:
        raise ValueError("Selection supports an order and an optional lookback.")
    lookback = selection.get("lookback")
    if lookback is not None:
        if not isinstance(lookback, dict) or lookback.keys() not in ({"days"}, {"months"}):
            raise ValueError("Set the lookback in either days or months.")
        amount = next(iter(lookback.values()))
        if type(amount) is not int or amount < 1:
            raise ValueError("Lookback must be a positive whole number of days or months.")
    return selection


def received_cutoff(lookback, now):
    if lookback is None:
        return None
    if "days" in lookback:
        cutoff = now - timedelta(days=lookback["days"])
    else:
        year, month = divmod(now.year * 12 + now.month - 1 - lookback["months"], 12)
        month += 1
        cutoff = now.replace(year=year, month=month, day=min(now.day, monthrange(year, month)[1]))
    return cutoff.timestamp() * 1000


def load_settings(path):
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    if not isinstance(settings, dict) or settings.keys() != SETTINGS_FIELDS:
        raise ValueError("Settings must contain the expected fields.")
    settings["provider"] = provider_from(settings)
    for key in ("source", "label_id", "label_name"):
        required_text(settings.get(key), key)
    positive_integer(settings.get("batch_size"))
    if type(settings.get("mark_as_read")) is not bool:
        raise ValueError("Saved marking preference must be true or false.")
    if not isinstance(settings["industry"], str):
        raise ValueError("Saved industry must be text.")
    if settings["storage_scope"] not in ("shared", "chat"):
        raise ValueError("Saved storage scope must be shared or chat.")
    validate_selection(settings["selection"])
    return settings


def setup(path, data):
    existing = load_settings(path) or {}
    source = source_from(data)
    previous_mark = existing.get("mark_as_read") if existing.get("source") == source else None
    mark_as_read = data.get("mark_as_read", previous_mark)
    industry = data.get("industry", existing.get("industry", ""))
    storage_scope = data.get("storage_scope", existing.get("storage_scope"))
    if storage_scope not in ("shared", "chat"):
        raise ValueError("Choose shared or chat-only storage.")
    if existing and existing["storage_scope"] != storage_scope:
        raise ValueError("Choose a new data folder to change the storage scope.")
    if type(mark_as_read) is not bool:
        raise ValueError("Choose whether to mark processed emails as read.")
    if not isinstance(industry, str):
        raise ValueError("Provide an industry as text.")
    settings = {
        "provider": provider_from(data),
        "source": source,
        "label_id": data["label_id"],
        "label_name": required_text(data.get("label_name"), "Label or folder name"),
        "batch_size": positive_integer(data.get("batch_size", existing.get("batch_size", 5))),
        "mark_as_read": mark_as_read,
        "industry": industry.strip(),
        "selection": validate_selection(data.get("selection", existing.get("selection"))),
        "storage_scope": storage_scope,
    }
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
            json.dump(settings, temporary, ensure_ascii=False, indent=2)
            temporary.write("\n")
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    return {"settings": settings, "path": str(path)}


def select(path, data, source, batch_size, selection):
    candidates = {}
    messages = data.get("messages")
    if not isinstance(messages, list):
        raise ValueError("Messages must be a list.")
    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("Each message must be an object.")
        message_id = required_text(message.get("id"), "Message ID")
        timestamp = message.get("received_ms")
        if type(timestamp) is not int:
            raise ValueError("Received timestamp must be integer milliseconds.")
        if candidates.setdefault(message_id, timestamp) != timestamp:
            raise ValueError("Conflicting timestamps for one message ID.")

    seen = set()
    with read_database(path, "processed") as db:
        if db:
            seen.update(
                row["message_key"] for row in db.execute(
                    "SELECT message_key FROM processed WHERE source = ?", (source,)
                )
            )
    cutoff = received_cutoff(selection.get("lookback"), datetime.now(timezone.utc))
    eligible = (
        (message_id, timestamp) for message_id, timestamp in candidates.items()
        if cutoff is None or timestamp >= cutoff
    )
    direction = -1 if selection["order"] == "newest" else 1
    ordered = sorted(eligible, key=lambda message: (direction * message[1], message[0]))
    selected = []
    for message_id, timestamp in ordered:
        if fingerprint(source, message_id) in seen:
            continue
        selected.append({"id": message_id, "received_ms": timestamp})
        if len(selected) == batch_size:
            break
    return selected


def run(args):
    state = args.data_dir.expanduser()
    if not state.is_absolute():
        raise ValueError("Provide the absolute path of the digest data folder.")
    if state.is_symlink():
        raise ValueError("The digest data folder must not be a symbolic link.")
    state = state.resolve()
    if args.command == "data-path":
        return {"path": str(state)}
    settings_path = state / "settings.json"
    history_path = state / "history.sqlite3"
    if settings_path.is_symlink() or history_path.is_symlink():
        raise ValueError("Digest settings and history must be regular files.")
    if args.command == "load":
        settings = load_settings(settings_path)
        return {**settings, "cadence": cadence(history_path)} if settings else None

    data = json.load(sys.stdin)
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object.")
    if args.command == "forget-schedule":
        return forget_schedule(history_path, data) if history_path.is_file() else {"cleared": False}
    if args.command == "setup":
        if settings_path.exists():
            with database(history_path) as db:
                if load_settings(settings_path)["source"] != source_from(data):
                    ensure_source_can_change(db)
                return setup(settings_path, data)
        return setup(settings_path, data)

    source = source_from(data)
    unsaved = getattr(args, "unsaved", False)
    saved = None if unsaved else load_settings(settings_path)
    if not unsaved and (saved is None or saved["source"] != source):
        raise ValueError("Connected provider, mailbox, or location does not match saved settings.")
    if args.command == "verify-source":
        return {"verified": True}
    if args.command == "cadence":
        if saved["storage_scope"] == "chat" and data.get("action") in ("claim", "confirm"):
            raise ValueError("A recurring digest needs storage shared across chats and scheduled runs.")
        return update_cadence(history_path, data)
    if args.command == "latest-digest":
        return saved_digest(history_path, source, data)
    if args.command == "begin-run":
        def read_preference():
            current = None if unsaved else load_settings(settings_path)
            if not unsaved and (current is None or current["source"] != source):
                raise ValueError("The saved mailbox source changed before the run began.")
            mark_as_read = data.get("mark_as_read", current["mark_as_read"] if current else False)
            if type(mark_as_read) is not bool:
                raise ValueError("The read-status setting must be true or false.")
            return mark_as_read

        return begin_run(history_path, source, read_preference)
    if args.command != "select":
        return continue_run(history_path, source, args.command, data, fingerprint)
    default_size = saved["batch_size"] if saved else 5
    selection = validate_selection(data.get("selection", saved["selection"] if saved else None))
    return select(
        history_path, data, source, positive_integer(data.get("batch_size", default_size)), selection
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True, help="Absolute digest data folder.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("data-path")
    commands.add_parser("forget-schedule")
    commands.add_parser("load")
    commands.add_parser("setup")
    commands.add_parser("verify-source")
    commands.add_parser("cadence")
    for command in (
        "select", "begin-run", "renew-run", "save-digest",
        "finish-run", "release-run", "latest-digest",
    ):
        subparser = commands.add_parser(command)
        subparser.add_argument("--unsaved", action="store_true")
    try:
        print(json.dumps(run(parser.parse_args()), ensure_ascii=True))
    except (ValueError, OverflowError, OSError, sqlite3.Error) as error:
        print(f"Newsletter state error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
