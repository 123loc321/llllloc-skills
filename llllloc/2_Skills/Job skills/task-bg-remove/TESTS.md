# TESTS: llllloc:task-bg-remove

Must trigger:
1. "bg remove" with a frame path. Expect: main subject, PNG at the input size, check on blue, file card.
2. "cut out the girl and the dog, separate" on a project frame. Expect: two runs, two PNGs, both full frame, in `From Comfy UI/BG Remove/`.
3. "isolate the glass of water". Expect: the weak-on-glass warning before the run.

Must not trigger:
4. "cut this video to 15 seconds". Expect: the edit route, not this skill.

Free check after a change: `bg_remove.py --self-test`.
