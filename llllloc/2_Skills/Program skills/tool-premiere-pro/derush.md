# Derush (15 Nov 2026, his the studio words 2 Nov 2026 plus his Daisy One notes)

JOB: one derush sequence per asset group, so he can scrub every shot fast.

Rules:
1. One sequence per group (a folder, or an Atlas collection), named exactly like the group.
2. Every video goes in full length on V1, in bin order, one after the other with no gap. Audio stays on A1.
3. Label colors alternate 4 / 15 / 4 / 14, set on each project item before it is placed (a placed clip cannot be labeled).
4. Then scene edit detection: select all of V1, ApplyCuts, Medium, linked audio cut too.
5. Frame size follows the clips, not 16:9. All clips 3:4: a 3:4 sequence at the biggest clip's size. Every clip fills at 100%, or smaller clips are scaled up to fill. 25 fps.
6. All music goes in one sequence named Music, never one per folder. No scene detection on audio. Sound effects are not music.
7. Stills are left out.
8. Every derush sequence goes in the bin 0_SEQUENCE/DERUSH.
9. Never save, render or delete.

Recipe (MCP):
1. Clips SORT already brought in are used by their node ids. Never import a second copy.
2. create_sequence_from_preset with `HD 1080p 25 fps.sqpreset`, then set_sequence_resolution to the clips' size.
3. overwrite_clip the first clip at 0, then add_to_timeline_batch (32 per call). Start of each clip = running sum of floor(duration x 25) / 25. Why: Premiere floors a 24 fps clip's end on a 25 fps sequence, so ceil leaves a 1 frame gap.
4. A smaller clip gets Scale = max(seq width / clip width, seq height / clip height) x 100, by set_clip_properties_batch (16 per call) after scene detection, on every cut piece.
5. Check: clip count per sequence matches the group, one export_frame fills edge to edge, and the DERUSH bin lists every sequence.

Trap: a file converted in place after import (VP9 to H.264) stays audio only in Premiere. refresh_media does not fix it. Ask him before importing it again.
