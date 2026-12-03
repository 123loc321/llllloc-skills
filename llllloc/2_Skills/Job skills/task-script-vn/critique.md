# Critique: review a script, a hook or a flop

## JOB
Score a script before it is animated, or find why a posted video lost its viewers, and give the two changes that matter most.

## INPUT
A script, a hook, or a video file or link. For a posted video: the platform's numbers if he has them (skip rate, Stayed to watch, the retention curve).

## STEPS
1. **Score the 7 parts** below: 0 broken, 1 needs work, 2 ready.
2. **Blockers:** a 0 on Clarity, Proof, Payoff, or Voice and making stops the script, however good the words are.
3. **Name the two most important changes**, each with its time code and a replacement line or shot.
4. **For a posted video,** look at the frames at 0, 0.5, 1, 2 and 3 seconds only, then the curve. Pull the frames with:
   `for t in 0 0.5 1 2 3; do ffmpeg -v error -y -ss $t -i "<video>" -frames:v 1 -vf scale=360:-1 "<scratch>/f_$t.png"; done`
   Then run the 8-point gate from hooks.md on what the frames show. A link: download it first with `yt-dlp -o "<scratch>/%(id)s.%(ext)s" "<link>"`.
5. **Read the curve against the edit.**
   - Weak entry, good middle: a clearer frame 0 or a better title and thumbnail.
   - Good entry, early cliff: bring the proof sooner, or bring the body back to the promise.
   - Smooth decline: lines repeat, or nothing new happens.
   - Cliff at the end: the video signals the end before the payoff, or runs after it.
   - Strong watch, weak action: the hook pulled the wrong viewer, or the ask does not fit.

## THE 7 PARTS
| Part | The question |
|---|---|
| Clarity | Who is it for, and what is the promise, after one look and one listen? |
| Curiosity | What exact question is open, and why does this viewer care now? |
| Layers | Do the picture, the text, the voice and the sound say one thing? |
| Proof | Which shot or source backs each claim? Does the hook promise too much? |
| Progress | What new thing does each beat show? Which beat is the first one we could cut? |
| Payoff | Where is the promise paid, and what comes after it that could go? |
| Voice and making | Does it sound like the chosen voice? Can we make every shot in the time and budget? |

## RULES
- Never predict a view count or a retention number. Why: a writing review cannot measure people. Check: no percentage appears in the critique.
- A curve is a clue, not a verdict. Check the edit at that second before naming the cause.
- Compare a video only with the same account's videos of the same kind and length.

## OUTPUT
```
Scores: Clarity <n> | Curiosity <n> | Layers <n> | Proof <n> | Progress <n> | Payoff <n> | Voice and making <n>
Blockers: <none, or which part>
Change 1 at <time>: <what> -> <new line or shot>
Change 2 at <time>: <what> -> <new line or shot>
```
For a flop, add the five frames in one line each, and the failure name from hooks.md.

## CHECK
- [ ] all 7 parts scored
- [ ] each change has a time code and a replacement
- [ ] no prediction of views or retention
