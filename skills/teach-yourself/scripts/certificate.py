#!/usr/bin/env python3
"""Make the learner's certificate, once every module is passed.

Usage: python3 certificate.py <course folder> "<name on the certificate>"

Writes certificate.html in the course folder, and certificate.pdf if it finds
a Chrome, Chromium or Edge browser to print it with. Needs only Python's
standard library.
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
import course as database
import study_record

BROWSERS = (
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
)


def passed_on(module):
    """The day of the exam that made the module a pass. Later exams for a higher grade don't change it."""
    for count in range(1, len(module["exams"]) + 1):
        if database.results({**module, "exams": module["exams"][:count]})["passed"]:
            return module["exams"][count - 1]["date"]


def make_pdf(page, pdf):
    for browser in filter(None, map(shutil.which, BROWSERS)):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
            made = Path(work) / "certificate.pdf"
            command = [browser, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={work}/profile",
                       "--no-pdf-header-footer", "--virtual-time-budget=5000", f"--print-to-pdf={made}"]
            if hasattr(os, "geteuid") and os.geteuid() == 0:
                command.append("--no-sandbox")  # Chrome refuses to start as root without this.
            try:
                subprocess.run([*command, page.resolve().as_uri()], capture_output=True, timeout=90)
            except (OSError, subprocess.TimeoutExpired):
                pass
            if made.is_file() and made.stat().st_size:
                shutil.copyfile(made, pdf)
                return True
    return False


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
    page, pdf = folder / "certificate.html", folder / "certificate.pdf"
    page.write_text(study_record.build("certificate.html", data), encoding="utf-8")
    if make_pdf(page, pdf):
        print(f"Made {pdf}")
    else:
        print(f"Made {page}, but found no browser here to turn it into a PDF.")
        if pdf.is_file():
            print(f"{pdf} is from an earlier time and may be out of date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
