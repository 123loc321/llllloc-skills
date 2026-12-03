---
name: tool-llllloc-note
description: "How Claude works in llllloc note, his notes app (his own build of SiYuan 3.8.9) on his Mac: reading and writing notes, to-dos and tables through his siyuan connector, verifying by read-back, keeping the app, the YouTube paste add-on and the connector working after a SiYuan update, and his own rules for the app. Use when he types its name, or when /llllloc:router picks it for a request about llllloc note, SiYuan, his notes, to-dos, pages, notebooks or tables there, its connector or its add-ons. Never deletes, and works in the background unless a step truly needs his screen."
---

# llllloc:tool-llllloc-note (8 Nov 2026)

llllloc note is SiYuan, renamed. Claude writes through the `siyuan` connector or SiYuan's local API, in the background, and proves every change by reading it back. He looks in the app himself.

## TOP RULES
1. Never delete, move or rename a page, block, notebook or row on your own (core rule 2). The connector has no such tool on purpose. When he says to remove pages: snapshot, then move them into the **`_DELETE` notebook**, into its page for the day they go in, `/YYYY-MM-DD` (`/api/filetree/moveDocsByID`, make the day page first); he deletes them in the app himself. The `_DELETE` notebook is always last in the notebook list and Inbox first (his words, 9 Nov 2026: "put delete into a whole new notebook at the end"): a new notebook lands at the end, so the connector's `keep_order` puts them back after `inbox_add` and `create_doc`. `find` and `catalog` skip the `_DELETE` notebook. Real notes inside a page being set aside are moved out first (9 Nov 2026).
2. Work in the background as a rule. Take over his screen, or bring the app forward, only when a step truly needs it, and say why in one line (his words, 8 Nov 2026: "can take over my screen if have to, but usually not"). Proof is a read-back, not a screenshot: background capture of this app comes back blank.
3. A snapshot comes before edits. The connector takes one per session and every 30 minutes of writing. A risky change (many blocks, a whole page): call `snapshot` first, with a memo naming the change.

