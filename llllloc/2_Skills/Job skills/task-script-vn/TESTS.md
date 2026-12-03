# Tests: llllloc:task-script-vn

### A Vietnamese TikTok for the studio
Prompt: `viết kịch bản tiktok 45 giây giới thiệu dịch vụ motion của studio, giọng miền nam`
Should trigger: yes
First file Claude should open: voice.md, then creator-study.md (no VN sheet fits yet), then hooks.md
Done looks like: 2 Vietnamese creators studied and named, written natively, southern particles only, no tell left, timed in syllables

### A Vietnamese brand Reel
Prompt: `kịch bản reels 30 giây cho serum mới, khách duyệt claim "thấm trong 10 giây"`
Should trigger: yes
First file Claude should open: hooks.md
Done looks like: the claim word for word, a [NEED] for any missing proof, a CGI legal [NEED] if 3D shows the claim

### A long Vietnamese YouTube video
Prompt: `viết kịch bản youtube 10 phút kể chuyện studio làm phim cho a client`
Should trigger: yes
First file Claude should open: body.md LONG
Done looks like: 3 Vietnamese titles, a thumbnail idea, a first 30 s with no intro, chapters with a pull question each

### Learn from Vietnamese creators
Prompt: `học cách Giang Ơi và Schannel viết hook`
Should trigger: yes
First file Claude should open: creator-study.md, FULL mode
Done looks like: one sheet in llllloc/4_Lessons/Craft/Scripts/Creators/VN/, outliers named, no copied sentence over 15 words

### Should not trigger
Prompt: `write a 30s english reel script for the serum launch`
Should trigger: no (llllloc:task-script-en)
