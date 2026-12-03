---
name: task-fix-wifi
description: "Finds why his internet is slow and fixes what can be fixed from his Mac: measures speed, delay and Wi-Fi signal, checks whether this Mac is the one using the line, tells a local jam from an undersea cable fault, then rejoins Wi-Fi so the Mac picks the nearest access point, and shows the speed before and after. Use when he says slow internet, slow Wi-Fi, improve or fix my Wi-Fi, laggy internet, or a download that crawls. Runs when he types its name, or when /llllloc:router picks it for slow internet, slow Wi-Fi, improve or fix my Wi-Fi, laggy internet, or a download that crawls. Never changes DNS, router, network or security settings, never logs in to a router, and never installs anything."
---

# llllloc:task-fix-wifi (2 Dec 2026)

Built from the 2 Dec 2026 fix: download went from 7.8 and 66 Mbps to 298 and 353 Mbps after one rejoin. His words: "everytime i ask you to improve my wifi you will do this". That ask is the standing yes for the rejoin (about 10 seconds offline). The same button lives in his notch app: AloeNotch, Wi-Fi tab. Test prompts: [TESTS.md](TESTS.md), read when this skill changes.

## TOP RULES
1. **One test at a time.** A ping during a speed test measures the test, not the line (2 Dec 2026: a false "router is slow"). `scripts/wifi.sh` runs everything in order. Never start two network tests together.
2. **Rejoin is the fix that works from the Mac.** A Mac stays on the first access point it joined, even when a closer one is free. Off and on makes it choose again. It is his standing yes, with one exception: when the check shows this Mac's own traffic over 1 MB/s (an upload, a render, a call), ask first, because the rejoin breaks it.
3. **Settings stay as they are.** No DNS switch (all three DNS servers took 0.4 s, no gain, and office names may break), no router login, no password, no install (core rule 1). Router fixes go to IT as a note he sends himself.
4. **Say likely, not proven.** A Mac on Wi-Fi cannot see other people's traffic. "Someone is filling the line" is LIKELY at most.

## STEPS
```
- [ ] 1 Check before
- [ ] 2 Rejoin
- [ ] 3 Check after
- [ ] 4 Read the numbers (table below)
- [ ] 5 Reply
```
1. Run `bash "<this skill>/scripts/wifi.sh" check`. It prints the link (channel, signal, rate), two speed tests, this Mac's own traffic, an internet ping, and a Vietnam and a Singapore download. Takes about 1.5 min.
2. Own traffic over 1 MB/s in step 1: ask him first (TOP RULE 2). Else run `bash "<this skill>/scripts/wifi.sh" rejoin`. Not back after 30 s: tell him to turn Wi-Fi on from the menu bar, and stop. Back but the check in step 3 fails to run: wait 10 s and go back to step 3 once.
3. Run `check` again. The new channel and signal show whether the Mac moved to a nearer access point.
4. Read the numbers with the table. Still slow after the rejoin: run the router-side branch (no fix from the Mac, say so plainly).
5. Reply: a before and after table first, then the cause in plain words, then what is left. Save one dated line to `llllloc/5_Research cache/platforms/office-internet.md`.

## READING THE NUMBERS
| What you see | It means | Do |
|---|---|---|
| Signal weaker than -60 dBm, or a strong same-office network on another channel | Mac on a far access point | Rejoin (step 2) fixes it |
| Upload fine, download low, delay over 300 ms | The download line is jammed by others, or the access point is crowded | Rejoin, then the router-side branch |
| Vietnam download as slow as Singapore | Local jam, not the undersea cables | Router-side branch |
| Vietnam fast, Singapore slow | International link (undersea cable). Search dated news before saying it | Wait. Phone hotspot for urgent work |
| This Mac's own traffic over 1 MB/s | This Mac fills the line | Find the app with `nettop -P -d -L 3 -s 3`, ignore the first sample (totals since boot). Ask before stopping anything |
| Router (10.105.0.1) pings slow or lost while the internet ping is clean | Routers answer pings last. Normal | Ignore |

Router-side branch: give him a short note for IT, unsent: the numbers, "looks like bufferbloat on the download side", "please turn on SQM or QoS (cake or fq_codel) and check for heavy users", plus any crowded channel seen. Offer the phone hotspot for urgent uploads. A USB-C to Ethernet adapter avoids Wi-Fi crowding (his MacBook has no cable port): buying it is his call.

## HIS SETUP
His Mac, office network and past results: `llllloc/5_Research cache/platforms/office-internet.md` (Mac only). Read it in step 4.