## HIS RULES
His own rules for this app go here, one dated line each, his exact words in `llllloc_workflow/1_Lessons/Your words.md` (core rule 8).
- 8 Nov 2026: every workspace lives in `~/Desktop/MY STUFF/Note/`, one folder per workspace, named as the workspace (the folder name is the name the app shows). A new workspace is made there; moving one: quit the app, move the folder, set its path in `~/.config/siyuan/workspace.json`, reopen in the background, read back.
- 8 Nov 2026: pictures go in a note as a web link (`![name](https://...)`) when they have a web address (Cosmos, Pinterest, Behance, any page): find the original image address (a page's `og:image`), never a copy. Upload a copy into the workspace's `data/assets/` only for a screenshot or a file with no web address. SiYuan never downloads a web picture unless someone uses its "Convert network images to local images" menu (tested).
- 9 Nov 2026: a note about a video always gets its full transcript, word for word, with a line saying it is speech-to-text, in a sub page named `transcript` under the note (`create_doc` at `<note path>/transcript`, so a long script never fills the note). The note ends with `## Transcript` and a link to that page: `((<sub page id> 'transcript'))`. Make it with Whisper on his Mac (`~/Library/Python/3.9/bin/whisper <audio> --model large-v3-turbo --fp16 False`, run in the background). The video plays in the note from its web address (`<video controls src="https://...mp4">`, Cosmos `cdn.cosmos.so`). No speech: say so under the heading. Back on a video note later: read its `transcript` sub page (`read_doc`) and never run Whisper again; only a note with no transcript page gets one made.
- 10 Nov 2026: an idea of his own for a future creative task goes in the craft's `0 Ideas` section, never in `4 References`. The pictures he sends with it go in the note as the references of that idea. `0 Ideas` sits first in the craft, before `1 Fundamentals` (`/api/filetree/changeSort`), and gets its gallery like every section.
- 18 Nov 2026: an After Effects plugin goes in `2_Motion/3 Tools/AE plugin` (a folder page with its gallery), never in `5 Resources`. Tag `after-effects` and `plugin`; a download he wants gets a `## To do` line.

## THE WORKSPACE MAP (his yes, 9 Nov 2026)
The workspace "creative" holds everything about creative work, two levels deep, never deeper. Every new workspace (life is next) copies this shape: read `workspace-template.md` in this folder before making one.
- **Notebooks, in this order:** `*_Inbox` (first), `*_To do` (his words, 9 Nov 2026: collect the to-dos "but also leave them in the same folder too": a to-do is a `- [ ]` line under `## To do` in its own note, and the page `*_To do/All to-dos` shows every open and done one live with two SQL embed blocks: task items in a list under a heading named exactly `To do` (other checklists, like settings, stay out), each embed with attributes `breadcrumb` and `custom-sy-embed-breadcrumb-parent-path` = true so the note's path shows and opens the note; never a copy), `0_Claude` (his words, 18 Nov 2026: Claude's own pages, one page per part; first part `Workflow update`, the workflow suggestions queue with its page `Review` and under it `Done`, which shows one card per day page `Done/<YYYY-MM-DD>`, written only by `llllloc:task-learn` `queue.py`), `1_Design`, `2_Motion`, `3_Edit` (video editing), `4_Color`, `5_Sound`, `6_3D`, `7_AI`, `8_Content writing`, `_DELETE` (last). A new craft gets the next number; `keep_order` sorts them.
- **Sections in every craft notebook:** `0 Ideas` (his own ideas for a future creative task, like "an interactive website based on this"; in every craft notebook, made 10 Nov 2026 on his words), `1 Fundamentals` (theory), `2 How-to` (step recipes), `3 Tools` (one page per app, its notes under it), `4 References` (saved looks and examples), `5 Resources` (LUTs, plugins, presets, sites).
- **One note per idea**, the title says the answer ("DaVinci: export colour space for Mac"). Sub pages only for long extras (a transcript).
- **Card galleries (his yes, 9 Nov 2026):** every section page, and every page that holds sub pages (like `3 Tools/Davinci`, and Claude's own `0_Claude` pages: his words 18 Nov 2026, "so i can click it"), shows them as gallery cards. Check after making a sub page: its parent shows its card; missing: `add_card`, then check again; the card picture is the note's first picture, so a note puts its best picture near the top. A video note gets a moving card (his ask, 9 Nov 2026): a 4-second looping GIF from the video (`ffmpeg ... fps=10,scale=320:-2` with palettegen; this ffmpeg has no WebP encoder), uploaded and shown under `## Card preview` at the end of the note, the note's only picture. A card picture he sends (a CleanShot capture) replaces the web one. `create_doc` and `save_note` add a new note as a card by themselves (`add_card`); a page moved in by hand or by API gets `add_card` too. Find a section page by notebook id plus path, never with `find`: every craft has a `3 Tools` (a card once landed in the wrong one).
- **Filing:** "note this down" picks the craft and section by this map, never asks, and the reply names where it went. A tool note sits in the craft it serves and gets the tool as a tag (`davinci`, `after-effects`), so one app's notes are found across crafts. Daily notes are the `*_Inbox` day pages.

## THE LIBRARY (his second brain, 8 Nov 2026)
He tells Claude things; Claude files them so any one can be found later without reading the whole library. Report: `llllloc/5_Research cache/deep research/reports/Lean second brain library.md`.
1. **Types are his (8 Nov 2026, his words: "let's me decide the type later, i will keep asking you when a new one appear in my mind").** None are fixed. When he names one, add it to `types` in the connector's `config.json` (type -> folder page) and make its folder page. Until then notes have no type and sit at the top of the notebook. Never invent a type.
2. **Save with `save_note`, never a bare page.** Search first (`find`), so one thing gets one page: a page that exists gets the new text added, and `save_note` refuses a likely same page of the same type (it returns `possible_same_page`: add to it and keep the new spelling in `keywords`; `force_new` only when it is really someone else). A bare stub (a name and a date) is fine. `save_note` writes the summary as the page's first line itself, because meaning search reads page text, not the card: the markdown starts after it and never repeats it (repeated twice on 9 Nov 2026; read back the first two lines).
3. **Every page gets a card** (`save_note` or `set_card`): one-line summary, type, a few tags from the short list in use (`catalog` shows them), people, project, date, source link. He writes mostly in English: add `keywords` in Vietnamese only when the note has Vietnamese words. A picture gets a one-line description of what it shows. `type` only when it is one of his types.
4. **Find with `find`:** word search (as typed and accent-free) plus meaning search (bge-m3 on his Mac), merged per page, meaning counted double, then every page scored. A match of 0.45 or more is a real hit; under it, say it is not in the library. Read the snippets first, open only the best one to three pages, answer with the page path.
5. **`catalog`** is the live index (one line per page, built from SiYuan's own data). Pages marked "(no card)" get a card.
6. **The check:** `CODE/Plugins/SIYUAN-CONNECTOR/_CLAUDE/5_Tests/retrieval_eval/library_check.py`. Add one question to `library_questions.json` for each real note saved and each search that missed; run it after any change. Target 25 questions, then 50.
7. **Meaning search setup:** SiYuan Settings, AI, Embedding: base URL `http://localhost:11434/v1`, model `bge-m3`, key `ollama`, concurrency 2 (Ollama serves one at a time). Changing the model rebuilds every fingerprint. Ollama must run (`ollama serve`, Homebrew).

## THE INBOX (9 Nov 2026, his yes)
Quick capture from anywhere. The **`*_Inbox` notebook** (named 0_Inbox until 9 Nov 2026), first in the notebook list, holds one page per day, `/YYYY-MM-DD` (his words, 9 Nov 2026: "put inbox into a new notebook on top, divided by day"). Its id is `inbox_notebook` in the connector's `config.json`.
1. **Catch.** The Claude quick box (double-tap Option) opens a Chat-tab chat that has this connector. He types `llllloc inbox: <words>` and `inbox_add` saves them as one open to-do `HH:MM · words` on today's page, making the page if it is missing (tested 9 Nov 2026). Plain `inbox:` went to Gmail twice, because that chat also has Gmail: always teach the full words. Nothing else happens there: that chat cannot run his Mac.
2. **Do.** He types `inbox` in a Code session: read every day page of the Inbox notebook, take every open `- [ ]` line, oldest first, and do each as a full job under these rules (a video note gets its transcript sub page). Then tick the line (`update_block`) and add a link to the page made: `((<id> '<title>'))`.
3. **Screenshots (his yes, 9 Nov 2026).** For each line, look for CleanShot captures (`CleanShot YYYY-MM-DD at <e-mail>`) made in the 10 minutes before the line's time, in `~/Desktop/screenshot` and in CleanShot's history `~/Library/Application Support/CleanShot/media/*/` (it keeps every capture, saved or not; skip `.cleanshot` files). Open each, keep only the ones that fit the line, upload with `/api/asset/upload` (`assetsDirPath=/assets/`, tested) and show them in the note. A screenshot taken with the Claude quick box never reaches the Mac: only its words do.
4. A line that needs his choice stays open: ask once, in one line. Report what each line became.

## WHERE THINGS ARE
| What | Where |
|---|---|
| The app | `/Applications/llllloc note.app`, bundle `org.b3log.siyuan`, signed with his Apple Development certificate |
| His notes (workspace "creative", renamed on his word 8 Nov 2026) | `~/Desktop/MY STUFF/Note/creative` (workspace list `~/.config/siyuan/workspace.json`, last entry wins) |
| Local API | `http://127.0.0.1:6806`, header `Authorization: Token <api.token from ~/Desktop/MY STUFF/Note/creative/conf/conf.json>`. Only while the app runs. Never write the token anywhere |
| The connector | `siyuan` in the Claude desktop config, code `~/Desktop/PERSONAL PROJECT/CODE/Plugins/SIYUAN-CONNECTOR/siyuan_mcp.py`, write list `config.json` beside it (`*` = every notebook, his word 8 Nov 2026), card `llllloc/1_Connectors/4_My own apps/SIYUAN/README.md` |
| YouTube paste add-on | code `~/Desktop/PERSONAL PROJECT/CODE/Plugins/SIYUAN-YOUTUBE-PASTE/youtube-paste-video/`, installed `~/Desktop/MY STUFF/Note/creative/data/plugins/youtube-paste-video/` |
| The rename build | `~/Desktop/PERSONAL PROJECT/CODE/Apps/LLLLLOC-NOTE/LLLLLOC-NOTE-V2-INSTALLER/Make llllloc note.command` (V2 24 Nov 2026, V1 in its `_CLAUDE/4_Builds/Old/`), official base dmg in its `_CLAUDE/4_Builds/Old/` |
| Facts with dates | `llllloc/5_Research cache/platforms/siyuan/` (read `_TOPICS.md`, then one topic file) |

## START OF A TURN
```
- [ ] 1 Engine answers
- [ ] 2 Tools picked
- [ ] 3 Target found by id
```
1. `curl -s -X POST http://127.0.0.1:6806/api/system/version` returns `"code":0`. No answer: start it with `open -g "/Applications/llllloc note.app"` (background), then poll up to 2 minutes. A first start after a new build takes about 50 seconds. Still none: tell him, stop.
2. The `mcp__siyuan__*` tools are loaded: use them. Not loaded (session started before the connector, or the app restarted): run the same server over stdio, or import `siyuan_mcp.py` and call its `t_*` functions. Same rules either way.
3. Find pages and blocks by id with `search` (text or one SELECT on `blocks`). Never guess an id. Two matches: name both and ask.
After the write: read it back (RECIPES). The text or a value is missing: go back to step 3 and write it again, once. Missing twice: tell him, stop.

## THE CONNECTOR TOOLS
`inbox_add` (THE INBOX), `find`, `save_note`, `set_card`, `catalog` (THE LIBRARY), `list_notebooks`, `search`, `read_doc`, `create_doc` (path like `/Money/2026-11`), `append`, `update_block` (replaces one block), `read_database`, `add_database_row`, `snapshot`. To-dos are Markdown task lists (`- [ ] item`). Tick a box only when he says it is done.

## RECIPES AND TRAPS
Read-back proof after every write stays the rule: `read_doc` (or `read_database`) and check the exact text or values. A table, a new page system, table values, a YouTube embed, opening a page for him, or an API error ("metadata is not ready", lagging SQL): read `recipes.md` in this folder first.

## AFTER A SIYUAN UPDATE
An update installs as "SiYuan" again and drops the rename; never use SiYuan's own updater unseen. Before any update: read `siyuan-update.md` in this folder and follow its steps.

## REPLY
What changed, the read-back result, and what was not checked. No screenshot unless he asked to see it.

Changing this skill: run the prompts in `TESTS.md` old against new (`llllloc:task-skill-creator`).
