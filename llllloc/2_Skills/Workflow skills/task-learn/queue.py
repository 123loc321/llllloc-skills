#!/usr/bin/env python3
"""queue.py - the llllloc suggestions queue and its review page in llllloc note (SiYuan).

One queue of workflow suggestions on the Mac. Claude adds; he ticks on the page; Claude applies.
  python3 -I queue.py add FILE.json      add suggestions (a JSON list); a match merges and counts "seen"
  python3 -I queue.py read               page -> queue: green box = approved, red box or "no" on the line = rejected, his words kept
  python3 -I queue.py page               read first, then build or refresh the review page (ticks are never lost)
  python3 -I queue.py approved           list approved items as JSON, for "apply my review"
  python3 -I queue.py mark Q3 applied abc1234   (or: mark Q3 rejected "reason")  write it back on the page + log
  python3 -I queue.py list [open|all]    one line per item
  python3 -I queue.py test               round trip on the real page: tick -> read -> untick, "no" -> read -> undo
  python3 -I queue.py count              open count, for the end reply

  python3 -I queue.py edit FILE.json     rewrite fields of existing lines: [{"id": "Q3", "fix": "..."}]
A suggestion (add) is a card he reads in plain words (18 Nov 2026, his ask: what happened, why, what it fixes, how):
  {"kind": "skill", "owner": "llllloc:end", "title": "plain headline: what changes for him",
   "happened": "the moment, with time and numbers", "cause": "why it happened", "problem": "what it costs him if left",
   "fix": "how the fix works", "after": "what he will notice", "risk": "what could go wrong, how to undo",
   "label": "TESTED|DOCS|PRACTITIONER|HYPOTHESIS", "test": "for a HYPOTHESIS: what proves it", "draft": "exact new text",
   "impact": 1-3, "key": "short-slug", "session": "id", "thread": "title",
   "passes": "every job|wrong line|fault|his choice", "replaces": "the old line it cuts or rewrites (every job, wrong line)"}
A card with no "passes" is refused: it is a lesson, not a card (THE LEAN TEST, his words 29 Nov 2026).
Data: ~/Desktop/Claude/llllloc_workflow/1_Lessons/Suggestion queue/ (Mac only). Never deletes a block or a page:
decided lines move to the page's Done sub page. Python 3.8+, standard library only. SiYuan must be running.
"""
import datetime, difflib, json, os, re, sys, time, urllib.request, urllib.error

BRAIN = os.environ.get("LLLLLOC_BRAIN", os.path.expanduser("~/Desktop/Claude"))
DIR = os.path.join(BRAIN, "llllloc_workflow", "1_Lessons", "Suggestion queue")
QUEUE = os.path.join(DIR, "queue.jsonl")
STATE = os.path.join(DIR, "state.json")
VIEW = os.path.join(DIR, "QUEUE.md")
LEDGER = os.path.join(DIR, "ledger.jsonl")
LOG = os.path.join(BRAIN, "llllloc_workflow", "1_Lessons", "Learn log.tsv")
API = "http://127.0.0.1:6806"
CONNECTOR = os.path.expanduser("~/Desktop/PERSONAL PROJECT/CODE/Plugins/SIYUAN-CONNECTOR")
NOTEBOOK = "0_Claude"  # his words 18 Nov 2026: one notebook for Claude's own pages
DOC = "/Workflow update/Review"
BOXES = "20261129125000-qrevbox"
KINDS = ["core", "router", "skill", "hook", "folders", "connector", "schedule", "memory", "note"]
KIND_TITLE = {"core": "Core rule", "router": "Router", "skill": "Skills", "hook": "Hooks", "folders": "Folders and maps",
              "connector": "Connectors and tools", "schedule": "Scheduled tasks", "memory": "Memory notes", "note": "llllloc note"}
PASSES = {"every job": "Rules for every job", "wrong line": "Wrong lines to correct", "fault": "Faults in scripts and hooks",
          "his choice": "Only you can decide"}  # the page's groups, in this order
