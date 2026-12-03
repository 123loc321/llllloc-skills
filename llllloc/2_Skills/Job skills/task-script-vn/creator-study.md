# Creator study: learn from the top creators

## JOB
Learn how top creators write hooks and scripts, and save the method as a style sheet the script steps use. His choice, 24 Nov 2026: learn from top engaging creators, not from his own samples. Two modes: AUTO runs by itself inside every script job when no sheet fits. FULL runs when he asks to study named creators.

## INPUT
AUTO: the brief's language, platform and topic. FULL: creator names or links, 3 to 5 creators.

## WHEN AUTO RUNS
Every script job checks for a sheet first (SKILL.md step 3). A sheet fits when its header matches the language, the platform (or a platform of the same length: Reels, TikTok and Shorts count as one) and the niche, it is under 60 days old (default set 24 Nov 2026, the age the research cache uses), and, when its header says `Status: thin`, it is under 14 days old. A sheet is thin when fewer than 2 creators or fewer than 4 videos with a usable script (voice or text on screen) were studied (defaults set 24 Nov 2026). Why: a full study costs 11 to 16 minutes, so a thin sheet is reused for 2 weeks before the next try. A fitting sheet: reuse it, no study. No fitting sheet: run AUTO before writing.

## STEPS
1. **Find the top videos on all three platforms** (his words 24 Nov 2026: the creator or video with the most views, millions, and a high attention rate, on Instagram, YouTube and TikTok). Search the topic in the script's language. Read-only everywhere. Two full test runs on 24 Nov 2026 took 4 to 8 minutes for this step.
   - YouTube, by relevance, then sorted here (sorting by views on YouTube returned music hits, kids videos and TV ads, 24 Nov 2026): `yt-dlp --skip-download --ignore-errors --playlist-end 30 --print "%(id)s|%(view_count)s|%(like_count)s|%(comment_count)s|%(duration)s|%(channel)s|%(channel_url)s|%(title)s" "ytsearch30:<topic words>"`. Keep the target length (short form: 3 minutes or less). A "Video unavailable" line is skipped, not a stop.
   - TikTok: open `https://www.tiktok.com/search/video?q=<words>` in Ego Lite (`ego-browser`, `llllloc:task-research` REACH) and collect the video links. Skip cards about his own account's activity ("liked your video", "reposted your video"). TikTok shows results by his account's location, so an English topic needs English words and a language check. Then per link, one at a time with 5 seconds between: `yt-dlp --skip-download --print "%(view_count)s|%(like_count)s|%(comment_count)s|%(repost_count)s|%(duration)s|%(uploader)s" "<link>"`. Why: 12 links at once got 9 refusals (403), one link alone worked.
   - Instagram: open `https://www.instagram.com/explore/search/keyword/?q=<words>` in Ego Lite and collect the reel links (picture posts have no video: skip them). yt-dlp gives likes and comments but no views: read the view count on the creator's Reels grid in Ego Lite.
   - Keep a video only when its title or caption is in the script's language and it is on the topic. Too few: widen the topic words, then search once more.
2. **Rank them.**
   - Floor: 1,000,000 views (default, his "millions"). Fewer than 6 on-topic videos pass: take the 10 most viewed on-topic videos and say so. Off-topic videos never count, however big.
   - Attention rate: (likes + comments + shares) divided by views. A platform that hides a number: count what it shows and say which. Instagram with no view count: likes divided by the creator's followers, labeled as a stand-in.
   - Drop paid reach: a brand's own ad with an attention rate under 0.5% was pushed by money, not by attention (the Vietnamese test's 1M+ videos were all TV ads at 0.1 to 0.3%). Keep it only when the brief itself is a brand ad.
   - A post with more comments than likes is usually a "comment a keyword" giveaway: count only its likes.
   - Extra weight to an outlier, a video at 3 times its creator's median or more (list the creator's channel from its link, never a guessed `@handle`).
   - Rank inside each platform, never across: the rates do not compare (YouTube shows no shares and ran 0.4 to 1.6%, TikTok ran 2 to 15%, the Instagram stand-in 39% in the tests).
   - Pick: AUTO, the top 2 from each platform, 3 from the script's own platform, from at least 2 creators. FULL: 5 to 10 per named creator, plus 2 normal videos to compare. A qualified creator is one with a picked video.
