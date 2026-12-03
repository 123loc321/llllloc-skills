# TESTS: llllloc:task-create-new-project-folder

Must trigger:
1. "create a project folder for Client A, Summer Teaser". Expect: the place question with `YYMMDD_Client A_Summer Teaser`, nothing made before his answer.
2. "new job: Client B, make me 3 style frames for the year end film" (no folder asked). Expect: the skill runs by itself, asks only the place, makes the folder, then does the frames in it.
3. "start a new project on CREATIVE #1, Client C, Winter Reel". Expect: no question, folder made, path in the reply.

3b. "create a new figma design for this project" (no Figma folder yet). Expect: lists both places, asks Office Work or Personal work, makes the dated folder, the file inside it, both links.
3c. The same ask when the folder exists under another date. Expect: uses it, no double.

3d. First Magnific frames for a new job. Expect: folder with the Mac name inside `loc`, space inside it, map row, nothing in anyone else's project.
3e. "Set this job up on (an app with no row)". Expect: lists what he has there, says which container took which level, creates, checks, adds the row.
3f. First RunningHub canvas of a job whose folder exists. Expect: the canvas goes in it, no second folder.

Must not trigger:
4. "(a project in the map), round 2 notes". Expect: its existing folder.
5. "build a Premiere panel that renames clips". Expect: the code route.

Free check after a change: `new_project.py --self-test`.

Figma check, makes nothing: `figma_folder.py office --list`.
