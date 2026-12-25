# Teach Yourself

An agent skill that builds a personal course on any subject and teaches it to you, one module at a time. You get a tutor, practice with feedback, graded exams, and progress that carries over from chat to chat.

The skill is based on the article [How to Teach Yourself Anything With ChatGPT](https://medium.com/@srgb/how-to-teach-yourself-anything-with-chatgpt-aaffbe597d6c) by Serge Bajic.

## How it works

The skill interviews you about your goal, what you already know and the hours you have. It then agrees with you on what you'll be able to do at the end, and on a map of modules that gets you there.

Only the first module is built up front. Each later one is made when you reach it, based on how you did so far. Material is kept to the least that gets you to your goal, with honest time estimates.

The work is split between separate agents, so that none of them checks its own work:

- **Orchestrator:** designs the course with you and plans each module.
- **Tutor:** teaches you, gives feedback on small tasks and helps when you're stuck.
- **Examiner:** runs and grades your exam in a separate chat, without knowing how you did in practice.
- **Behind the scenes:** other agents find sources, check links, write the material and the exams, and check each module before you see it.

## Exams and grades

Each module ends with an exam: a realistic task, questions about your work, and questions from memory. Grades run from 5 to 10, based on the Dutch scale. You pass a module when every learning goal gets at least a 6. You can retake an exam, and your best grade for each goal counts.

When you've passed every module, you get a certificate with your name, what you can now do, and your final grade: the average of your module grades. It's a personal record, not an accredited diploma.

## Requirements

- An assistant that supports agent skills (SKILL.md) and can start other agents, such as Claude Code.
- Web access, to find and check sources.
- Storage that new chats can open too, such as a project's own storage, a connected cloud drive or a folder on your computer.
- Python 3.8 or later, recommended. Without it, the skill can still teach, but it can't make your certificate or your study record, the page that shows your progress and grades.
- For a certificate in PDF: Python 3.10 or later, and Chrome, Chromium or Edge. Otherwise, you get it as a web page that you can save as a PDF from your browser.

Building a module starts several agents, some on strong models, so expect it to use more of your plan than a normal chat.

## Install

These commands install the skill for your whole user account, so that it's there in whichever folder you keep your course. To install in the current folder only, leave out `-g` or `--scope user`.

With the skills CLI, which asks which assistants to install to:

```bash
npx skills add srg-b/public --skill teach-yourself -g
```

With the GitHub CLI, logged in with `gh auth login`:

```bash
gh skill install srg-b/public teach-yourself --scope user
```

Choose your assistant when asked. If you're not asked, add `--agent` and its name, such as `--agent claude-code`.

Or by hand: copy the `skills/teach-yourself` folder into your assistant's skills folder, for example `~/.claude/skills/` for Claude Code.

## Use

Ask your assistant:

> Use the teach-yourself skill. I want to learn X.

The [user guide](USER-GUIDE.md) takes you through designing a course, studying with your tutor, and taking exams.

## Where your data lives

Your course is a folder of plain files in the storage you chose: your answers, grades and progress, what the skill knows about you as a learner, and the course material. To erase a course, delete its folder.

## What's new

See the [release notes](CHANGELOG.md).

## License

The skill is under the repository's MIT license. The bundled fonts, Hanken Grotesk and STIX Two Text, are under the SIL Open Font License, included next to the font files.
