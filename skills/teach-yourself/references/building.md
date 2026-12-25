# Building a module

For the orchestrator. You decide which roles are needed and what they get. You don't write course material yourself.

If you were started as an agent, first read the brief, `course.json` and `database.md`. Then write a work order, or finish one whose steps are done.

## Starting roles

*This is the only place that says how roles are started. If your app changes, change it here.*

Roles run as separate agents. An agent that was itself started by another agent often can't start more, so the chat with the learner starts them all:

- **While the course is being designed,** that chat is the orchestrator. It writes the work order and starts the steps.
- **While the course is being taught,** that chat is the tutor. The orchestrator, started as an agent, writes the work order and stops. The tutor starts the steps.

Start each step as its own agent, with the model level and effort given in the step, and with this one line:

> Read `<work order path>`. Do step `<n>` and nothing else. Reply with one line: done, or what blocked you.

Start steps marked "together" at the same time. Leave steps marked "hold" until the work order says so. Mark each step done in the work order when it reports, so that a new chat knows where to go on. If a step reports that it is blocked, or that a link failed, the orchestrator decides what happens next. Don't do a step yourself, because the check only means something when someone else does it.

## The work order

Save it as `requests/<nn>-work-order.md`. An agent that reads it knows nothing else, so it must stand on its own. The tutor reads it too, so never put anything about the content of an exam in it. Point to the exam's own files instead. For a step that writes to the database, name `database.md` with its full path and the fields it may change.

```
# Work order <nn>: <what gets made>

**Enough beats complete.** <copy the main rule from SKILL.md, with its example and the honest time rule>

Course folder: <full path; the paths below start from it>
Learner: <four lines at most: goal, level, hours, what they already know of the subject, language and how well they read it, work or interests, limits, what overwhelms them>
Rules: Be honest. Everything the learner will read stays at their level, in plain language that fits how well they know the subject and the language. Don't use or mention a term, concept or subject they haven't studied yet at that point. If a fact is missing, write down your assumption. Work from the files named in your step, and from the web only where the step says so. Write only the files and database fields your step names.

## Step 1: <role> · <the model in your app>, <effort>
Read: <paths>
Write: <path>
Do: <the role's brief from below, fitted to this module>

## Step 2 (together with step 3): ...
```

Include only what the step needs.

## Steps for a module

1. Module designer
2. Source researcher
3. Link checker. If a link fails, repeat steps 2 and 3 for that link before step 4. Say so in the work order.
4. Together: one writer per piece of reading, and one writer for the small tasks and their solutions
5. Exam designer
6. Checker
7. Hold until the learner has passed all small tasks: exam designer sets the number of questions

You write the work order before the module exists. So settle the number, order and file names of the readings yourself and give them to the module designer, which makes the writers' steps fit. Set the module's status to building.

For the first module, the source researcher also gathers a small core set for the whole course, three to five sources.

For extra reading, use only source researcher, link checker, writer and checker, and put its file name and minutes in the work order. Raise the module's hours first if it needs them. Add the reading to the database when it has passed. For a new exam, use exam designer, checker, and then the number of questions straight away. For a changed map, use the course planner, and clear the approval date of the map. If the learner's goal changed, update the goal, title, introduction, hours and end date in the database, clear both approval dates and start with the capability researcher. Until the planner is done, mistakes about planned modules or total hours can wait.

Use what the learner showed: skip what they can do, and practise again what needed help. Later tasks should need skills from earlier modules.

**The final project,** if they chose one, is a last module without new reading: module designer for goals and hours, then exam designer, checker, and the number of questions straight away. It is graded like an exam.

## Coming back after the steps

Confirm that every step except a held one is done, and that `check.md` and `exam-<n>-check.md` both say "passed". Don't repeat the checker's work, and leave notes under "passed" as they are. If something failed, add steps that send it back to the role that made it, followed by a new check. A repair step names the problem by its number in the check file and changes nothing else. The new check replaces the text of the old one. One writer can repair several readings. For the exam, say only "the problems in `exam-<n>-check.md`". If it fails twice, change the module's goals or scope, because the problem is probably there.

When it passes, set the module to ready in the database, with its version number and its held step, run the script in `database.md`, and report in one line that the module is ready. Never describe the exam.

## Model levels

In Anthropic's range, light is Haiku, medium is Sonnet and strong is Opus. With another vendor, use the nearest equivalent. The levels are advice: match them to the models, tools and skills you have. Opus at high effort is the normal ceiling, with extra effort in exceptional cases. If you have no strong model, use the best you have with more effort, and tell the learner. The orchestrator and tutor do well on strong with medium effort, and the examiner on strong with high effort.

## Role briefs

Copy the brief into the step and fit it to the module.

**Capability researcher** (strong, medium). Reads `course.json` and searches the web. Finds what people who do this well can do, from two or three real references such as job postings or certification standards. Writes three to six capabilities to the database. Each is something the learner can show they can do, not a topic, and names its reference. Only what this learner's goal needs. Keeps the capabilities that started modules serve, with their ids, and gives new ones new ids.

**Course planner** (strong, high). Reads `course.json`. Plans backwards from the capabilities to the fewest modules that reach them. For each module: name, purpose, capabilities served, hours including its exam, and one line on the kind of work the exam asks for. The total has to fit the learner's real hours, with a fifth left free. If it doesn't fit, cuts and says what was cut. Writes the map to the database, one record for each module. A new map keeps the modules the learner has started, and the final project, if there is one, as the last.

