---
name: tool-runninghub
description: "How RunningHub (rhTV) is driven on every job: its rhTV-ai connector or, when the connector is down, its web app Runow in Ego Lite. Runs when the user types its name or when /llllloc:router picks it for one request: a video or image job on RunningHub, a Seedance 2.5 first and last frame or reference video there, uploading frames, setting a RunningHub run up, downloading its results. Owns the sign-in check, the auto-run rule for 480p drafts (higher resolutions on his word), the credit line, the upload order and @Image tags, the settings, the download folder and naming. The prompt text belongs to llllloc:task-prompt. Image boards stay on Magnific (llllloc:tool-magnific)."
---

# llllloc:tool-runninghub (V1, 17 Nov 2026)

His words, 17 Nov 2026: "actually running hub just have mcp so please set it up ... And create new skill for this, similar to magnific ai". This skill owns HOW RunningHub runs. `llllloc:task-prompt` owns the prompt text, the name and the version. Write the prompt there, set it up here.

## RULE 1 — DRAFTS RUN AT ONCE, FINALS ON HIS WORD (18 Nov 2026)

His words, 18 Nov 2026: "from now on please update the workflow so you dont wait for my confimation to run the gen, just auto run it without wiating for me". Build everything (frames uploaded, prompt in, settings set), read it back, then RUN the 480p draft (`draft: true`) in the same turn, unasked, and report the result with the credit line (RULE 4). Why: waiting for his yes on every draft cost a round trip each time on the TAL inter video. A higher resolution (720p, 1080p, native1080p, 2k, 4k) runs only on his word: he often runs the final himself (18 Nov 2026). Image boards and style frames stay on Magnific (`llllloc:tool-magnific` RULE 1).

NEW FRAME FIRST, THEN HIS REVIEW (23 Nov 2026, his words: "next time let me review first before gen video"). A frame made to feed a video (a start, end or later-moment frame, any image node wired into a video node) runs and is checked at 100 percent (every hand and finger, every cable or strap end to end, every face seam after a patch, all four edges for cut-off heads, hands or feet; a fault is fixed before he sees it), then the turn STOPS: show him the frame with its path and wait for his ok before the video that uses it runs. Why: the TAL IV-08 later-moment frame had a broken hand, and two videos were built on it before he saw it. A video from frames he already approved still auto-runs at 480p.

ONE TAKE PER PROMPT (23 Nov 2026, his words: "next time just run 1 take prompt only ... just 1 please"). Every prompt runs once: one node, one run, image or video. A second take of the same prompt only on his word. Why: on TAL IV-08 two takes per prompt doubled the spend and the review.

## RULE 2 — THE ROUTE: CONNECTOR FIRST, WEB APP SECOND

1. The connector `rhTV-ai` (claude.ai, Customize, Connectors, custom connector, URL `https://www.runninghub.ai/canvas-api/v1/mcp`, OAuth). Its tools show in the session as `mcp__<id>__<tool>`. Read each tool's schema before the first call. Never guess a tool, a model name or a field.
2. Not connected, or "Authorization required": stop and say it in one line. The sign-in is his: Customize, Connectors, rhTV-ai, Connect. Never type his password.
3. The connector cannot do the step: the web app Runow (`https://www.runninghub.ai/runow/home?mode=video`) in Ego Lite (`ego-browser`, run `ego-browser skill` first). Set up, then press Generate for a 480p draft (RULE 1). The first visit shows a "Welcome to Runow" survey with no skip: it asks his work, so it is his to answer (`task.handOff()`, one line to him).
4. Say which RunningHub account is signed in (17 Nov 2026 the Ego Lite login was "Tandem"). He confirms it before credits are spent.

## RULE 3 — FRAMES, TAGS AND SETTINGS

- Frames come from his Mac, from the job's own folders. A first and last frame pair shares one framing (crop to match, or build one from the other), or the clip ghosts mid-way (`llllloc/4_Lessons/Prompts/Seedance/first-last-frame-video.md`).
- Upload in tag order. RunningHub tags are `@Image 1`, `@Image 2`, `@Video 1`, `@Audio 1` by upload order (`llllloc:task-prompt` tags table). The reply names the order in one line: `@Image 1` = which file.
- The size follows the film (Daisy One: 3:4). Audio off unless he asks: sound is done in Premiere, and audio on can get a clip refused.
- Say every setting in the report: model, mode, length, ratio, resolution, audio.

## RULE 4 — CREDITS

Read the balance before a run and after it. The report line: `<model> <mode> <length> <resolution>, <n> credits, balance <before> to <after>`. "Not enough credits" or a limit: stop, do not retry, say it in one line.

## RULE 5 — DOWNLOADS

A finished run goes straight to the job: `<project>/1_VISUAL ASSET/From RunningHub/<Shot>/`, named after the prompt name (`SF-01_Turn-To-Light_SEEDANCE25_v1.mp4`). A new version moves the older file of that shot into `_Old versions/`. Check with `ls`. One line per kept result goes to the job's `*_CLAUDE/5_Prompts/GENERATION-LOG.md`: model, prompt file, settings, job id, credits, file.

