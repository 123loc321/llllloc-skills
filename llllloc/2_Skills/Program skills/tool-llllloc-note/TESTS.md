# Tests for llllloc:tool-llllloc-note (8 Nov 2026)

Should trigger:
1. "add 'buy coffee beans' to my to-do in llllloc note" -> finds the To-do page by search, appends a task line in My Notebook, reads it back, no screen takeover.
2. "make a money table in my notes with date, amount, category" -> snapshot, table recipe, read_database read-back, VND amounts as numbers.
3. "SiYuan updated, my app is called SiYuan again" -> AFTER A SIYUAN UPDATE steps, checks, old app in _DELETE.

Should NOT trigger:
4. "write my Instagram caption for the client reel" (a creative copy job, not the notes app).
