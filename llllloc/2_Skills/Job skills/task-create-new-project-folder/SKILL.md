---
name: task-create-new-project-folder
description: Creates the folder of a new creative project as a full copy of his own master folder (MY TEMPLATE/Video), named YYMMDD_Client_Project, at the place he confirms, with Claude's note files inside and a row in the project map. Use when he asks to create, make or set up a project or job folder, or by itself when a new creative project starts and has no folder yet, even when he forgot to ask. Runs when he types its name, or when /llllloc:router or llllloc:project-creatives picks it. Also finds or makes the project's home in any app (Figma, Magnific, RunningHub, ComfyUI, a new platform), meaning the folder, and the space, canvas or file inside it, when a job first needs one there. Asks for the place first when he did not say it. The Mac folder part is not for an existing project, the app part is. Not for a code job (llllloc:project-code makes those), or sorting files into a project (llllloc:task-files-organize). Never overwrites, moves or deletes a folder.
---

# llllloc:task-create-new-project-folder (V3, 1 Dec 2026)

His words (1 Dec 2026): "if i forget to ask you, you need to auto do it, but always confirmation me the location of the folder first if i forget to say".

## TOP RULES

1. AUTO. A new creative project with no folder gets one, asked or not, before the first file of the job is made. Why: without it, files land loose and get moved later.
2. THE PLACE IS HIS CALL. He said it in this thread for this job: create at once. He did not: ask, wait, then create. Never guess it from the client or from an older job, because his client jobs sit in both places.
3. ONE MASTER, ONE SCRIPT. `new_project.py` in this folder copies `~/Desktop/MY TEMPLATE/Video` whole. Never build the tree by hand. Names stay exactly his, `***_CAVARLY` too.
4. A folder that exists is never copied over. Never delete or rename one, even an empty or wrong one: tell him.

## IS IT A NEW PROJECT?

| His message | Do |
|---|---|
| Asks for a project folder | Run the steps |
| Starts a creative job (client, film, design, slides) that has no map row and no folder | Run the steps, say in one line that it is a new project |
| A round, version, part or fix of a project that has a folder | Use that folder |
| A quick one-off with no project (one picture, a question, a test, a workflow ask) | No folder |
| A code job | `llllloc:project-code` section 7 |
| Not clear | Put "no folder" as a choice in the step 3 question |

## STEPS

```
- [ ] 1 Checked that no folder exists for this job
- [ ] 2 Name built
- [ ] 3 Place said by him or confirmed
- [ ] 4 Script run, MADE line read
- [ ] 5 Notes filled, map row added
- [ ] 6 Reply with the path
```

Script: `python3 -I "$HOME/Desktop/Claude/llllloc/2_Skills/Job skills/task-create-new-project-folder/new_project.py"`

1. `--find "<client and project words>"`, plus a look in `llllloc/3_Project maps/Project map_Creatives.md`. A folder that may be the same job: name it in the step 3 question. Drive not searched: say so.
2. Name: `<Client>_<Project>` in his exact words, no client: only the project. The script adds today's date. Plain letters (an accent breaks tools: write `e` for `é`). He gave no name: propose one in the step 3 question.
3. Ask once, in one options box (AskUserQuestion), with the full name it will get. Choices: `CREATIVE #1` (`/Volumes/CREATIVE #1`), `PERSONAL PROJECT/<kind>` (the kind that fits: AI, Motion design, Video, Design, 2D, 3D), or his own path. Skip the box when he said the place. A name he did not give is never a box of its own when he gave the place: propose it in one line and create.
4. `"<place>" "<Client_Project>"`. The script checks the copy against the master: names, files, purple tag.
   - `STOP`: fix the named cause, or tell him (drive not plugged in: he plugs it in). Then step 4 again.
   - `FAIL`: the half-made folder stays. Tell him, stop.
   - `OLD FILE IN MASTER`: the folder is fine. Offer in one line to update that file.
5. In `*_PROJECT FILES/*_CLAUDE/`: fill `PROJECT.md` (client, kind, start date, ACTIVE, full path). A brief he gave goes word for word to `1_Brief/BRIEF.md`, never an invented one. A job with history (a Slack channel, old versions, a handover): file it in STATE.md and FEEDBACK-LOG.md at once. Else leave both empty. Add the PATHS row to `Project map_Creatives.md`. Files he attached go in by `llllloc:task-files-organize`.
   Leave the `Name me` files and add no color tag: he does both himself.
6. Reply: the full path in a code block, the map row in one line, a `Filed:` line. Then carry on with the job he asked for, in that folder.

## EVERY APP (1 Dec 2026, his words: folder + space + file creation on every app, and understand a new app from the rules of the others)

Runs the first time a job needs a place in an app: a Figma file, a Magnific space, a RunningHub canvas, a Comfy workflow, a board anywhere. Only that app, only then, never all of them when a project starts.

THE PATTERN, three levels:

| Level | What | Name |
|---|---|---|
| 1 HOME | The biggest container that is his own | as it is |
| 2 JOB FOLDER | One per project, straight inside HOME | the Mac folder's exact name, `YYMMDD_Client_Project` |
| 3 WORK FILE | Spaces, canvases, files, side by side in the job folder | the project name, plus `_<Part>` when there are several |

1. LOOK FIRST. Map LINKS rows, then list the app itself, matching the client and project words, not the date. What he made by hand wins: his folder, his spelling, his layout, even with no date. Maybe the same job: ask.
2. ONE FOLDER PER PROJECT. Inside it, one work file per piece of work. New versions: that app's tool skill.
3. ROUTE: connector, then the app's official command line, then Ego Lite clicks, then he does it and pastes the link. Never sign in, open an account, pay, invite or share: sharing stays as the app sets it. Never rename, move or delete anything there. Signed out: he signs in.
4. ASK ONLY when HOME has a choice he did not make. Every app with one home: create at once and say it. Never in someone else's area.
5. CHECK by listing again: the file sits inside the job folder. It is loose or doubled: tell him, never delete or move it.
6. LINKS rows for the folder and the file the same turn. Downloads go to `1_VISUAL ASSET/From <App>/`.

Known apps: the row in `app-homes.md`, beside this file, then its section.

A NEW APP, no row yet:
1. Read its connector card and tool skill if there is one, and list what he already has in it. His own structure there is the answer.
2. Nothing there: map its containers to the three levels. Team, workspace, drive = HOME. Project, folder, collection, album = JOB FOLDER. Board, space, canvas, file, flow, deck = WORK FILE.
3. Fewer levels: the missing one goes into the name. No folders: files are `YYMMDD_Client_Project_<Part>`. Tags only: one tag with the Mac folder's name. More levels: use only these three.
4. A program that saves on the Mac: no cloud home, its file goes in the job's `*_PROJECT FILES/`.
5. Name limits of the app: plain letters first, then cut the `_<Part>`, never the date or the client.
6. Say in one line which container took which level, create it, check it, then `app-homes.md` ADD A ROW.

## KEEPING IT UP TO DATE

- He changes the folder shape in `MY TEMPLATE/Video`: nothing to edit here, the next copy has it. His master is the only one ever edited.
- The brain copy `llllloc/7_Templates/MASTER PROJECT FOLDER/Video.zip` (1 Dec 2026, his yes) is in the Drive backup and is used when a Mac has no master. Every new project refreshes it, `--refresh` does it at once. `WARN`: tell him.
- A new rule from him for this job is written into this file, dated.
- After an edit of the script: `new_project.py --self-test`. Tests for the skill: `TESTS.md`. History: `NOTES.md`.
