# AI Newsletter Digest

An agent skill that turns the AI and product newsletters in your mailbox into one practical digest: what you can use or decide today. It helps you choose newsletters to subscribe to, reads them from a Gmail label or an Outlook folder, and can run on demand, on a schedule, or as a read-only preview.

## Requirements

- An assistant that supports agent skills (SKILL.md), such as Claude, Claude Code, Codex or Cursor.
- Python 3.8 or later where the assistant runs.
- A connected mailbox. Gmail and Outlook work out of the box; other providers work when their connector can search, read and label mail.

## Install

With the skills CLI:

```bash
npx skills add srg-b/public --skill ai-newsletter-digest
```

With the GitHub CLI:

```bash
gh skill install srg-b/public ai-newsletter-digest
```

Or by hand: copy the `skills/ai-newsletter-digest` folder into your assistant's skills folder, for example `~/.claude/skills/` for Claude Code.

## Use

Ask your assistant:

> Use AI Newsletter Digest to set up my digest.

Setup takes five short steps: which newsletters you read, where they land in your mailbox, how the digest should read, your industry, and whether to run it on a schedule. After that, ask for a digest whenever you want one, or ask for a preview to see the result without marking anything as read.

## Where your data lives

For setup that carries across chats, use the assistant’s private, reusable storage folder or connect a permanent folder it can find again. The skill saves data under `.ai-newsletter-digest` there and tells you the saved path. A scheduled run needs access to the same folder and mailbox.

If shared storage is unavailable and you prefer to keep the setup in the current chat, the skill can save it in that chat’s workspace for manual runs. If that workspace becomes unavailable, or you start a new chat, you may need to onboard again.

The folder holds `settings.json` for preferences and `history.sqlite3` for history, scheduling state, and saved digests. Ask the skill to show the folder while it is installed. If you move a shared folder, update any scheduled task to use the new path.

## Uninstall and clean up

While the skill is installed, ask **“Uninstall newsletter digest.”** It will identify the scheduled task if you have one and ask whether to keep or delete saved data.

If you already removed the skill, or prefer to clean up yourself:

1. If you scheduled a digest, open your assistant’s scheduled tasks. Cancel the **AI Newsletter Digest** task whose instructions name your data folder. Confirm it is gone and wait for any active digest run to finish.
2. Find `.ai-newsletter-digest` in the shared folder you used during setup or in the original chat’s workspace if you saved it there. Keep it to retain your settings, processing history, and past digests. To erase them, move that folder to the Trash or Recycle Bin. If you keep the data and later reinstall, tell the skill that you canceled the old task so it can clear the saved schedule record.
3. If the skill is still installed, use your assistant’s uninstall action or remove the installed `ai-newsletter-digest` folder.
