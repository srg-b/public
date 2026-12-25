#!/usr/bin/env python3
"""Check a course database and calculate the grades.

Usage: python3 course.py <course folder or course.json>

Prints every mistake with its place in the file, then best grades, averages
and what is passed. If a field itself is wrong, it prints no grades. Changes nothing. Needs only Python's standard library.
Exit code: 0 if the database is right, 1 if it has mistakes, 2 if it can't be read.
"""
import datetime
import json
import re
import sys
from pathlib import Path

SCHEMA = Path(__file__).resolve().parent.parent / "references" / "course.schema.json"
PASS = 6

TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
}


def check_schema(value, schema, place, errors):
    """Check value against the parts of JSON Schema that course.schema.json uses."""
    types = schema.get("type")
    if types:
        types = types if isinstance(types, list) else [types]
        if not any(TYPES[t](value) for t in types):
            errors.append(f"{place}: should be {' or '.join(types)}, is {json.dumps(value)[:60]}")
            return
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{place}: is {value!r}, should be one of {schema['enum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{place}: {value!r} doesn't fit the pattern {schema['pattern']}")
        if schema.get("format") == "date":
            try:
                if len(value) != 10:
                    raise ValueError
                datetime.date.fromisoformat(value)
            except ValueError:
                errors.append(f"{place}: {value!r} is not a date like 2026-01-31")
    if TYPES["number"](value):
        if value < schema.get("minimum", value):
            errors.append(f"{place}: {value} is below {schema['minimum']}")
        if value > schema.get("maximum", value):
            errors.append(f"{place}: {value} is above {schema['maximum']}")
    if isinstance(value, list):
        for i, item in enumerate(value):
            name = item.get("id", item.get("number", i)) if isinstance(item, dict) else i
            check_schema(item, schema.get("items", {}), f"{place}[{name}]", errors)
    if isinstance(value, dict):
        known = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{place}: {key!r} is missing")
        for key, item in value.items():
            if key in known:
                check_schema(item, known[key], f"{place}.{key}", errors)
            elif schema.get("additionalProperties") is False:
                errors.append(f"{place}: {key!r} is not in the schema")
            elif isinstance(schema.get("additionalProperties"), dict):
                check_schema(item, schema["additionalProperties"], f"{place}.{key}", errors)


def check_links(db, folder, errors):
    """Check what a schema can't: ids that must exist, files, times and exams."""
    course, modules = db["course"], db["modules"]

    def unique(ids, place):
        for i in sorted({i for i in ids if ids.count(i) > 1}):
            errors.append(f"{place}: {i} is used more than once")

    def known(ids, allowed, place):
        for i in ids:
            if i not in allowed:
                errors.append(f"{place}: {i} doesn't exist")

    capabilities = [c["id"] for c in db["capabilities"]]
    fields = json.loads((SCHEMA.parent / "fields.json").read_text(encoding="utf-8"))["covers"]
    if course.get("field"):
        known([course["field"]], [f for c in fields for f in c["fields"]], "course.field")
    unique(capabilities, "capabilities")
    unique([m["id"] for m in modules], "modules")
    unique([m["folder"] for m in modules], "modules")
    if course["current_module"] is not None:
        known([course["current_module"]], [m["id"] for m in modules], "course.current_module")
    hours = sum(m["hours"] for m in modules)
    if course["hours_available"] is not None and hours > course["hours_available"]:
        errors.append(f"modules: {hours:g} hours planned, but the learner has {course['hours_available']:g}")

    open_exams = []
    for m in modules:
        place = f"modules[{m['id']}]"
        goals = [g["id"] for g in m["goals"]]
        known(m["capabilities"], capabilities, f"{place}.capabilities")
        known([g["capability"] for g in m["goals"]], capabilities, f"{place}.goals")
        unique(goals + [t["id"] for t in m["tasks"]], place)
        for i in goals + [t["id"] for t in m["tasks"]]:
            if not re.match(m["id"] + "[gt]", i):
                errors.append(f"{place}: {i} should start with {m['id']}")
        for t in m["tasks"]:
            known(t["goals"], goals, f"{place}.tasks[{t['id']}]")

        order = [r["file"] for r in m["readings"]] + [t["id"] for t in m["tasks"]]
        if sorted(m["teaching_order"]) != sorted(order):
            errors.append(f"{place}.teaching_order: should name every reading and small task once")

        minutes = sum(x["minutes"] for x in m["readings"] + m["tasks"])
        minutes += (m["conversation_minutes"] or 0) + (m["exam_minutes"] or 0)
        if minutes > m["hours"] * 60:
            errors.append(f"{place}: adds up to {minutes:g} minutes, but it has {m['hours'] * 60:g}")

        if m["status"] == "ready":
            if not goals:
                errors.append(f"{place}: is ready, but has no goals")
            if not m["introduction"]:
                errors.append(f"{place}: is ready, but introduction is empty")
            for key in ("version", "exam_minutes", "conversation_minutes"):
                if m[key] is None:
                    errors.append(f"{place}: is ready, but {key} is empty")
            if not m["final_project"]:
                practised = {i for t in m["tasks"] for i in t["goals"]}
                for i in goals:
                    if i not in practised:
                        errors.append(f"{place}: no small task practises {i}")
                if not (m["exams"] or m["held_step"]) and any(t["status"] != "passed" for t in m["tasks"]):
                    errors.append(f"{place}: is ready, but held_step is empty")
            for file in [r["file"] for r in m["readings"]] + [t["id"] + ".md" for t in m["tasks"]]:
                path = f"modules/{m['folder']}/pieces/{file}"
                if not (folder / path).is_file():
                    errors.append(f"{place}: {path} doesn't exist")

        numbers = [e["number"] for e in m["exams"]]
        if numbers != list(range(1, len(numbers) + 1)):
            errors.append(f"{place}.exams: numbers should run 1, 2, 3, oldest first")
        for e in m["exams"]:
            exam = f"{place}.exams[{e['number']}]"
            known(e["goals"], goals, exam)
            if e["status"] == "open":
                open_exams.append(exam)
                if any(t["status"] != "passed" for t in m["tasks"]):
                    errors.append(f"{exam}: is open, but not every small task is passed")
                if m["status"] != "ready" or m["held_step"]:
                    errors.append(f"{exam}: is open, but the module isn't ready or its held step isn't done")
            if e["status"] == "graded" and sorted(e["grades"]) != sorted(e["goals"]):
                errors.append(f"{exam}: needs one grade for each of its goals")
            if e["status"] != "graded" and e["grades"]:
                errors.append(f"{exam}: has grades, but its status is {e['status']!r}")
        earlier = [x["id"] for x in modules[: modules.index(m)] if not results(x)["passed"]]
        if earlier and (m["id"] == course["current_module"] or any(e["status"] == "open" for e in m["exams"])):
            errors.append(f"{place}: the learner is here, but {', '.join(earlier)} is not passed")
        if course["stage"] == "done" and not results(m)["passed"]:
            errors.append(f"course.stage: is done, but {m['id']} is not passed")
    if len(open_exams) > 1:
        errors.append(f"more than one exam is open: {', '.join(open_exams)}")


def results(module):
    """Best grade per goal, the average of those, and whether the module is passed."""
    best = {g["id"]: None for g in module["goals"]}
    for exam in module["exams"]:
        for goal, grade in exam["grades"].items():
            if exam["status"] == "graded":
                best[goal] = max(best.get(goal) or 0, grade)
    done = bool(best) and None not in best.values()
    average = None
    if done:
        # Half up, as on a report card. round() would turn 7.25 into 7.2.
        average = int(sum(best.values()) * 10 / len(best) + 0.5) / 10
    return {"best": best, "average": average, "passed": done and min(best.values()) >= PASS}


def final_grade(db):
    """The average of the module grades, once every module is passed. Otherwise None."""
    modules = [results(m) for m in db["modules"]]
    if not modules or not all(m["passed"] for m in modules):
        return None
    # In tenths, so that rounding half up isn't upset by how computers store decimals.
    tenths = sum(round(m["average"] * 10) for m in modules)
    return (2 * tenths + len(modules)) // (2 * len(modules)) / 10


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    path = Path(sys.argv[1])
    if path.is_dir():
        path = path / "course.json"
    try:
        db = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as problem:
        print(f"Can't read {path}: {problem}")
        return 2

    errors = []
    check_schema(db, json.loads(SCHEMA.read_text(encoding="utf-8")), "course.json", errors)
    readable = not errors
    if readable:
        check_links(db, path.parent, errors)
    if errors:
        print(f"{len(errors)} mistake(s) in {path}:")
        for error in errors:
            print(f"- {error}")
    else:
        print("The database is right.")
    if not readable:
        return 1

    if db["course"]["stage"] == "teaching" and not (db["course"]["capabilities_approved"] and db["course"]["map_approved"]):
        print("The learner still has to approve the capabilities or the map.")
    for m in db["modules"]:
        if not m["exams"]:
            continue
        r = results(m)
        grades = ", ".join(f"{goal} {grade or 'no grade'}" for goal, grade in r["best"].items())
        average = f"average {r['average']}, " if r["average"] is not None else ""
        print(f"{m['id']} {m['title']}: {grades}; {average}{'passed' if r['passed'] else 'not passed'}")
    if final_grade(db):
        print(f"Final grade of the course: {final_grade(db)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
