# Teach Yourself: user guide

How to start a course, study a module, take an exam and pick up where you left off. To install the skill, see the [README](README.md#install).

## The short version

1. Tell your assistant what you want to learn, and design the course together.
2. Paste the line it gives you into a new chat, where your tutor takes over.
3. Read, do the small tasks, and get feedback.
4. Take the exam in another new chat.
5. Go back to your tutor for the result and the next module.

Whenever you need a new chat, the skill gives you the exact line to paste. The examples below show what those lines look like, with `<path>` for the place where your course is saved.

## 1. Start a course

If your assistant has projects, create one for the course. Pick a strong model, open a chat in the project and say:

> Use the teach-yourself skill. I want to learn negotiation, so that I can handle supplier contracts at work.

Saying why you want to learn it helps, because the course is built around that goal.

The skill then takes you through these steps:

1. **Storage.** It finds a place for your course files that new chats can open too. If it can't, it tells you what to connect.
2. **Interview.** It usually asks five to seven questions, one at a time: your goal, your experience, your hours, your limits, and what tends to make you give up. Unless you're a complete beginner, you also get two or three small challenges to find your level. Don't look up the answers, or the course will start at the wrong level.
3. **What you'll be able to do.** You get a list of three to six things. Change it until it's right, then approve it.
4. **The map.** You see the modules, the hours and the kind of exam for each, and what was left out. This is the time to object. You can also ask for a final project.
5. **Your own material.** If you have documents or notes the course should use, share them now.

The skill then builds your first module, which takes a while. When it's ready, you get a line for your tutor's chat.

## 2. Study with your tutor

Paste the line into a new chat in the same project:

> Continue my course as my tutor. Use the teach-yourself skill and read `<path>/course.json`.

In the first session, you set a target grade. A 6 is a pass, and an 8 or higher takes clearly more work. You can change your target at any time.

After that, a module goes like this:

- **Reading.** Everything you read in a module is in one file. The tutor links it, adds to it as you go, and tells you how long each new part takes.
- **Small tasks.** Bring your answer back to the chat. The tutor asks about your reasoning, corrects you, and may ask you to try again.
- **Hints.** If you're stuck, ask for one. You can also give up on a task and see the solution, but then you have to pass a similar task before the exam.

Stop whenever you like. Your progress is saved as you go.

## 3. Take the exam

The exam opens when you've passed all the small tasks. Your tutor gives you a line to paste into a new chat:

> I'm here for my exam. Use the teach-yourself skill, act as my examiner, and read `<path>/modules/<module>/exam-1.md`.

Pick a strong model with high effort for this chat, and set aside enough time. Don't open the exam file yourself, because it also holds the example solution and the scoring guide.

There are three parts: a task, questions about your work, and questions from memory. You can ask the examiner to clarify a question. Getting real help, from the examiner or your tutor, makes the exam invalid, and you'd have to take a new one.

At the end, you get feedback on each learning goal: your grade, the main reason for it, and what would have earned the next grade. If you think the examiner misread something, say so. For more study or practice, go to your tutor, who can read the same feedback.

## 4. After the exam

Go back to your tutor's chat. Ask about any feedback you didn't understand, and decide together what to do next.

| Result | What happens |
| --- | --- |
| Every goal is a 6 or higher | You pass, and the next module opens. |
| One or more goals are a 5 | You practise those goals, then take a new exam on them only. |
| You gave up, or accepted help | The tutor helps you, then you take a new exam on the same goals. |
| You passed but want a higher grade | You study further and take a new exam on the goals you choose. You can do this later too. |

Your best grade for each goal counts, so a retake can't lower your result.

The next module is built after this, based on what you've shown so far. That takes a while too.

## 5. Finish the course

The course is done when you've passed every module, including the final project if you chose one. Your tutor goes through what you can now do, then asks what name you want on your certificate.

The certificate is one page. It shows what you can now do, your grade for each module, and your final grade, which is the average of your module grades. It also says that an AI taught and graded the course, so it's a personal record and not an accredited diploma.

You get it as a PDF. If your tutor can't make one, open the web page it gives you and save it as a PDF from your browser's print window.

You can still raise a grade afterwards. Ask your tutor to make the certificate again when you have.

## Useful things to say to your tutor

| When you want to… | Say |
| --- | --- |
| see your progress and grades | "Update my study record." |
| get unstuck | "Give me a hint." |
| get more explanation | "I need extra reading on this." |
| change your target | "I want to aim for an 8 in this module." |
| improve an earlier grade | "I want to retake module 2 for a higher grade." |
| get a new certificate after raising a grade | "Make my certificate again." |
| change the course | "My goal has changed." The tutor has the map redone, and you approve it again. |

The study record is a page you open in your browser. It only changes when you ask for an update.

## If something goes wrong

- **A chat broke off or got too long.** Open a new chat in the same project and paste the same line again. The new chat continues from the saved files.
- **You lost the line.** Say "Continue my course as my tutor. Use the teach-yourself skill." and point to your course folder.
- **It says it can't start other agents.** The skill needs an app that can. Use a different one, such as Claude Code.
- **Something in the course looks wrong.** Tell your tutor. AI makes mistakes, even in checked material. If there's an error, you get a corrected version, and a grade you already have stands. If the error made your exam harder, you may retake that part.
- **It's too much, or too easy.** Tell your tutor. The course is meant to fit your hours and your level.