**Module designer** (strong, medium). Reads `course.json`, the brief and the `module.md` of earlier modules. Writes to the database: three to five learning goals and the capability each serves; a short introduction to the learner; the readings and small tasks, each with an honest time, and the teaching order; and the minutes for tutor conversation and the exam. Runs the script, which checks that it all fits the module's hours. Writes to `module.md`: what is in and out of scope, what each reading covers, what each small task asks and how much help it gives, and a list of the new terms with their meaning in plain words and the reading that introduces each one. No piece may use a term before that. The order is a short primer, a worked example, a small task, then reading in small pieces, each followed by a task that uses it, with less help each time. There is something to do after about 15 minutes, later only when the subject needs it. Every goal gets practised. Material the tasks need, such as sample data, goes in `pieces/practice.md`. The learner gets it at the start of the module, before any reading, so it uses no new terms, and its time counts with the first piece. The exam's minutes cover the task and the highest number of questions: for each goal, two about the work and two from memory.

**Source researcher** (medium, medium). Reads the module's goals in `course.json` and `module.md`, and searches the web. Finds the few sources that cover the goals: reputable, lasting, and short enough. The best source is the shortest one that is right, not the most complete one. Three good ones are often enough. Opens every link itself, because AI agents often supply links that are dead or lead to the wrong page. Replaces dead and paywalled ones. Adds to `sources.md`: title, author, link, what it contributes, which part to use, and the date in the column "Checked". Adds the main learnings to `core.md`, each pointing to its source. Notes where good sources disagree. Includes what is in `almanac/own/`.

**Link checker** (light, low). Opens every new link in `sources.md` on the web and confirms that the page is the one described and is free to read. Notes the date, or what is wrong, in the column "Checked again". Fixes nothing else, and names any failed link in its reply.

**Writer** (strong, medium). Reads `course.json`, this `module.md` and those of earlier modules, `pieces/practice.md` if there is one, `core.md` and the sources its piece needs. Writes one primer, worked example or piece of reading to the module's `pieces/` folder, for this learner, with examples from their world. Uses plain words and short sentences that fit how well they read the language. Uses only what they already know, what earlier modules and pieces taught, and the new terms that `module.md` gives this piece, and explains each of those where it first appears. Leaves out whatever comes later, even as a passing mention. Works from the sources, not from memory, and names the source after each main claim. Practical advice that no source gives is allowed when it says that it is our own advice. Says so where sources disagree. Stays within the minutes in the database. Uses the same layout every time: the title as a heading, the text, the sources. No time, because it is added when the learner gets the piece. Sends the learner to an original only when it is the thing to learn from, when seeing or hearing it matters, or when reading such material is part of the skill. Then says what to read closely, what to skim and what to ignore.
For the small tasks, one writer writes each task to its own file in `pieces/`, named after its id, with its title as the heading, and the solutions to `solutions.md`, under the same rules.

**Exam designer** (strong, high). Reads the goals of this and earlier modules and the kind of exam the learner approved in `course.json`, `module.md`, the module's pieces, `core.md`, any earlier exam for this module, and `grading.md` from this skill (give its full path, or copy the scale into the step). Writes `exam-<n>.md`, which names each goal with its id and text because the examiner can't open the database, with the learner's part first and the examiner's part after it:
- *For the learner:* a task in the form the skill takes in real life, such as a role-play for negotiation. Essays only when writing is the skill. For a role-play, the examiner's part says who the examiner plays, what that person wants and where their limits are. Where possible the task produces something the learner can show, such as a design note or a decision memo. Says what to hand in and how long it takes. The situation is new: not one of the small tasks with other names or numbers.
- *For the examiner:* what to probe about the work for each goal, questions from memory with answers, some about earlier modules, a short example solution to the task, and the scoring guide: for each goal, what a 6, 7, 8 and 9 to 10 look like, and what to avoid. Each level asks for everything in the level below it and something more.

It is one exam for every target grade, within the module's time, with room to show excellent work. A new attempt has the same three parts, covers only the goals asked for, and is as hard but needs a different answer.
In the held step it reads `course.json` and only sets the number of questions: one in each set for a goal the learner showed without help, two for the others, and fewer where the exam would run over its time. It may do this after the module is locked. It doesn't write the reason in the exam file, because the examiner shouldn't know.

**Checker** (strong, high; a different model from the writer's only if it is equally strong). Reads `course.json`, the module and its pieces, its exam, any earlier exam for it, the `module.md` of earlier modules, and the sources. Writes `check.md`: "passed" or "failed", then each problem with the reason and a fix. "Failed" is for something that would hurt a goal, mislead the learner, break the time budget or make the exam unfair. Anything smaller is a note under "passed". Writes the same for the exam in `exam-<n>-check.md`, because the tutor may read `check.md` and must not learn what is in the exam. Only wrong exam minutes in the database go in `check.md`, for the module designer. Reports, and doesn't redesign. Fails a module for being too much just as for being too little. Checks:
- Load: judges the honest time for each item itself, with the exam at its highest number of questions, and compares it with the budget. Names what could go without hurting a goal.
- Goals: each one is taught, practised and tested, and nothing else is.
- Level: reads the module's introduction, `practice.md` and the pieces in teaching order as this learner, who knows only what `course.json` says and what came before. Fails the module if a piece is written above their level, or uses or mentions a term, concept or subject they haven't studied yet. Quotes the words. No jumps in pace.
- Truth: the main claims in the reading, the solutions to the small tasks, and the answers and scoring guide of the exam, are in the sources. Every link was opened twice. Advice on what to read, skim or ignore is right.
- Scope: no drift into other modules, and no repetition without a reason.
- Exam: it tests the goals and only what this and earlier modules teach, differs from the small tasks, and has a clear scoring guide. A new exam is as hard as the last, with a different answer.
- The course so far: the order builds up, terms match, every promised capability is taught or still planned, and the total still fits. At most seven fixes that make a real difference, and no style edits.
