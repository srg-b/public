# AI Newsletter Digest

An agent skill that turns the AI and product newsletters in your mailbox into one practical digest: what you can use or decide today. It helps you choose newsletters to subscribe to, reads them from a Gmail label or an Outlook folder, and can run on demand, on a schedule, or as a read-only preview.

## How it works

Point the skill at one label or folder in your mailbox where your newsletters land, such as "Newsletters". If you don't have a set of newsletters you're happy with yet, it suggests five to sign up for: Lenny's Newsletter, The Product Compass, The Decoder, Future Tools and The Rundown AI. You sign up yourself, and you can pick any of them or none.

Each run takes the oldest unread newsletters it hasn't processed yet and turns them into one digest of 600 to 800 words, about a three-to-four-minute read. It takes five newsletters per run by default. Choose three for more depth per newsletter, or ten for just the highlights.

Your newsletters stay unread unless you ask it to mark them as read. The skill keeps its own record of what it has already processed, so nothing is covered twice.

## What the digest looks like

The digest is written for people who build products and want to put AI to work. Every digest has the same shape:

- **Main takeaway:** one short, practical paragraph.
- **Insights:** up to three ways product practice is changing with AI, each with a concrete example and what it changes for you.
- **Things To Know:** up to five tools, methods or how-tos you can try today.
- **Mental model:** one idea you can apply, when the newsletters support one.
- **Processing log:** every newsletter it read, and whether it was included, partly included, dropped or failed, with a short reason for each drop.

## What makes the cut

Your own product practice comes first: discovery, research, prototyping, experiments, decisions and how you use AI in your work. Ways a small team can work better come second. If you tell it your industry, it also covers news from that industry, but only when the item has a concrete use.

A tool or method only reaches Things To Know if you can use it today, there's evidence behind it, and there's a way to try it, such as a link or a step-by-step method. Announcements, promotions and tools you can't get access to yet are dropped. If nothing qualifies, the digest says so instead of padding the list.

## Requirements

- An assistant that supports agent skills (SKILL.md), such as Claude, Claude Code, Codex or Cursor.
- Python 3.8 or later where the assistant runs.
- A connected mailbox. Gmail and Outlook work out of the box; other providers work when their connector can search, read and label mail.

## Install

These commands install the skill for your whole user account, so that it's there in whichever folder you work. To install in the current folder only, leave out `-g` or `--scope user`.

With the skills CLI, which asks which assistants to install to:

```bash
npx skills add srg-b/public --skill ai-newsletter-digest -g
```

With the GitHub CLI, logged in with `gh auth login`:

```bash
gh skill install srg-b/public ai-newsletter-digest --scope user
```

Choose your assistant when asked. If you're not asked, add `--agent` and its name, such as `--agent claude-code`.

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