THE APPROVED TAKE = THE GREEN TAG (26 Nov 2026, his words: "next time please find the i approved by the green tag here"). He marks the take he approves with the green 场景 (scene) tag on its card. Two cards can share one name (his own native1080p run copies the prompt and the name), and the connector shows no tags. So "the one I approved", "download the approved" or picking a take for the edit: open the canvas in Ego Lite, find each 场景 label and read the `data-id` of its card (the node id), then download that node's output. No green tag on the shot: ask him which card. Why: on 26 Nov 2026 the 480p draft v18 was downloaded and put toward the edit, while his approved v18 was his own native1080p card with the green tag.

## RULE 6 — THE BOARD LOOKS LIKE THIS (18 Nov 2026, his screenshots)

His words: "for asset group: pink color / For generation group: grey color / And please strech the group so it fit the gen video ratio", and of title notes: "remove and put the name to the group name". Why: one look across boards, readable at a glance.
1. One folder per job in his RunningHub projects, the canvas inside it. Making both, and their names: `llllloc:task-create-new-project-folder` `app-homes.md` RUNNINGHUB.
2. One band per scene, top to bottom in edit order. Left: the ASSET group (frames, sheets, voices), PINK `#F9E1DB`, named after the scene (`01 · EN GIRL`). No separate title text nodes. Every asset group's right edge on one vertical line.
3. Right of it, 200 px gap: one GENERATION group per version or batch (`01 EN v2`, `04 TN Batch 2`), GREY `#E8E7E4`, left to right in version order. A new version gets a new grey group right of the last one; old ones stay.
4. Every video node is set to its video's shape before it runs (`canvas_node_update` properties width/height, 9:16 = 360 x 641), so its group already fits the clip.
5. The connector takes only 6-digit hex colours, drawn solid (the app's own swatches are tints): the two hexes above match them on the board.
6. One session runs a canvas's nodes. Side sessions build and post-process only (18 Nov 2026: two sessions ran the same nodes, NL and a TN cutaway were paid twice). Send `canvas_node_run` one at a time: parallel calls get `RATE_LIMITED`; resend with the same `runRequestId`, never a new one.

## THE ORDER

1. The prompt, in `llllloc:task-prompt` (video: SEEDANCE files there).
2. Connector check (RULE 2). Account named.
3. Upload the frames in tag order, read back that each one landed.
4. Prompt and settings in. Read them back.
5. Run the 480p draft at once (RULE 1): run it, poll it, download it (RULE 5), log it.
6. Report: what is set, the tag order, the settings, the credit line, the result. A higher resolution waits for his word.

## THE CONNECTOR, SEEN 17 NOV 2026

- Tools are `canvas_*`. A job lives on one canvas: `canvas_list` (personal root), else `canvas_create` (UUIDv7 `operationId`, `billingScope: {type: personal}`), then `canvas_project_use` with its id. Every later call takes the returned `contextId`. One canvas per project or film, inside the job's folder (RULE 6), named after the project folder or film (Daisy One: `261115_Daisy One_Eclipse`, id 2122732876301971457). The map row holds the id.
- Models: `canvas_model_search` (query, type), then `canvas_model_get` on the exact `modelCode` for its params. Seedance 2.5 first and last frame = `start-end-video-seedance-2.5-global-token` (480p to 4k, 4 to 30 s, `generateAudio` default ON: set false). Other Seedance 2.5 buckets: `start-video-`, `multimodal-video-` (references), `video-edit-`, `video-extend-`, plus `-flash-` versions and `video-draft-bytedance-seedance-2.5-global-token`.
- Upload = a browser page. `canvas_media_upload` (name, type image, position) returns a `rhtv.runninghub.ai/project/plugin/transfer?transfer=...` page. Open it in Ego Lite, `setInputFiles` the Mac file, click "Upload file", wait for ATTACHED, then `canvas_media_status` shows the image node. Name the upload in the RULE 3 tag order (`DSY-FF-01_...` first frame, `DSY-LF-01_...` last frame).
- The video node: `canvas_node_create` with a UUIDv7 `commandId`, `node.type: video`, `generator.model` = the modelCode, `generator.params` (prompt, resolution, duration as text, generateAudio, draft), `inputs.add` = the frame nodes by name, FIRST FRAME FIRST. Read back with `canvas_node_get` (`include: inputs`): the first edge comes from the first frame node.
- Price: `canvas_node_estimate` gives no number for Seedance 2.5 (ACTUAL_USAGE, billed after). Say so in the report.
- These OPENAPI runs bill his RunningHub ACCOUNT BALANCE, not the Runow page credits (his words 17 Nov 2026; the page stayed at 988.72 after a paid run). Error `605, Your balance is insufficient` means that balance: report it word for word, the top-up is his, run again only on his word (17 Nov 2026: two 605 fails, the third run on his "try again" worked).
- Running is `canvas_node_run` or `canvas_run`, as RULE 1 says (480p drafts at once). Then `canvas_results`, `canvas_media_download` to the RULE 5 folder.

## FILES

| File | When |
|---|---|
| `llllloc/4_Lessons/Programs/RunningHub/` | Before the first node: list it, read only the file that matches the job (29 Nov 2026) |
| `TESTS.md` | Test prompts, read on a change to this skill |
| `NOTES.md` | One line per change |