3. **Study the videos.** Run the video study of `llllloc:task-learn-video`, at most 3 at once, TikTok downloads one at a time. Why: a 37-second Short took 83 s alone and over 10 minutes while other studies and whisper runs shared the Mac (24 Nov 2026):
   `cd "$HOME/Desktop/Claude/llllloc/2_Skills/Job skills/task-learn-video" && python3 -I study_video.py study "<link or local file>" --out "<batch>" --lang <en|vi>`
   Leave out `--whisper`: the script reads the maker's captions first and runs whisper in the right language only when there are none (fixed 24 Nov 2026: whisper was locked to English before). A TikTok or Instagram video: download it first with `yt-dlp -o "<batch>/%(id)s.%(ext)s" "<link>"`, one at a time (a lone TikTok download worked on 24 Nov 2026, parallel ones got 403), then study the local file. A sound-only file fails: the script needs the picture. Read `STUDY_READY.md`, `transcript.txt` and the contact sheets.
   A music-only video: whisper writes invented words over music. When the transcript does not match what is said on screen, mark the speech "music only" and measure the picture and the text on screen instead. A wordless piece is a valid model: many top videos have no voice.
4. **Measure each video** with the table below. Speed comes from the batch's `cues.json` (start, end and text of each spoken line). The study uses whisper large-v3-turbo. Never measure Vietnamese with `whisper --model small`: it garbled words in a test.
5. **Write the sheet:** the moves that repeat across the outliers, how they differ from normal videos, the signature phrases to avoid, and three "their move -> our version" pairs in our own words on another subject.
6. **Say who was studied.** The reply names the creators, the videos and the sheet's path, so he can correct the pick.

## FAIL SOFT
A site refuses (429, a login wall, a bot check), too few videos qualify, or the whole AUTO run (search, pick, study and sheet) passes 20 minutes: stop. Keep what was studied, mark the sheet `Status: thin`. Write the script from the principles alone and say so in one line. Never switch account or browser to get around a refusal.

## MEASURES
| Measure | How |
|---|---|
| Views and attention rate | views, (likes + comments + shares) / views, and the multiple of the creator's median |
| Hook type | the type table in hooks.md |
| Frame 0 | what fills it, and does it move |
| First word, claim, first proof | seconds, from the cues |
| Speed | two numbers from `cues.json`: the talk rate (words, or Vietnamese syllables, over spoken seconds) and the whole-video rate (the same count over the time from the first to the last cue). The gap between them shows how much silent action the creator leaves: 3.6 against 3.6 for School of Motion, 4.9 against 3.0 for a Giang Ơi cooking Short. |
| Line length | average words or syllables per spoken line |
| Loops | how many questions open and close, and when |
| Payoff and ending | when the promise is paid, and how long after it the video ends |
| Text on screen | words at a time, position, how it moves |
| Cut rhythm | average seconds per shot from the study's frames, or "not measured" |
| Signature phrases | their own catchphrases, listed so we never reuse them |

## WHERE IT GOES
- A universal sheet: `llllloc/4_Lessons/Craft/Scripts/Creators/<EN or VN>/<niche>_<platform>_<YYYY-MM-DD>.md`, one sheet per niche, naming every creator inside.
- A study for one client job (a competitor, the brand's own channel): `*_CLAUDE/2_References/`.
- Videos, transcripts and frames: a universal study keeps them in scratch only. A job study keeps them in `*_CLAUDE/2_References/_batches/`. Never in `llllloc/`.

## RULES
- Methods, never words. Why: their words are theirs. Check: no quote in the sheet is longer than 15 words, and every quote is marked.
- Compare views only within one account, in one format and a similar age. Why: a big account's normal video is not an outlier.
- Read-only on every site: no like, follow, comment or message.

## OUTPUT
The sheet, with a header (language, platforms, topic, date, creators, videos studied with their views and attention rates), the measures for each video, the repeating moves, the phrases to avoid, and the three pairs.

## CHECK
- [ ] 3 or more outliers studied, or the gap is named
- [ ] every measure filled in, or "not measured"
- [ ] no copied sentence over 15 words
- [ ] the file is in the right place: universal or job