COST = {1: "small", 2: "medium", 3: "big"}
CARD = ["happened", "cause", "problem", "fix", "after", "risk"]
CARD_TITLE = {"happened": "What happened", "cause": "Why it happened", "problem": "The problem it fixes",
              "fix": "How the fix works", "after": "After the fix", "risk": "Risk"}
SURE = {"TESTED": "Tested on your Mac", "DOCS": "The official docs say so", "PRACTITIONER": "Other users report the same",
        "HYPOTHESIS": "My best guess"}
NO = re.compile(r"^\s*(no|nope|không|khong)\b[\s.,:;!-]*", re.I)
QID = re.compile(r"`?(Q\d+)`?")
# Evidence is cut from chats: hide anything that looks like a secret before it is stored (AutoHarness issue 314).
SECRET = re.compile(r"(sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[abp]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|"
                    r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----|"
                    r"(?i:(?:password|passwd|token|api[_-]?key|secret)\s*[:=]\s*)\S+|://[^/\s:@]+:[^/\s@]+@)")


def redact(t):
    return SECRET.sub("[hidden]", t or "")


def event(action, qid, detail=""):
    """Append-only ledger: every add, merge, tick, no and apply, so a commit traces back to its line."""
    os.makedirs(DIR, exist_ok=True)
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": now(), "action": action, "id": qid, "detail": detail}, ensure_ascii=False) + "\n")


# ---------- SiYuan ----------
def token():
    ws = json.load(open(os.path.expanduser("~/.config/siyuan/workspace.json")))[-1]
    return json.load(open(os.path.join(ws, "conf", "conf.json")))["api"]["token"]


