# Scheduling workflow

Use the assistant's built-in scheduling action for a confirmed recurring schedule. Before claiming or creating a task, verify that its execution environment can access the installed skill, the exact shared data folder, and the connected mailbox. A chat-only folder is for manual runs. If access cannot be verified or scheduling is unavailable, explain what is missing and leave the setup manual. Preserve any unresolved creation claim if a scheduler operation has already been attempted and its outcome is unknown.

Identify a digest task across chats by the absolute folder path returned by `data-path`. Use its saved scheduler ID first when available. Otherwise look privately for a task named **AI Newsletter Digest** whose prompt names that exact data folder. The delivery chat is a separate choice. Keep the existing delivery chat unless the reader asks to move it. If several tasks match, identify the ambiguity before creating or modifying a task.

Use the local helper's `cadence` command with the verified source and these actions:

- **`manual`** records that the reader finished onboarding and chose manual runs. Use it without making a scheduler call during first-time manual setup. For an explicit switch from scheduled to manual, pause the existing task, verify the pause, and supply its `task_id` to this action.
- **`claim`** reserves the digest's scheduling record immediately before calling the scheduler to create a task. Call the scheduler only if the helper returns `claimed: true`. If it returns an existing task or a creation in progress, reconcile that outcome instead.
- **`confirm`** records a verified active task. Supply its `task_id` after creation, lookup, or update. When resolving a pending creation, also supply its `claim_id`.
- **`clear`** resets a definitively failed creation to `pending`. Supply the corresponding `claim_id`. Use it only when the scheduler confirmed that it created no task.

If a matching task is active at the requested time and points to the current data folder, confirm and report it. Update that task if its cadence changed or the reader moved the data folder. If it is paused and the reader asks for scheduled runs, resume or update it. When a creation times out or returns an unknown outcome, keep the `creating` status and look for the matching task. Confirm it if found. If the outcome stays uncertain or lookup is unavailable, report the uncertainty and leave the claim in place. An empty lookup alone cannot prove that a concurrent or timed-out creation failed. Retry only after the outcome is confirmed.

If the reader kept their data after uninstalling and the scheduler confirms that the saved task is gone, use `forget-schedule` with that exact task ID before offering setup for a replacement. Preserve settings and history.

Use the confirmed days and time in the reader’s time zone. Set the task to run the digest. A reminder for the reader to run it does not fulfill the scheduled option. Adapt this prompt with the absolute path from `data-path`:

> Run the AI Newsletter Digest skill in normal mode using the exact saved data folder [digest data folder]. Before querying mail, confirm the helper can access that same folder and load settings marked as shared. Use the connected mailbox and the saved reading order, date window, batch size, and read-status choice. Return the digest to the configured delivery chat. If the skill, data folder, settings, or mailbox cannot be accessed, report what failed and stop. A scheduled run never starts onboarding or creates replacement settings.

Verify that creation or update succeeded. Give the reader the cadence, time zone, and next run if the scheduler reports it. If the scheduler requires an additional action or creation fails, report that status. The scheduler owns timing. Keep mailbox preferences in the skill's settings so scheduled runs pick up later changes.
