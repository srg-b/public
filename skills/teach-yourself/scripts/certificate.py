#!/usr/bin/env python3
"""Make the learner's certificate, once every module is passed.

Usage: python3 certificate.py <course folder> "<name on the certificate>"

Writes certificate.html in the course folder: one A4 page, which the learner can
save as a PDF from their browser's print window. Needs only Python's standard
library.
"""
import datetime
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import course as database
import study_record


def passed_on(module):
    """The day of the exam that made the module a pass. Later exams for a higher grade don't change it."""
    for count in range(1, len(module["exams"]) + 1):
        if database.results({**module, "exams": module["exams"][:count]})["passed"]:
            return module["exams"][count - 1]["date"]


def main():
    if len(sys.argv) != 3 or not sys.argv[2].strip():
        print(__doc__)
        return 2
    folder = Path(sys.argv[1])
    db = json.loads((folder / "course.json").read_text(encoding="utf-8"))
    errors = []
    database.check_schema(db, json.loads(database.SCHEMA.read_text(encoding="utf-8")), "course.json", errors)
    if errors:
        print("No certificate was made, because course.json has mistakes. Run course.py to see them.")
        return 1
    grade = database.final_grade(db)
    if grade is None:
        print("No certificate was made, because not every module is passed yet.")
        return 1

    day = datetime.date.fromisoformat(max(map(passed_on, db["modules"])))
    data = {
        "name": sys.argv[2].strip(),
        "title": db["course"]["title"],
        "cover": study_record.cover_of(db["course"].get("field")),
        "completed": f"{day.day} {day:%B %Y}",
        "hours": max(1, int(sum(m["hours"] for m in db["modules"]) + 0.5)),
        "capabilities": [c["text"] for c in db["capabilities"]],
        "grade": grade,
        "modules": [{"title": m["title"], "grade": database.results(m)["average"]} for m in db["modules"]],
    }
    page = folder / "certificate.html"
    page.write_text(study_record.build("certificate.html", data), encoding="utf-8")
    print(f"Made {page}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