def call(path, body=None, tries=4):
    req = urllib.request.Request(API + path, data=json.dumps(body or {}).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": "Token " + token()})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.URLError as e:
        sys.exit(f"llllloc note is not running ({e}). Open it, then run again.")
    if res.get("code") != 0:
        if "not ready" in str(res.get("msg")) and tries > 1:
            time.sleep(2)
            return call(path, body, tries - 1)
        raise RuntimeError(f"SiYuan said: {res.get('msg')}")
    return res.get("data")


def sql(stmt):
    call("/api/sqlite/flushTransaction")
    return call("/api/query/sql", {"stmt": stmt})


def new_ids(ops):
    return [o["id"] for tx in ops or [] for o in tx["doOperations"]]


# ---------- queue ----------
def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def load():
    if not os.path.exists(QUEUE):
        return []
    return [json.loads(l) for l in open(QUEUE, encoding="utf-8") if l.strip()]


def save(items):
    os.makedirs(DIR, exist_ok=True)
    tmp = QUEUE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    os.replace(tmp, QUEUE)
    write_view(items)


def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def save_state(s):
    json.dump(s, open(STATE, "w"), indent=1)


def score(it):
    return it.get("seen", 1) * int(it.get("impact", 1))


def log(it, answer):
    new = not os.path.exists(LOG)
    with open(LOG, "a", encoding="utf-8") as f:
        if new:
            f.write("date\tthread\tfinding\tclass\towner file\tanswer\n")
        thread = (it.get("evidence") or [{}])[-1].get("thread", "")
        f.write("\t".join([now()[:10], thread, f"{it['id']} {it['title']}", it["kind"], it["owner"], answer]).replace("\n", " ") + "\n")


def similar(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def match(items, s):
    for it in items:
        if s.get("key") and s["key"] == it.get("key"):
            return it
    for it in items:
        if it["owner"] == s["owner"] and similar(it["title"], s["title"]) >= 0.72:
            return it
    return None


def cmd_add(path):
    sugg = json.load(open(path, encoding="utf-8"))
    sugg = sugg if isinstance(sugg, list) else [sugg]
    items = load()
    nxt = max([int(i["id"][1:]) for i in items] or [0]) + 1
    for s in sugg:
        for f in ("kind", "owner", "title"):
            if not s.get(f):
                sys.exit(f"Missing {f} in {s}")
        if s["kind"] not in KINDS:
            sys.exit(f"kind must be one of {KINDS}")
        if s.get("passes") not in PASSES:
            sys.exit(f"NOT A CARD: '{s['title']}'. 'passes' must be one of {list(PASSES)}. None fits: write it as one line in its "
                     "lesson file instead (task-learn THE LEAN TEST).")
        if s["passes"] in ("every job", "wrong line") and not s.get("replaces", "").strip():
            sys.exit(f"NOT A CARD YET: '{s['title']}'. 'replaces' must hold the old line it cuts or rewrites, so the skill stays lean.")
        ev = {"date": now(), "session": s.get("session", os.environ.get("CLAUDE_CODE_SESSION_ID", "")),
              "thread": s.get("thread", ""), "text": redact(s.get("evidence") or s.get("happened", ""))}
        for f in CARD + ["test"]:
            s[f] = redact(s.get(f, ""))
        s["draft"] = redact(s.get("draft", ""))
        m = match(items, s)
        moved = re.match(r"merged into (Q\d+)", (m or {}).get("commit", ""))
        if moved:  # a card merged away: its repeat counts on the card that took it over (29 Nov 2026)
            m = next((i for i in items if i["id"] == moved.group(1)), m)
        if m and m["status"] in ("open", "approved"):
            m["seen"] += 1
            m["evidence"].append(ev)
            m["impact"] = max(int(m.get("impact", 1)), int(s.get("impact", 1)))
            for f in CARD + ["draft", "test", "passes", "replaces"]:
                if s.get(f) and f != "happened":
                    m[f] = s[f]
            m["updated"] = now()
            event("merge", m["id"], f"seen {m['seen']}")
            print(f"MERGED into {m['id']} (seen {m['seen']}x): {m['title']}")
            continue
        if m and m["status"] == "rejected":
            m["seen_after_no"] = m.get("seen_after_no", 0) + 1
            print(f"SKIPPED, he said no to {m['id']}: {m['title']}")
            continue
        it = {"id": f"Q{nxt}", "created": now(), "updated": now(), "kind": s["kind"], "owner": s["owner"],
              "title": s["title"].strip(), "draft": s.get("draft", ""), "evidence": [ev], "test": s.get("test", ""),
              **{f: s.get(f, "") for f in CARD}, "passes": s["passes"], "replaces": redact(s.get("replaces", "")),
              "label": s.get("label", "HYPOTHESIS"), "impact": int(s.get("impact", 1)), "key": s.get("key", ""),
              "seen": 1, "status": "open"}
        if m and m["status"] == "applied":
            it["cause"] = f"Came back after {m['id']} (applied {m.get('commit', '')}): that fix did not hold. " + it["cause"]
            it["impact"] = min(3, it["impact"] + 1)
        items.append(it)
        event("add", it["id"], it["title"])
        nxt += 1
        print(f"ADDED {it['id']}: {it['title']}")
    save(items)


def cmd_edit(path):
    """Rewrite fields of lines already in the queue (a clearer card, a better draft). Status and ticks stay."""
    items = cmd_read(quiet=True)
    for e in json.load(open(path, encoding="utf-8")):
        it = next((i for i in items if i["id"] == e.get("id")), None)
        if not it:
            sys.exit(f"No {e.get('id')}")
        for k, v in e.items():
            if k not in ("id", "status", "seen", "evidence", "block", "commit"):
                it[k] = redact(v) if isinstance(v, str) else v
        it["updated"] = now()
        event("edit", it["id"], ",".join(k for k in e if k != "id"))
        print(f"EDITED {it['id']}: {it['title']}")
    save(items)


# ---------- the page ----------
def notebook_id():
    for n in call("/api/notebook/lsNotebooks")["notebooks"]:
        if n["name"] == NOTEBOOK:
            return n["id"]
    sys.exit(f"No notebook '{NOTEBOOK}' in llllloc note.")


def doc_id(path, title_md):
    box = notebook_id()
    ids = call("/api/filetree/getIDsByHPath", {"notebook": box, "path": path}) or []
    if ids:
        return ids[0]
    return call("/api/filetree/createDocWithMd", {"notebook": box, "path": path, "markdown": title_md})


def item_line(it):
    """The one line he sees: a plain headline, the area, how often, how big. Details fold under it."""
    head = (f"**{it['title']}** · {KIND_TITLE[it['kind']]} · seen {it['seen']}x · "
            f"{COST[int(it['impact'])]} effect · `{it['id']}`")
    if it["status"] == "applied":
        head += f" · applied {it.get('commit', '')} {it.get('decided', '')[:10]}"
    if it["status"] == "rejected":
        head += f" · no {it.get('decided', '')[:10]}"
    return head


def flat(t):
    return " ".join((t or "").split())


def item_md(it, checked, extra="", reject=False):
    box = "X" if checked else " "
    fold = ' fold="1"' + (' custom-q-reject="1"' if reject or it["status"] == "rejected" else "")
    line = item_line(it) + (f" {extra}" if extra else "")
    kids = []
    card = dict(it)
    if not card.get("happened") and it.get("evidence"):  # older lines: the first evidence is the story
        card["happened"] = it["evidence"][0]["text"]
    if not card.get("cause") and it.get("why"):
        card["cause"] = it["why"]
    for f in CARD:
        if card.get(f):
            kids.append(f"**{CARD_TITLE[f]}:** {flat(card[f])}")
    sure = SURE.get(it.get("label", ""), it.get("label", ""))
    if it.get("label") == "HYPOTHESIS" and it.get("test"):
        sure += f". The test that proves it: {flat(it['test'])}"
    kids.append(f"**How sure:** {sure}.")
    kids.append(f"**Where it goes:** {it['owner']}")
    if len(it["evidence"]) > 1:
        kids.append("**Seen in:** " + "; ".join(f"{e['date'][:10]} \"{e.get('thread') or e.get('session', '')[:8]}\""
                                                 + (f": {flat(e['text'])[:160]}" if n else "")
                                                 for n, e in enumerate(it["evidence"][-6:])))
    md = f"- {{: custom-q-id=\"{it['id']}\"{fold}}}[{box}] {line}\n"
    md += "".join(f"  - {k}\n" for k in kids)
    if it.get("replaces"):
        md += f"  - **It replaces:** {flat(it['replaces'])}\n"
        if it.get("draft"):
            grow = len(it["draft"]) - len(it["replaces"])
            md += f"  - **Skill size:** {abs(grow)} characters {'longer' if grow > 0 else 'shorter'}.\n"
    if it.get("draft"):
        md += "  - **The exact new text:**\n\n    ```text\n" + "".join(f"    {l}\n" for l in it["draft"].splitlines()) + "    ```\n"
    return md


def card_hash(it):
    """Fingerprint of what Claude writes (not his tick or words), so a refresh rewrites only changed cards."""
    import hashlib
    return hashlib.sha1(item_md(it, False).encode()).hexdigest()[:12]


def norm(t):
    return re.sub(r"\s+", " ", t.replace("​", "").replace("**", "")).replace(" :", ":").strip()


def page_items():
    """Every review line on the page and its Done sub pages, keyed by Q id."""
    box = notebook_id()
    roots = f"SELECT id FROM blocks WHERE type = 'd' AND box = '{box}' AND (hpath = '{DOC}' OR hpath LIKE '{DOC}/%')"
    rows = sql(f"SELECT id, markdown, root_id, ial FROM blocks WHERE root_id IN ({roots}) AND type = 'i' AND subtype = 't' "
               f"ORDER BY (ial LIKE '%custom-q-id%') LIMIT 2000")  # a labelled line wins over a look-alike
    out = {}
    for r in rows:
        first = r["markdown"].split("\n", 1)[0]
        m = re.match(r"^\s*[-*] \[(.)\] (.*)$", first)
        if not m:
            continue
        q = re.search(r"`(Q\d+)`", m.group(2)) or QID.search(m.group(2))
        if q:
            out[q.group(1)] = {"block": r["id"], "checked": m.group(1) != " ",
                                  "rejected": 'custom-q-reject="1"' in (r["ial"] or ""), "text": m.group(2), "root": r["root_id"]}
    return out


def his_words(it, text):
    """What he typed on the line beyond what Claude wrote."""
    mine = norm(item_line(it))
    cur = re.sub(r"\s*·\s*(applied \S*|no) \d{4}-\d\d-\d\d", "", norm(text))  # Claude's own done notes
    if cur.startswith(mine):
        return cur[len(mine):].strip()
    tail = re.split(r"`?" + it["id"] + r"`?", cur, maxsplit=1)
    return tail[1].lstrip(" ·").strip() if len(tail) > 1 and not tail[1].lstrip(" ·").startswith(("applied", "no ")) else ""


def sync(items, dry=False):
    """Page -> queue. Returns what changed. dry=True changes nothing (for the test)."""
    seen = page_items()
    changes = []
    for it in items:
        p = seen.get(it["id"])
        if not p or it["status"] in ("applied", "rejected"):
            continue
        it["block"] = p["block"]
        words = his_words(it, p["text"])
        if p["rejected"] and p["checked"]:  # both boxes: never guess which one he meant
            print(f"{it['id']}: both boxes are on, so it waits")
            new, reason = "open", words
        elif p["rejected"] or (words and NO.match(words)):
            new, reason = "rejected", NO.sub("", words).strip()
        elif p["checked"]:
            new, reason = "approved", words
        else:
            new, reason = "open", words
        if new != it["status"] or reason != it.get("his_words", ""):
            changes.append((it["id"], it["status"], new, reason))
            if not dry:
                event(new if new != "open" else "untick", it["id"], reason)
                it["status"], it["his_words"] = new, reason
                if new == "rejected":
                    it["decided"] = now()
                    log(it, "no" + (f": {reason}" if reason else ""))
    return changes


def cmd_read(quiet=False):
    items = load()
    ch = sync(items)
    save(items)
    if not quiet:
        for q, old, new, words in ch:
            print(f"{q}: {old} -> {new}" + (f" (his words: {words})" if words else ""))
        print(f"read: {len(ch)} changed, {sum(i['status'] == 'approved' for i in items)} approved, "
              f"{sum(i['status'] == 'open' for i in items)} open")
    return items


def intro_md(items):
    op = sum(i["status"] == "open" for i in items)
    ap = sum(i["status"] == "approved" for i in items)
    return (f"**How to review:** green box = yes, apply it. Red box = no, never offer it again. "
            f"Your own words on a line are read too. Leave it = it waits. Click the small arrow left of a line to open "
            f"its card: what happened, why, the problem it fixes, how the fix works, the risk and the exact new text. When done, tell Claude: **apply my review**. "
            f"· {op} open · {ap} ticked · updated {now()}\n{{: custom-q-role=\"intro\"}}")


def layout(did):
    """The page's top blocks in true order, each with its IAL (SQL parent_id puts blocks under headings)."""
    top = call("/api/block/getChildBlocks", {"id": did}) or []
    if top:
        ids = ",".join(f"'{b['id']}'" for b in top)
        ial = {r["id"]: r["ial"] for r in sql(f"SELECT id, ial FROM blocks WHERE id IN ({ids})")}
        for b in top:
            b["ial"] = ial.get(b["id"], "")
    return top


def task_list(did, start):
    """The page's first task list; made with one start line if missing (a list item can only live in a list)."""
    lst = next((b["id"] for b in layout(did) if b["type"] == "l" and b.get("subType") == "t"), None)
    if not lst:
        call("/api/block/appendBlock", {"dataType": "markdown", "data": f"- [X] {start}", "parentID": did})
        lst = next(b["id"] for b in layout(did) if b["type"] == "l" and b.get("subType") == "t")
    return lst


def to_done(it, block):
    """A decided line goes to today's Done page at once (his words 18 Nov 2026). Nothing is deleted."""
    lst = ensure_done_list(it.get("decided", now())[:10])
    call("/api/block/moveBlock", {"id": block, "parentID": lst})
    for b in sql(f"SELECT id FROM blocks WHERE parent_id = '{lst}' AND type = 'i' AND ial NOT LIKE '%custom-q-id%'"):
        park(b["id"])  # the start line a new list needed has done its job
    it.pop("block", None)


def ensure_cards():
    """Every page in the notebook that holds sub pages shows each one as a card (his words 18 Nov 2026:
    "so i can click it"). add_card skips a card that is already there."""
    sys.path.insert(0, CONNECTOR)
    import siyuan_mcp
    docs = {r["hpath"]: r["id"] for r in sql(f"SELECT id, hpath FROM blocks WHERE type = 'd' AND box = '{notebook_id()}' LIMIT 500")}
    for path, doc in docs.items():
        parent = path.rsplit("/", 1)[0]
        if parent in docs:
            siyuan_mcp.add_card(docs[parent], doc)
    return len([p for p in docs if p.rsplit("/", 1)[0] in docs])


def ensure_done_list(day):
    """Done/<YYYY-MM-DD>: one page per day, shown as a card on the Done page (his words 18 Nov 2026)."""
    did = doc_id(f"{DOC}/Done/{day}", f"Suggestions decided on {day}. Kept for the record, never deleted.")
    sys.path.insert(0, CONNECTOR)
    import siyuan_mcp  # his connector's gallery code: the house card layout for folder pages
    siyuan_mcp.add_card(doc_id(f"{DOC}/Done", "Every finished suggestion, one page per day."), did)
    return task_list(did, f"Finished on {day}")


def ensure_boxes():
    """The green and red boxes on the page are a SiYuan JS snippet (his words 29 Nov 2026). Installed or refreshed here."""
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "review_boxes.js"), encoding="utf-8").read()
    old = call("/api/snippet/getSnippet", {"type": "all", "enabled": 2})["snippets"]
    mine = next((s for s in old if s["id"] == BOXES), None)
    if mine and mine["content"] == js:
        return
    new = [s for s in old if s["id"] != BOXES]  # setSnippet replaces the whole list
    new.append({"id": BOXES, "name": "llllloc review boxes", "type": "js", "enabled": True, "content": js, "disabledInPublish": True})
    call("/api/snippet/setSnippet", {"snippets": new})
    call("/api/ui/reloadUI")
    print("boxes: installed, the app view was reloaded")


