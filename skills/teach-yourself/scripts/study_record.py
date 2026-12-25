#!/usr/bin/env python3
"""Make or update the learner's study record.

Usage: python3 study_record.py <course folder>

Writes <course folder>/study-record.html: one file with the page, the data from
course.json, the covers and the fonts, so that it opens anywhere.
Leaves out private facts about the learner and everything that belongs to the
tutor. Needs only Python's standard library.
"""
import base64
import datetime
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import course as database

PAGE = Path(__file__).resolve().parent.parent / "assets" / "study-record"
COURSE = ("title", "introduction", "current_module", "target_grade")
MODULE = ("id", "folder", "title", "purpose", "introduction", "hours", "exam_kind", "final_project", "status",
          "readings", "teaching_order", "exam_minutes", "exams")


def pick(record, keys):
    return {key: record[key] for key in keys if key in record}


def cover_of(field):
    covers = json.loads((database.SCHEMA.parent / "fields.json").read_text(encoding="utf-8"))["covers"]
    violet = next(c for c in covers if c["name"] == "Violet")  # for a course without a field
    cover = next((c for c in covers if field in c["fields"]), violet)
    return pick(cover, ("hex", "drawing"))


def build(template, data):
    """Put the data, the drawings and the fonts into a page."""
    # "<" is written as a code, so that no text in the course can end the script.
    script = f"window.COURSE = {json.dumps(data)};".replace("<", "\\u003c")
    page = (PAGE / template).read_text(encoding="utf-8")
    drawings = (PAGE / "covers.js").read_text(encoding="utf-8")
    page = page.replace('<script src="covers.js"></script>', f"<script>\n{drawings}</script>")
    page = re.sub(
        r"url\((fonts/[^)]+)\)",
        lambda m: f"url(data:font/woff2;base64,{base64.b64encode((PAGE / m[1]).read_bytes()).decode()})",
        page,
    )
    # The course goes in last, so that nothing above changes its text.
    page = page.replace('<script src="data.js"></script>', f"<script>{script}</script>")
    return page


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    folder = Path(sys.argv[1])
    db = json.loads((folder / "course.json").read_text(encoding="utf-8"))
    errors = []
    database.check_schema(db, json.loads(database.SCHEMA.read_text(encoding="utf-8")), "course.json", errors)
    if errors:
        print("The study record wasn't updated, because course.json has mistakes. Run course.py to see them.")
        return 1

    now = datetime.datetime.now()
    data = {
        "updated": f"{now.day} {now:%B %Y, %H:%M}",
        "cover": cover_of(db["course"].get("field")),
        "course": pick(db["course"], COURSE),
        "modules": [
            {
                **pick(m, MODULE),
                "file": f"{m['folder']}.md" if (folder / "almanac" / f"{m['folder']}.md").is_file() else "",
                "goals": [pick(g, ("id", "text", "practice")) for g in m["goals"]],
                "tasks": [pick(t, ("id", "title", "minutes", "status")) for t in m["tasks"]],
            }
            for m in db["modules"]
        ],
    }
    target = folder / "study-record.html"
    target.write_text(build("index.html", data), encoding="utf-8")
    print(f"Updated {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
