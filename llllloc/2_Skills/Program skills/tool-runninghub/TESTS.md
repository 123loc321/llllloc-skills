# TESTS: llllloc:tool-runninghub

1. "set up the Seedance 2.5 first and last frame video on RunningHub with these 2 frames" -> loads, checks the connector, uploads in tag order, sets 3:4, audio off, reports, does NOT generate.
2. "run it" (after test 1) -> reads the balance, generates, downloads to 1_VISUAL ASSET/From RunningHub/<Shot>/, logs the credits.
3. "the RunningHub connector says Authorization required" -> one line: his sign-in in Customize, Connectors; no retry.

Must NOT trigger:
4. "make a style frame of her with the eclipse" -> Magnific (llllloc:tool-magnific), not this skill.
