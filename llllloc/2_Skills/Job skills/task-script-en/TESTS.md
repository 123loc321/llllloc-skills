# Tests: llllloc:task-script-en

### A short brand script in English
Prompt: `write a 30s reel script for a luxury serum launch, our 3D render of the drop`
Should trigger: yes, with llllloc:project-creatives when a job is named
First file Claude should open: hooks.md
Done looks like: 3 to 6 openings across 3 or more types, each 8 of 8, one script table with a visual on every line, [NEED] for any missing claim, a test card

### The auto creator study
Prompt: `write a 30s tiktok script for a specialty coffee shop opening`
Should trigger: yes
First file Claude should open: creator-study.md, because no EN sheet fits the coffee niche yet
Done looks like: 2 creators picked and named, a sheet in llllloc/4_Lessons/Craft/Scripts/Creators/EN/, then the script uses it

### A long YouTube video
Prompt: `script a 10 minute youtube breakdown of how we made the client spot`
Should trigger: yes
First file Claude should open: body.md LONG
Done looks like: 3 titles, a thumbnail idea, a first 30 s with no intro, chapters with a pull question each

### Learn from creators
Prompt: `learn how Kallaway and Jenny Hoyos write their hooks`
Should trigger: yes
First file Claude should open: creator-study.md
Done looks like: one sheet in llllloc/4_Lessons/Craft/Scripts/Creators/EN/, outliers named, no copied sentence over 15 words

### Should not trigger
Prompt: `write a Seedance prompt for shot 3 of the serum film`
Should trigger: no (llllloc:task-prompt)

### Should not trigger (Vietnamese)
Prompt: `viết kịch bản reels 30 giây cho shop giày`
Should trigger: no (llllloc:task-script-vn)