def cmd_page():
    ensure_boxes()
    items = cmd_read(quiet=True)
    did = doc_id(DOC, intro_md(items))
    st = state()
    st["doc"] = did
    on_page = page_items()
    top = layout(did)
    intro = next((b["id"] for b in top if 'custom-q-role="intro"' in b["ial"]), None)
    if intro:
        call("/api/block/updateBlock", {"id": intro, "dataType": "markdown", "data": intro_md(items)})
    elif top:
        intro = new_ids(call("/api/block/insertBlock", {"dataType": "markdown", "data": intro_md(items), "nextID": top[0]["id"]}))[0]
    else:
        intro = new_ids(call("/api/block/appendBlock", {"dataType": "markdown", "data": intro_md(items), "parentID": did}))[0]
    # 1. a decided line moves into Done/<day> at once (his words 18 Nov 2026); nothing is deleted
    moved = 0
    for it in items:
        p = on_page.get(it["id"])
        if p and p["root"] == did and it["status"] in ("applied", "rejected"):
            to_done(it, p["block"])
            moved += 1
    on_page = page_items()
    # 2. one heading and one task list per reason the card passed, in PASSES order, sorted by score (his words 29 Nov 2026)
    added = updated = 0
    last = intro
    for kind in PASSES:
        live = sorted([i for i in items if i.get("passes", "every job") == kind and i["status"] in ("open", "approved")], key=lambda i: -score(i))
        top = layout(did)
        pos = {b["id"]: n for n, b in enumerate(top)}
        head = next((b["id"] for b in top if f'custom-q-group="{kind}"' in b["ial"]), None)
        hmd = f"## {PASSES[kind]} ({sum(i['status'] == 'open' for i in live)} open)\n{{: custom-q-group=\"{kind}\"}}"
        if not live:  # an empty group's heading leaves the page (to _DELETE's day page, never deleted)
            if head:
                park(head)
            continue
        if not head:
            head = new_ids(call("/api/block/insertBlock", {"dataType": "markdown", "data": hmd, "previousID": last}))[0]
            top = layout(did)
            pos = {b["id"]: n for n, b in enumerate(top)}
        else:
            call("/api/block/updateBlock", {"id": head, "dataType": "markdown", "data": hmd})
        nb = top[pos[head] + 1] if pos[head] + 1 < len(top) else None
        lst = nb["id"] if nb and nb["type"] == "l" and nb.get("subType") == "t" else None
        order = []
        for it in live:
            p = on_page.get(it["id"])
            if p and p["root"] == did:
                extra = his_words(it, p["text"])
                want = item_md(it, p["checked"] or it["status"] == "applied", extra, p["rejected"])
                if it.get("page_hash") != card_hash(it):
                    call("/api/block/updateBlock", {"id": p["block"], "dataType": "markdown", "data": want})
                    it["page_hash"] = card_hash(it)
                    updated += 1
                it["block"] = p["block"]
            else:
                md = item_md(it, it["status"] == "approved")
                it["page_hash"] = card_hash(it)
                if lst:
                    it["block"] = new_ids(call("/api/block/appendBlock", {"dataType": "markdown", "data": md, "parentID": lst}))[0]
                else:
                    call("/api/block/insertBlock", {"dataType": "markdown", "data": md, "previousID": head})
                    nb = layout(did)[pos[head] + 1]
                    lst = nb["id"]
                    it["block"] = page_items()[it["id"]]["block"]
                added += 1
            order.append(it["block"])
        if lst:  # score order; move only lines out of place. Moving a list's only line deletes it with the list (18 Nov 2026)
            cur = [b["id"] for b in call("/api/block/getChildBlocks", {"id": lst}) or []]
            if [b for b in cur if b in order] != order:
                if cur and cur[0] != order[0]:
                    call("/api/block/moveBlock", {"id": order[0], "parentID": lst})
                for n in range(1, len(order)):
                    cur = [b["id"] for b in call("/api/block/getChildBlocks", {"id": lst}) or []]
                    if cur.index(order[n]) != cur.index(order[n - 1]) + 1:
                        call("/api/block/moveBlock", {"id": order[n], "previousID": order[n - 1]})
            last = lst
        else:
            last = head
    save(items)
    save_state(st)
    print(f"cards: {ensure_cards()} sub pages shown as cards on their parent pages")
    print(f"page: {did} · {added} added, {updated} updated, {moved} moved to Done · "
          f"{sum(i['status'] == 'open' for i in items)} open, {sum(i['status'] == 'approved' for i in items)} ticked")


