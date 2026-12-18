# Local state

## Choose the storage location

Use `.ai-newsletter-digest` inside a private per-user folder the assistant exposes or the reader connects. Treat it as shared only when the assistant can identify the same location in a fresh chat and its helper can read and write there. A path inside the current chat workspace alone is chat-only. Ask for access to the chosen folder if required.

Reuse the folder already selected for this chat. Otherwise look for saved settings in the known shared folder, then in the current chat workspace. When no shared folder is available and the reader declines to connect one, ask before saving in `.ai-newsletter-digest` inside the current chat workspace. Allow manual runs there. Explain that later chats, or a future session that loses the workspace, can require onboarding again. If the reader declines to save there, use a read-only preview.

Run `python3 <absolute-skill-directory>/scripts/state.py --data-dir <absolute-data-folder> <command>`. Pass the same folder for each run, with `storage_scope` set to `shared` or `chat` at first setup. For an unsaved preview without a data folder, pass a dedicated unused path and use only read-only commands.

The folder holds separate files for preferences (`settings.json`) and run state (`history.sqlite3`). Keep them out of shared repositories and publication ZIPs. The database stores scoped message fingerprints, cadence status, a prepared digest and its pending message IDs, and private copies of finalized digests. Finalization removes the active record with the raw message IDs. Do not copy full email bodies or credentials into local state.

The helper accepts JSON on standard input and returns JSON. Use a structured process-input mechanism when available. In a shell, pass the serialized JSON in a quoted here-document whose delimiter is absent from the serialized input, or redirect an already prepared private JSON input file. Never interpolate account identifiers or provider data into executable shell text. Do not echo helper inputs or message IDs in the digest.

For each command that takes a source, pass `provider` (`gmail`, `outlook`, or a stable identifier for another provider), `mailbox` (the provider's verified account identifier, usually its email address), and `label_id` (the exact label or folder ID).

The `selection` object records the chosen `order` as `"newest"` or `"oldest"`. For an unlimited date window, omit `lookback`. For “oldest first, within the past month”, use `{"order":"oldest","lookback":{"months":1}}`. For a custom window, use a positive whole number of `days` or `months`, such as `{"order":"newest","lookback":{"days":7}}`. The helper calculates the inclusive cutoff in UTC on each run. For calendar months, it uses the last day of the earlier month when the matching day does not exist.

| Command | Input and result |
|---|---|
| `data-path` | No input. Returns the resolved folder as `path` without creating it. |
| `forget-schedule` | Clears a saved `task_id` or `claim_id` after the assistant verifies cancellation or that no task was created. See the [Uninstall workflow](uninstall.md). |
| `load` | No input. Returns saved settings with `cadence` status and task ID, or JSON `null` if settings are absent. An unset cadence is `pending`. |
| `verify-source` | Supply the source before searching. Confirms it matches saved settings or fails. |
| `setup` | Supply the source and `label_name` (label name or folder path). First setup needs `storage_scope`, `selection`, and `mark_as_read` (boolean chosen by the reader). The initial `batch_size` is 5 if omitted. On edits the helper preserves omitted preferences. A new source needs its own read-status choice. Pass an empty `industry` string to clear it. Returns settings and their path. |
| `select` | Supply the source and `messages` (objects with `id` and integer `received_ms`, normalized to UTC milliseconds since the Unix epoch). Supply `selection` for an unsaved run. In a saved run it defaults to the stored choice. An explicit `selection` or `batch_size` applies to this run only. Returns the selected message ID and timestamp pairs in the chosen order. |

For a first-run preview without settings, supply the session's source and order to `select` with `--unsaved` after the command. Confirm an explicit one-run source override before searching and use `--unsaved` consistently for any run commands in that source. Marking messages read in the override source requires separate authorization. Ordinary runs verify the saved source. `load`, `select`, and `latest-digest` never create or change state. See [Run recovery](run-recovery.md) and [Scheduling](scheduling.md) for their commands.
