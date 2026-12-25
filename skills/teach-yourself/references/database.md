# The database and the almanac

- **The database** is `course.json`: the facts about the course, the learner's progress and the grades. `course.schema.json`, next to this file, says exactly what goes in it. Don't add fields or invent values.
- **The almanac** is `almanac/`: what the course teaches from. It holds the main learnings, the sources, and one file per module that the learner reads, all in Markdown.

Module plans, pieces the learner hasn't been given yet, solutions, exams and requests belong in neither. They have their own files.

**One fact, one place.** Don't repeat in a Markdown file what the database holds. Refer to it by its id, such as `m2g1` for the first goal of module 2. An exam file does repeat its goals, because the examiner can't open the database.

**Don't store what can be calculated:** best grades, averages, the final grade, and whether a module is passed. The script below works them out.

## Changing it

1. Read `course.json` again just before you change it, because another agent may have changed it since.
2. Change only the fields that are yours.
3. Run `python3 <skill path>/scripts/course.py <course folder>`. It names every mistake, prints the grades and says which module is passed. Fix the mistakes before you go on. If you can't run Python, compare the file with the schema yourself, and work out the grades from `grading.md`.

Steps of a work order that run together never write to the database, because they would overwrite each other.

| Role | Writes |
| --- | --- |
| Orchestrator | `learner`, and in the design stage all of `course`; for a changed map, the goal, title, introduction, hours and end date, and clearing the approval dates; a module's status, version, held step, any extra reading and the hours for it; adding the final project |
| Capability researcher | `capabilities` |
| Course planner | `modules`, one record each, with status "planned"; `course.left_out` |
| Module designer | the module's introduction, goals, readings, tasks, teaching order and minutes |
| Tutor | in the teaching stage: practice, the status of readings and tasks, target grades, exam attempts, approval dates of a changed map, stage, current module and next step; changes in what is known about the learner |
| Examiner | after grading or closing an exam: that attempt, and the next step |

## A module in the database

```json
{
  "id": "m2",
  "folder": "02-combining-tables",
  "title": "Combining tables",
  "purpose": "Join two or three tables without losing or doubling rows.",
  "introduction": "Your orders, customers and campaigns sit in separate tables. In this module you learn to combine them in one question, and to notice when rows go missing or appear twice.",
  "capabilities": ["c2"],
  "hours": 3,
  "exam_kind": "Answer a campaign question and defend the query",
  "final_project": false,
  "status": "ready",
  "version": 1,
  "target_grade": null,
  "goals": [
    { "id": "m2g1", "text": "Choose the right join for a question", "capability": "c2", "practice": "alone", "practice_note": "" },
    { "id": "m2g2", "text": "Handle missing values after a join", "capability": "c2", "practice": "with help", "practice_note": "Used = NULL twice" }
  ],
  "readings": [{ "file": "01-primer.md", "title": "What a join does", "minutes": 5, "status": "read" }],
  "tasks": [{ "id": "m2t1", "title": "Orders with their customers", "goals": ["m2g1", "m2g2"], "minutes": 20, "status": "passed" }],
  "teaching_order": ["01-primer.md", "m2t1"],
  "conversation_minutes": 25,
  "exam_minutes": 50,
  "held_step": null,
  "exams": [
    { "number": 1, "date": "2026-01-31", "status": "graded", "goals": ["m2g1", "m2g2"], "grades": { "m2g1": 8, "m2g2": 5 } },
    { "number": 2, "date": "2026-02-04", "status": "open", "goals": ["m2g2"], "grades": {} }
  ]
}
```

A planned module has all these fields too, with empty lists and nulls for what isn't known yet. A learner's first course file has empty strings, empty lists and nulls in the same way.