def park(block):
    """Never delete: a line that must leave the page goes to the _DELETE notebook's page for today."""
    box = next(n["id"] for n in call("/api/notebook/lsNotebooks")["notebooks"] if n["name"] == "_DELETE")
    day = datetime.date.today().isoformat()
    ids = call("/api/filetree/getIDsByHPath", {"notebook": box, "path": f"/{day}"}) or []
    did = ids[0] if ids else call("/api/filetree/createDocWithMd", {"notebook": box, "path": f"/{day}", "markdown": ""})
    kind = sql(f"SELECT type FROM blocks WHERE id = '{block}'")[0]["type"]
    call("/api/block/moveBlock", {"id": block, "parentID": task_list(did, "Lines parked by queue.py") if kind == "i" else did})


def cmd_mark(qid, status, note=""):
    items = cmd_read(quiet=True)
    it = next((i for i in items if i["id"] == qid), None)
    if not it:
        sys.exit(f"No {qid}")
    if status not in ("applied", "rejected", "open"):
        sys.exit("status: applied, rejected or open")
    it["status"], it["decided"] = status, now()
    if status == "applied":
        it["commit"] = note
    elif note:
        it["his_words"] = note
    p = page_items().get(qid)
    if p:
        call("/api/block/updateBlock", {"id": p["block"], "dataType": "markdown",
                                        "data": item_md(it, status == "applied", his_words(it, p["text"]) if status == "open" else "")})
        it["page_hash"] = card_hash(it)
        if status in ("applied", "rejected"):
            to_done(it, p["block"])  # no separate refresh needed: the line leaves Review now
    event(status, qid, note)
    if status != "open":
        log(it, f"applied {note}" if status == "applied" else f"no: {note}")
    save(items)
    print(f"{qid} -> {status} {note}" + ("" if p else " (not on the page yet)"))


