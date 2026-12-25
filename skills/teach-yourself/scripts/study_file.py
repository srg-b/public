#!/usr/bin/env python3
"""Add the next checked pieces to the file the learner reads.

Usage: python3 study_file.py <course folder> [item ...]

Works on the current module. Without items it adds what comes next in the
teaching order, up to and including the next small task. With items, such as
02-worked-example.md or m2t1, it adds only those. The text is copied word for
word; only the headings go one level down. What is already in the file stays
as it is. Needs only Python's standard library.
"""
import json
import sys
from pathlib import Path


def heading_down(text):
    """Turn # into ## and so on, but not inside code blocks."""
    lines, in_code = [], False
    for line in text.strip().splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
        lines.append("#" + line if line.startswith("#") and not in_code else line)
    return lines


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    course = Path(sys.argv[1])
    db = json.loads((course / "course.json").read_text(encoding="utf-8"))
    number, module = next(
        ((i, m) for i, m in enumerate(db["modules"], 1) if m["id"] == db["course"]["current_module"]), (0, None)
    )
    if module is None or module["status"] != "ready":
        print("The current module isn't ready, so there is nothing to hand out.")
        return 1

    items = {r["file"]: {**r, "path": r["file"], "done": r["status"] == "read"} for r in module["readings"]}
    items.update({t["id"]: {**t, "path": t["id"] + ".md", "done": t["status"] == "passed"} for t in module["tasks"]})
    unknown = [i for i in sys.argv[2:] if i not in items]
    if unknown:
        print(f"Not in this module: {', '.join(unknown)}")
        return 1

    pieces = course / "modules" / module["folder"] / "pieces"
    practice = pieces / "practice.md"
    shared = heading_down(practice.read_text(encoding="utf-8")) if practice.is_file() else []
    target = course / "almanac" / f"{module['folder']}.md"
    if target.is_file():
        text = target.read_text(encoding="utf-8").rstrip("\n")
    else:
        text = f"# Module {number}: {module['title']}\n\n{module['introduction']}"
        if shared:
            text += "\n\n" + "\n".join(shared)

    titles = {line: "practice.md" for line in shared if line.startswith("## ")}
    for name in items:
        path = pieces / items[name]["path"]
        lines = heading_down(path.read_text(encoding="utf-8")) if path.is_file() else []
        if not lines or not lines[0].startswith("## "):
            print(f"{path} doesn't exist or doesn't start with its title, as '# Title'. Nothing was added.")
            return 1
        if lines[0] in titles:
            print(f"{name} and {titles[lines[0]]} have the same title. Nothing was added.")
            return 1
        titles[lines[0]] = name

    asked, tasks = sys.argv[2:], {t["id"] for t in module["tasks"]}
    added = []
    for name in asked or module["teaching_order"]:
        lines = heading_down((pieces / items[name]["path"]).read_text(encoding="utf-8"))
        if items[name]["done"] and not asked:
            continue
        if lines[0] in text.splitlines():
            if name in tasks and not asked:
                break  # The learner still has to do this one.
            continue
        lines[1:1] = ["", f"*About {items[name]['minutes']:g} minutes*"]
        text += "\n\n" + "\n".join(lines)
        added.append(name)
        if name in tasks and not asked:
            break

    target.parent.mkdir(exist_ok=True)
    target.write_text(text + "\n", encoding="utf-8")
    if added:
        minutes = sum(items[name]["minutes"] for name in added)
        print(f"Added to {target}: {', '.join(added)}. Together about {minutes:g} minutes.")
    else:
        print(f"Nothing added. What is due now is already in {target}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