def cmd_test():
    """Round trip on the real page, then put every line back as it was."""
    items = cmd_read(quiet=True)
    on_page = page_items()
    it = next((i for i in items if i["status"] == "open" and i["id"] in on_page), None)
    if not it:
        sys.exit("TEST needs one open line on the page: run 'page' first.")
    blk = on_page[it["id"]]["block"]
    orig = call("/api/block/getBlockKramdown", {"id": blk})["kramdown"]
    results = []
    try:
        call("/api/block/updateBlock", {"id": blk, "dataType": "markdown", "data": item_md(it, True)})
        ch = sync(load(), dry=True)
        results.append(("tick reads as approved", any(c[0] == it["id"] and c[2] == "approved" for c in ch)))
        call("/api/block/updateBlock", {"id": blk, "dataType": "markdown", "data": item_md(it, False, "no too slow")})
        ch = sync(load(), dry=True)
        results.append(("'no' reads as rejected, reason kept",
                        any(c[0] == it["id"] and c[2] == "rejected" and c[3] == "too slow" for c in ch)))
        call("/api/block/updateBlock", {"id": blk, "dataType": "markdown", "data": item_md(it, False)})
        call("/api/attr/setBlockAttrs", {"id": blk, "attrs": {"custom-q-reject": "1"}})
        ch = sync(load(), dry=True)
        results.append(("red box reads as rejected", any(c[0] == it["id"] and c[2] == "rejected" for c in ch)))
        call("/api/block/updateBlock", {"id": blk, "dataType": "markdown", "data": item_md(it, True, reject=True)})
        ch = sync(load(), dry=True)
        results.append(("both boxes wait", not any(c[0] == it["id"] for c in ch)))
        call("/api/block/updateBlock", {"id": blk, "dataType": "markdown", "data": item_md(it, False)})
        call("/api/attr/setBlockAttrs", {"id": blk, "attrs": {"custom-q-reject": ""}})
        attrs = call("/api/attr/getBlockAttrs", {"id": blk})
        results.append(("block id and label survive a rewrite", attrs.get("custom-q-id") == it["id"]))
    finally:
        call("/api/block/updateBlock", {"id": blk, "dataType": "markdown", "data": orig})
    ch = sync(load(), dry=True)
    results.append(("line put back, queue unchanged", not any(c[0] == it["id"] for c in ch)))
    for name, ok in results:
        print(("PASS " if ok else "FAIL ") + name)
    print(f"test on {it['id']} block {blk}: " + ("ALL PASS" if all(ok for _, ok in results) else "FAILED"))
    sys.exit(0 if all(ok for _, ok in results) else 1)


def write_view(items):
    out = [f"# Suggestion queue (written by queue.py, {now()}; the data is queue.jsonl)", ""]
    for status in ("approved", "open", "applied", "rejected"):
        group = sorted([i for i in items if i["status"] == status], key=lambda i: -score(i))
        if group:
            out.append(f"## {status} ({len(group)})")
            out += [f"- {i['id']} [{i['kind']}] {i['owner']}: {i['title']} · seen {i['seen']}x · score {score(i)}"
                    + (f" · {i.get('commit', '')}" if status == "applied" else "") for i in group]
            out.append("")
    with open(VIEW, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    c = a[0]
    if c == "add" and len(a) == 2:
        cmd_add(a[1])
    elif c == "read":
        cmd_read()
    elif c == "page":
        cmd_page()
    elif c == "approved":
        print(json.dumps([i for i in cmd_read(quiet=True) if i["status"] == "approved"], ensure_ascii=False, indent=1))
    elif c == "mark" and len(a) >= 3:
        cmd_mark(a[1], a[2], " ".join(a[3:]))
    elif c == "edit" and len(a) == 2:
        cmd_edit(a[1])
    elif c == "list":
        for i in sorted(load(), key=lambda i: -score(i)):
            if (a[1:] or ["open"])[0] == "all" or i["status"] in ("open", "approved"):
                print(f"{i['id']} {i['status']:8} [{i['kind']}] {i['owner']}: {i['title']} · seen {i['seen']}x · score {score(i)}")
    elif c == "count":
        items = load()
        print(f"{sum(i['status'] == 'open' for i in items)} open, {sum(i['status'] == 'approved' for i in items)} ticked")
    elif c == "test":
        cmd_test()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
