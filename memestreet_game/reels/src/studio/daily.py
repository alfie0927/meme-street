"""The 23:30 daily reel, made by the studio (since 2026-11-27, the owner on the remade TSMC reel: "ok amazing, keep this style for
each daily reel. but make every day more imaginative and creative").

The style is fixed: the viewer's own $100,000 (the game's real starting cash) put into the day's mystery stock, a live "YOUR MONEY"
counter riding the real prices, one fast but smooth beat a sentence, numbers spoken as words, the vote, the midnight line
(engines/hf/daily). What changes every day is the IDEA: the writer picks a new angle on the story, a new mix of beats (text
messages, a receipt, a face-off, a pull quote, a timeline, a gauge, notifications, a clipping, the chart, the product...) and a new
look (background motif and colours), and is shown the last seven days' choices so it never repeats them.

  python3 src/studio/daily.py <YYYY-MM-DD>            write, check, voice, film, mix, check every frame, queue for <date>T2330
  python3 src/studio/daily.py <date> --dir <d>        the same into <d>, not queued
  python3 src/studio/daily.py demo                    self-check (no Claude, no voice, no render)
Every number the writer uses must be in the day's research or follow from the real prices; a script that breaks a rule is sent
back (six tries). A reel whose frame check fails is not queued.
"""
import datetime, json, math, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); ROOT = os.path.dirname(SRC); EXPL = os.path.join(SRC, "explainer")
sys.path.insert(0, HERE); sys.path.insert(0, EXPL); sys.path.insert(0, SRC)
import studio as ST
BASE = 100000
STATE = os.path.join(ROOT, "state", "studio_daily.json")
KINDS = {
 "hook": 'frame 0: the viewer\'s $100,000 in huge type under two lines of contrast. Fields: "top", "bottom" (each at most 20 letters), "sub" (at most 34 letters), "crashOn"/"crashI" (optional: the word of the snapback where the money drops to where the window ended; omit if it rose)',
 "name": 'the reveal: the company name slammed in, its product turning in 3D below. Fields: "text" (the name), "kicker" ("IT WAS"), "sub" (what it does, at most 34 letters)',
 "chart": 'the real price line drawing itself between two points of the window. Fields: "from", "to" (0 to 1, or "peak", "low", "end"), optional "stamp"',
 "big": 'one number counting up and landing as it is said. Fields: "to", "from" (optional), "prefix", "suffix", "dec", "label" (at most 26 letters), "color", "on" (the word it lands on, as written in the sentence), optional "vs" + "vsLabel" + "label2" for a before/after bar',
 "notify": 'phone notifications dropping in. Fields: "items": [{"app", "icon" (one character), "color", "title" (at most 40 letters), "body" (optional, at most 44), "on"}] (1 or 2 items)',
 "clip": 'a taped newspaper or filing clipping. Fields: "paper", "date", "head" (at most 46 letters), "dek" (optional)',
 "chat": 'a text-message thread. Fields: "msgs": [{"who" (optional), "text" (at most 60 letters), "me": true|false, "on" (optional)}] (2 to 4 bubbles)',
 "receipt": 'a receipt printing line by line. Fields: "title" (its heading), "lines": [[label, amount]] (2 to 5), "total": [label, amount], "totalColor"',
 "versus": 'two numbers face off. Fields: "a": [value, label], "b": [value, label], "aColor", "bColor", "on" (the word b lands on)',
 "quote": 'words someone really said, from the research only, word for word. Fields: "text" (at most 90 letters), "by"',
 "timeline": 'dated moments down a line. Fields: "items": [[when, what]] (2 to 4; what at most 30 letters)',
 "meter": 'a gauge needle swinging to a value. Fields: "to", "from", "max", "prefix", "suffix", "label"',
 "product": 'the company\'s product turning in 3D, big. Fields: "text" (optional caption under it)',
 "pause": 'the chart stops at a moment and the viewer gets 3 seconds to decide, a 3-2-1 ring counting down (the sentence should be about 3 seconds: the question). Fields: "at" (0 to 1, or "peak"/"low"), "q" (at most 18 letters, e.g. "HOLD OR SELL?")',
 "blank": 'nothing but the caption (the vote and the midnight line sit on this)',
}
COMMON = 'Every beat may also carry "f" (where the YOUR MONEY counter stands when the beat ends: 0 to 1 or "peak"/"low"/"end"), "move" (slam, up, whipL, whipR, flip, drop), "head" (a 1 or 2 line headline, "LINE ONE|LINE TWO") and "stamp": {"text", "on", "color", "y"}.'
MOTIFS = ["blobs", "grid", "rays", "stripes", "dots", "tape"]
PRODUCTS = ["camera", "chip", "phone", "laptop", "car", "van", "bottle", "pill", "shoe", "shirt", "game", "food", "box", "none"]      # ("none": a bank, a service, nothing to hold up)
WAYS = [      # ways into the game for the 09:00 and 16:00 ads; the writer picks one not used in the last 7, or invents its own
 "THE 2-MINUTE CHALLENGE: dare the viewer: one real chart, name hidden, $100,000, two minutes; most people panic at the first drop",
 "POV: it's midnight and a new mystery chart just dropped: what you see, what you do, the reveal",
 "HOW A ROUND WORKS in 30 seconds: 60 days shown, then 120 to trade, buy and sell, the name at the end",
 "THE GUESS: show only the shape of a past chart and ask the viewer to guess what happened next; the answer from the real prices",
 "THE MONTAGE: the past week's mystery charts as quick cuts: what $100,000 became in each, the best and the worst",
 "THE STREAK: why people come back every day: a new real chart every midnight, your streak, beating yesterday",
 "PRACTICE BEFORE REAL MONEY: the mistakes real traders pay for, made here with practice money",
 "THE GROUP CHAT: friends arguing over today's chart before they play; who you side with",
 "READ THE CHART: one trading idea shown on today's 60 days (a high, a low, a range); then test it on the next 120",
 "THE LEADERBOARD: what you need to beat: the best and worst results of the past week's charts",
]
SLOTS = {
 "2330": {"tag": None, "cover": "THE ANSWER", "close": "A new mystery chart goes live at midnight.", "twist": "", "words": (95, 120)},
 "0900": {"tag": None, "cover": None, "close": "Today's mystery chart is live on Meme Street now.", "words": (60, 85),
          "twist": "THIS IS A PROMO (09:00): it tells an already revealed chart in the daily's style, as a NEW WAY of getting a stranger to play Meme Street. Pick tonight's WAY IN "
                   "(write it as \"way\", a few words, and give it a short \"tag\" for the header, at most 16 letters): one from this list, or invent a better one; never one this slot used in the last seven days:\n" },
 "1600": {"tag": None, "cover": None, "close": "Today's mystery chart is live on Meme Street now.", "words": (60, 85),
          "twist": "THIS IS A PROMO (16:00): it tells an already revealed chart in the daily's style, as a NEW WAY of getting a stranger to play Meme Street. Pick tonight's WAY IN "
                   "(write it as \"way\", a few words, and give it a short \"tag\" for the header, at most 16 letters): one from this list, or invent a better one; never one this slot or the 09:00 used in the last seven days:\n" },
}
say = lambda *a: print(datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S"), *a, flush=True)


def state():
    return json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"days": []}


def money_table(P):
    """What $100,000 became at each month of the window: the figures the writer may use for "your money"."""
    n = len(P) - 1; hi, lo = P.index(max(P)), P.index(min(P))
    pts = sorted({0, n, hi, lo} | {round(k * n / 12) for k in range(13)})
    return {"start": BASE, "peak": {"value": round(BASE * P[hi] / P[0]), "at": round(hi / n, 3)}, "low": {"value": round(BASE * P[lo] / P[0]), "at": round(lo / n, 3)},
            "end": round(BASE * P[-1] / P[0]), "change_pct": round((P[-1] / P[0] - 1) * 100), "path": [{"at": round(i / n, 3), "value": round(BASE * P[i] / P[0])} for i in pts]}


def evidence(slot_end="T2330", days=14):
    """What the account's own numbers say (the owner, 2026-11-28: "check analytics to see what did well, how it did well, where to
    improve, and how"): the daily lessons src/learn.py draws from Instagram (state/learned.md), and this slot's last two weeks of
    reels from the ledger, best hold first, so the writer repeats what held people and drops what lost them."""
    out = []; f = os.path.join(ROOT, "state", "learned.md")
    if os.path.exists(f): out.append("WHAT INSTAGRAM'S NUMBERS TAUGHT US (rules drawn daily from every reel's hold, watch time and shares):\n" + open(f, encoding="utf-8").read()[:5000])
    try: L = json.load(open(os.path.join(ROOT, "state", "reel_ledger.json"), encoding="utf-8"))
    except Exception: L = {}
    since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat(); rows = []
    for r in (L.values() if isinstance(L, dict) else L):
        if isinstance(r, dict) and str(r.get("slot", "")).endswith(slot_end) and str(r.get("slot", "")) >= since and r.get("hold") is not None: rows.append(r)
    rows.sort(key=lambda r: -(r.get("hold") or 0))
    if rows: out.append("THIS SLOT'S RECENT REELS, best hold first (hold = % still watching at 3 s, the account's median is about 58; watched = average share of the reel seen):\n" +
                        "\n".join(f"- {r.get('slot')}: hold {r.get('hold')}, watched {r.get('watched_pct')}%, views {r.get('views')}, shares {r.get('shares')}, saves {r.get('saved')} | opened: {str(r.get('opening') or r.get('title') or '')[:140]}" for r in rows[:10]) +
                        "\nKeep what the best ones did in their first 3 seconds; avoid what the worst ones did.")
    return "\n\n".join(out)


def system():
    return ("You write the script and the shot list of one 30 to 45 second vertical reel for Meme Street (memestreet.net), a free daily "
            "game where a visitor gets $100,000 of practice money and two minutes to trade a real stock's chart with its name hidden. "
            "Tonight's reel tells the true story behind today's chart, as if the VIEWER had put their $100,000 into it on the first day. "
            "The format is fixed; the idea must be new every day.\n\nTHE SERIES RULES:\n" + open(os.path.join(HERE, "BIBLE.md"), encoding="utf-8").read() +
            "\n\nTHE HOOK (follow it; the reel lives or dies in its first three seconds):\n" + open(os.path.join(HERE, "HOOKS.md"), encoding="utf-8").read())


def ask(story, recent, example, slot="2330"):
    st = story["stock"]; mt = money_table(story["chart"])
    kinds = "\n".join(f"  {k}: {v}" for k, v in KINDS.items())
    rec = "\n".join(f"  {d['date']}: angle \"{d.get('angle')}\", beats {d.get('kinds')}, motif {d.get('motif')}, hook \"{d.get('hook')}\"" for d in recent[-7:]) or "  (none yet)"
    ev = evidence()
    return ((ev + "\n\n" if ev else "") + "THE TRUE STORY. Every figure, date, name and claim must come from here, nothing else:\n" + json.dumps({k: story[k] for k in ("stock", "window", "prices", "research")}, indent=1) +
            "\n\nWHAT THE VIEWER'S $100,000 BECAME (use these figures for 'your money', exactly, with commas: $127,628):\n" + json.dumps(mt) +
            f"\n\nTHE LAST SEVEN DAILY REELS (do something DIFFERENT: another angle, another opening line shape, another mix of beats, another motif):\n{rec}" +
            ("\n\n" + SLOTS[slot]["twist"] + "\n".join("  - " + w for w in WAYS) + "\n  Ways used lately: " + (", ".join(str(d.get("way")) for d in recent[-7:] if d.get("way")) or "none") if SLOTS[slot]["twist"] else "") +
            "\n\nBEFORE WRITING, pick tonight's ANGLE: one imaginative way into this story that a stranger has not seen (for example: the group chat "
            "where your friend told you to buy; the receipt of everything that went wrong; a face-off between the hype and the result; the "
            "day-by-day diary of your money; the one quote that aged badly; the countdown to the moment it turned; a weather report for your "
            "portfolio...). Invent your own; never one the last seven used. Build every beat to serve it."
            "\n\nTHE BEATS you can use, one a sentence (in order: sentence i is scene i):\n" + kinds + "\n" + COMMON +
            "\n\nWRITE JSON only:\n"
            '{"angle": a few words, "title": the post title (8 to 14 words, the company named), "brand_color": "#rrggbb" (the company\'s own colour, readable on near-black),\n'
            ' "product": one of ' + ", ".join(PRODUCTS) + ' (what it makes, nearest; "none" for a bank, an insurer or a service: never a box for something that is not shipped), "label": what is printed on the product (at most 12 letters),\n'
            ' "theme": {"motif": one of ' + ", ".join(MOTIFS) + ', "ink": a near-black background "#rrggbb", "glow": "#rrggbb55", "glow2": "rgba(...)"},\n'
            ' "hook": {"context", "lean", "snapback" (the first three sentences, word for word), "text": "LINE ONE|LINE TWO" (the words on frame 0, at most six words, 30 letters), "visual"},\n'
            ' "say": [11 to 14 sentences], "scenes": [one beat per sentence],\n'
            ' "choice": {"q": the closing question, "a", "b" (each at most 26 letters, different first words)},\n'
            ' "caption": 2 or 3 lines for the post (the hook, then the dates), "music": one of "Shock and Awe", "Secret Garden", "The Snail", "Fun and Games", "Kidding Around", "Fun Jazz", "Playful"}\n'
            "THE RULES OF THE FORM:\n"
            "- Sentence 1 begins \"You put $100,000 into\" and names what the stock is in plain words (never its name). Sentences 1 to 3 are the hook's context, lean and snapback.\n"
            f"- Sentence 4 is the reveal and begins \"{story.get('day') or 'Today' + chr(39) + 's'} mystery chart on Meme Street was {st['name'].split(' (')[0]}\"; its beat is \"name\".\n"
            "- The second to last sentence is the vote, a question; its beat is \"blank\". The last sentence is, word for word: \"" + SLOTS[slot]["close"] + "\" (beat \"blank\").\n"
            "- Scene 0 is \"hook\". Use at least five different kinds of beat, \"chart\" at least once, and no kind more than twice (\"blank\" and \"chart\" excepted).\n"
            "- Sentences of 6 to 16 words, said by one narrator to the viewer (\"you\", \"your money\"). " + "%d to %d words in all" % SLOTS[slot]["words"] + " (about " + str(round(SLOTS[slot]["words"][1] / 2.5)) + " seconds). Plain words a 12-year-old gets.\n"
            "- Money as written: $100,000 / $127,628 / $2.51 / $9.21 billion. No invented numbers, quotes, people or events. A quote beat only with words the research quotes.\n"
            "- Every \"on\" is a word of its own sentence, written exactly as in the sentence.\n\n"
            "THE SHAPE OF A GOOD ONE (another day's reel; its idea is used, never copy it):\n" + json.dumps(example, indent=1))


def numbers_ok(spec, story):
    """Every figure in what is said and shown is in the research or follows from the real prices. -> [faults]"""
    txt = json.dumps({k: story[k] for k in ("window", "prices", "research", "stock")}); allowed = set()
    for m in re.findall(r"\d[\d,]*(?:\.\d+)?", txt): m = m.rstrip(","); allowed.add(m.replace(",", "").rstrip("0").rstrip(".") if "." in m else m.replace(",", ""))
    for a, u in re.findall(r"(\d+(?:\.\d+)?)\s*(thousand|million|billion)", txt): allowed.add(str(round(float(a) * {"thousand": 1e3, "million": 1e6, "billion": 1e9}[u])))      # ("$3.1 million" may be written 3100000)
    P = story["chart"]; vals = [BASE * p / P[0] for p in P]
    def fine(x):
        v = x.rstrip(",").replace(",", ""); vn = v.rstrip("0").rstrip(".") if "." in v else v
        if vn in allowed or v in allowed: return True
        f = float(v)
        if f <= 12 or 1990 <= f <= 2035 or f == BASE: return True
        if any(abs(f - a) <= max(2, a * .004) for a in vals): return True                                  # (what $100,000 was worth on some day)
        if any(abs(f - abs(round((a / BASE - 1) * 100))) < 1.01 for a in vals): return True                # (a percent change of it)
        return False
    seen = []
    for s in spec.get("say", []): seen += re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    for sc in spec.get("scenes", []): seen += re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)", "", json.dumps({k: v for k, v in sc.items() if k not in ("f", "from", "to", "y", "max", "crashI", "dec")}, ensure_ascii=False)))      # (colours are not figures)
    bad = sorted({x for x in seen if not fine(x)})
    return [f"these figures are not in the research or the prices: {', '.join(bad[:8])} (use only real figures; your money's values are in the table)"] if bad else []


def errors(spec, story, recent, slot="2330"):
    norm_scenes(spec); F = []; S = spec.get("say") or []; C = spec.get("scenes") or []; st = story["stock"]; name = st["name"].split(" (")[0]
    for k in ("angle", "title", "hook", "say", "scenes", "choice", "theme", "product"):
        if not spec.get(k): F.append(f"no {k}")
    if F: return F
    if len(S) != len(C): F.append(f"{len(S)} sentences but {len(C)} scenes: one beat a sentence")
    lo_s = 11 if slot == "2330" else 8
    if not lo_s <= len(S) <= 14: F.append(f"{len(S)} sentences: write {lo_s} to 14")
    n = sum(len(s.split()) for s in S); wl, wh = SLOTS[slot]["words"]
    if not wl <= n <= wh: F.append(f"{n} words: write {wl} to {wh} (the reel's length)")
    if slot != "2330":
        if not spec.get("way"): F.append('no "way": name tonight\'s way in')
        elif any(str(d.get("way", "")).lower() == str(spec["way"]).lower() for d in recent[-7:]): F.append("this way in was used in the last seven days: pick another")
    if not S[0].startswith("You put $100,000 into"): F.append('sentence 1 begins "You put $100,000 into"')
    if name.lower() in " ".join(S[:3]).lower(): F.append("the name is not said before sentence 4")
    if len(S) > 3 and not S[3].lower().startswith(f"{(story.get('day') or 'Today' + chr(39) + 's').lower()} mystery chart on meme street was"): F.append(f'sentence 4 begins "{story.get("day") or "Today" + chr(39) + "s"} mystery chart on Meme Street was {name}"')
    if S and S[-1].strip() != SLOTS[slot]["close"]: F.append(f'the last sentence is "{SLOTS[slot]["close"]}"')
    if len(S) > 1 and not S[-2].strip().endswith("?"): F.append("the second to last sentence is the vote: a question")
    kinds = [c.get("kind") for c in C]
    for i, k in enumerate(kinds):
        if k not in KINDS: F.append(f"scene {i + 1}: no beat called {k}")
    if kinds and kinds[0] != "hook": F.append("scene 1 is the hook beat")
    if len(kinds) > 3 and kinds[3] != "name": F.append("scene 4 is the name beat")
    if len(kinds) > 1 and (kinds[-1] != "blank" or kinds[-2] != "blank"): F.append("the last two scenes are blank (the vote and the midnight line sit on them)")
    if "chart" not in kinds: F.append("no chart beat: the real chart is shown at least once")
    from collections import Counter
    many = [k for k, c in Counter(kinds).items() if c > 2 and k not in ("blank", "chart")]
    if many: F.append(f"{', '.join(many)} used more than twice")
    if len(set(kinds) - {"blank"}) < 5: F.append("use at least five different kinds of beat")
    for i, c in enumerate(C):
        if i < len(S):
            for on in [c.get("on")] + [x.get("on") for x in c.get("items", []) + c.get("msgs", []) if isinstance(x, dict)] + [(c.get("stamp") or {}).get("on")]:
                if on and on not in S[i]: F.append(f"scene {i + 1}: \"on\": \"{on}\" is not a word of its sentence")
    if spec.get("product") not in PRODUCTS: F.append("product is one of " + ", ".join(PRODUCTS))
    if (spec.get("theme") or {}).get("motif") not in MOTIFS: F.append("theme.motif is one of " + ", ".join(MOTIFS))
    last = recent[-7:]
    if any(d.get("angle", "").lower() == str(spec.get("angle")).lower() for d in last): F.append("this angle was used in the last seven days: find a new one")
    if last and last[-1].get("motif") == (spec.get("theme") or {}).get("motif"): F.append("yesterday used the same motif: pick another")
    h = spec["hook"]; reel = to_reel(spec, story, "x")
    reel = to_reel(spec, story, "x", slot); F += [f for f in ST.lint(reel)[0] if "this slot's reel is" not in f]
    F += numbers_ok(spec, story)
    return F


def to_reel(spec, story, name, slot="2330"):
    st = story["stock"]; P = story["chart"]; nm = st["name"].split(" (")[0]; c = spec.get("choice") or {}
    vote = len(spec["say"]) - 2
    return {"name": name, "slot": slot, "engine": "hf", "entry": "daily/index.html", "style": "your money: " + str(spec.get("angle")), "title": spec["title"],
            "brands": [{"name": nm, "color": spec.get("brand_color", "#2f7cf6")}], "hook": spec["hook"], "say": spec["say"], "choice": c,
            "music": spec.get("music") or "Shock and Awe", "tail": 1.0, "cover": {"t": 1.2}, "tags": f"#stocks #investing #stockmarket #{re.sub(r'[^A-Za-z0-9]', '', st['ticker'])} #MemeStreet",
            "caption": (spec.get("caption") or spec["title"]) + f"\n{story.get('day') or 'Today' + chr(39) + 's'} mystery chart was {nm} ({st['ticker']}), {st['start']} to {st['end']}." + ("\nSources: " + ", ".join(sorted({o for f in story['research'].get('facts', []) for o in (f.get('by') or [])})[:5]) if story['research'].get('facts') else ""),
            "props": {"prices": P, "dates": [st["start"], st["end"]], "name": nm, "color": spec.get("brand_color", "#2f7cf6"), "number": story.get("number"), "product": spec.get("product"),
                      "label": spec.get("label") or nm.upper()[:12], "tag": (str(spec.get("tag") or "").upper()[:16] if slot != "2330" else None) or f"{(story.get('day') or 'Today' + chr(39) + 's').upper()} MYSTERY CHART", "coverTag": SLOTS[slot]["cover"] or str(spec.get("tag") or "REPLAY").upper()[:16], "vote": vote, "base": BASE, "theme": spec.get("theme") or {}, "scenes": spec["scenes"]}}


def write(story, recent, slot="2330"):
    import make_spec as MS
    ex = json.load(open(os.path.join(HERE, "reels", "d26-tsmc", "reel.json"), encoding="utf-8")); ex = {"say": ex["say"], "hook": ex["hook"], "scenes": ex["props"]["scenes"], "choice": ex["choice"]}
    msgs = [{"role": "user", "content": ask(story, recent, ex, slot)}]; sysp = system(); fix = []
    for k in range(6):
        reply = MS.claude_cli(msgs, sysp, model=os.environ.get("STUDIO_MODEL", "opus"))
        try: m = re.search(r"\{[\s\S]*\}", reply); spec = json.loads(m.group(0)); fix = errors(spec, story, recent, slot)
        except Exception as e: spec, fix = None, [f"the reply was not valid JSON ({str(e)[:80]})"]
        if not fix: return spec
        say("sent back:", "; ".join(fix)[:500])
        msgs += [{"role": "assistant", "content": reply}, {"role": "user", "content": "Sent back. Fix only these, keep the rest, reply with the whole JSON again: " + "; ".join(fix)}]
    raise SystemExit("not made: the script failed its checks six times: " + "; ".join(fix))


def source(date, slot):
    """Which Daily a slot tells: 23:30 today's; 09:00 yesterday's; 16:00 the past week's most dramatic (biggest swing of $100,000), never the one 09:00 or the
    last three 16:00 reels told. -> the source date."""
    d0 = datetime.date.fromisoformat(date)
    if slot == "2330": return date
    if slot == "0900": return (d0 - datetime.timedelta(days=1)).isoformat()
    import make as M
    used = {x.get("source") for x in state()["days"] if x.get("slot") == "1600"}; best = None
    for k in range(2, 9):
        dd = (d0 - datetime.timedelta(days=k)).isoformat(); f = os.path.join(ROOT, "data", f"{dd}.json")
        if not os.path.exists(f) or not os.path.exists(f.replace(".json", ".research.json")) or dd in list(used)[-3:]: continue
        try: P = M.day_story(dd, f)["chart"]
        except (SystemExit, Exception): continue
        swing = max(P) / min(P)
        if not best or swing > best[0]: best = (swing, dd)
    if not best: raise SystemExit("not made: no revealed chart with research in the past week")
    return best[1]


def promo_story(date):
    """What an ad may use: the game's rules, today's Daily number and its 60 days BEFORE the game (never what comes next), and the past
    week's revealed charts with what $100,000 became in each."""
    import make as M
    d = json.load(open(os.path.join(ROOT, "data", f"{date}.json"), encoding="utf-8")); g = d.get("game") or {}; rv = g.get("real") or {}; H = g.get("history", 60)
    hist = [round(c[3] * rv.get("k", 1), 2) for c in (g.get("candles") or [])[:H]]
    past = []
    for k in range(1, 9):
        dd = (datetime.date.fromisoformat(date) - datetime.timedelta(days=k)).isoformat(); f = os.path.join(ROOT, "data", f"{dd}.json")
        if not os.path.exists(f) or not os.path.exists(f.replace(".json", ".research.json")): continue
        try: st = M.day_story(dd, f)
        except (SystemExit, Exception): continue
        mt = money_table(st["chart"])
        past.append({"daily": st.get("number"), "date": dd, "company": st["stock"]["name"], "window": f"{st['stock']['start']} to {st['stock']['end']}",
                     "your_100000": {"peak": mt["peak"]["value"], "low": mt["low"]["value"], "end": mt["end"], "change_pct": mt["change_pct"]}, "headline": (st["research"] or {}).get("headline")})
    return {"number": d.get("number"), "date": date, "history": hist, "past": past, "day": "Today's",
            "game": {"site": "memestreet.net", "cash": 100000, "shown_days": 60, "trade_days": 120, "minutes": 2, "new_chart": "every midnight UTC",
                     "name": "hidden until the end", "money": "practice money, never real", "streaks": "a streak for every day played in a row"}}


def make(date, where=None, slot="2330"):
    import make as M
    if slot != "2330": return make_promo(date, where, slot)
    src = source(date, slot); data = os.path.join(ROOT, "data", f"{src}.json")
    if not os.path.exists(data): subprocess.run([sys.executable, os.path.join(SRC, "fetch.py"), data], cwd=ROOT, check=True)
    if slot != "2330": os.environ["EXPLAINER_DAY"] = M.day_word(src) if src != (datetime.date.fromisoformat(date) - datetime.timedelta(days=1)).isoformat() else "Yesterday's"
    story = M.day_story(src, data); st = state(); recent = [x for x in st["days"] if (x.get("slot", "2330") == slot or (slot != "2330" and x.get("slot") in ("0900", "1600")))] or st["days"]
    spec = json.load(open(os.environ["STUDIO_SPEC"], encoding="utf-8")) if os.environ.get("STUDIO_SPEC") else write(story, recent, slot); d = where or os.path.join(ROOT, "work", f"studio-{slot}-{date}"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    reel = to_reel(spec, story, f"studio-{slot}-{date}", slot); reel["props"]["when"] = datetime.date.fromisoformat(src).strftime("%b %d").upper().replace(" 0", " "); json.dump(reel, open(os.path.join(d, "reel.json"), "w", encoding="utf-8"), indent=1)
    say("written:", spec["angle"], "|", " ".join(spec["say"][:3]))
    os.environ["DAILY_DATA"] = data; os.environ.setdefault("EXPLAINER_EL_SPEED", "0.96")
    ST.voice(d); ST.render(d)
    import sound as SN
    SN.mix(d); ST.pack(d); res = ST.check(d)
    if not res["ok"]: raise SystemExit("not queued: the frame check failed: " + "; ".join(res["faults"] + res["script"]["faults"]))
    if where: return d
    out = os.path.join(d, "out"); shutil.copy(os.path.join(d, "out", "cover.jpg"), out) if False else None
    json.dump({"by": "studio", "note": "the owner, 2026-11-27: keep this style for each daily reel, more imaginative every day", "check": {k: res[k] for k in ("faults", "warns")}}, open(os.path.join(out, "approved.json"), "w"))
    import news_reel as N
    qs = N.queue_out(out, f"{date}T{slot}", spec["title"])
    st["days"].append({"date": date, "slot": slot, "source": src, "way": spec.get("way"), "angle": spec["angle"], "kinds": [c["kind"] for c in spec["scenes"]], "motif": spec["theme"].get("motif"), "hook": spec["say"][0]}); st["days"] = st["days"][-30:]
    os.makedirs(os.path.dirname(STATE), exist_ok=True); json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1)
    return qs


def ask_promo(story, recent, slot):
    kinds = "\n".join(f"  {k}: {v}" for k, v in KINDS.items() if k not in ("name", "product"))
    rec = "\n".join(f"  {d['date']} {d.get('slot')}: way \"{d.get('way')}\", hook \"{d.get('hook')}\", beats {d.get('kinds')}, motif {d.get('motif')}" for d in recent[-10:]) or "  (none yet)"
    ev = evidence(slot_end="T" + slot)
    return ((ev + "\n\n" if ev else "") +
            "MEME STREET, THE GAME (every claim about it must be one of these):\n" + json.dumps(story["game"]) +
            f"\n\nTODAY'S MYSTERY CHART: Daily #{story['number']}, live now. You may show only its 60 days BEFORE the game (never what comes next, never its name): " + json.dumps(story["history"]) +
            "\n\nTHE PAST WEEK'S REVEALED CHARTS (real; usable as examples, with these exact figures for $100,000):\n" + json.dumps(story["past"], indent=1) +
            f"\n\nTHE LAST ADS (do something DIFFERENT: another way in, another hook shape, another mix of beats, another motif):\n{rec}" +
            "\n\nTHIS IS AN AD FOR MEME STREET, not the story of one chart. Its one job: make a stranger who likes money, markets or games want to play "
            "today's chart. It can be anything that shows the game and the charts: a challenge, a POV, how a round works, a montage of the week, a dare, the streak... "
            "Pick tonight's WAY IN (\"way\": a few words; \"tag\": the header, at most 16 letters): one of these, or invent a better one, never one used in the last seven days:\n" +
            "\n".join("  - " + w for w in WAYS) +
            "\n\nTHE BEATS (one a sentence; sentence i is scene i):\n" + kinds + "\n" + COMMON +
            "\n  A \"chart\" beat in an ad draws TODAY's 60 days (from 0 to 1); never invent a line.\n"
            "\nWRITE JSON only:\n"
            '{"way", "tag", "title" (8 to 14 words), "brand_color": "#2f7cf6" or another bright colour, "product": "none", "theme": {"motif": one of ' + ", ".join(MOTIFS) + ', "ink", "glow", "glow2"},\n'
            ' "hook": {"context", "lean", "snapback" (sentences 1 to 3 word for word), "text": "LINE ONE|LINE TWO" (frame 0, at most six words), "visual"},\n'
            ' "say": [8 to 12 sentences], "scenes": [one beat per sentence], "choice": {"q", "a", "b"}, "caption", "music"}\n'
            "THE RULES:\n- Scene 1 is \"hook\" (its big number is $100,000: the practice money). Sentences 1 to 3 are the Triple Hook about the VIEWER (their money, their nerve, their guess).\n"
            "- At least four different kinds of beat; a \"chart\" beat at least once. The last two scenes are \"blank\": the second to last sentence is the vote (a question), the last is, word for word: \"" + SLOTS[slot]["close"] + "\"\n"
            "- Never the same charts, companies or examples as the ads of the last two days (listed above), and a different kind of idea from them: if they used the past week's results, do not.\n"
            "- 60 to 85 words (about 32 seconds). Plain words. Never name today's company; past companies may be named. No invented numbers, players, results or reviews.\n")


def norm_scenes(spec):
    """The writer sometimes names a beat's kind "type" or "beat": the same thing."""
    for c in spec.get("scenes") or []:
        if isinstance(c, dict) and not c.get("kind"): c["kind"] = c.pop("type", None) or c.pop("beat", None)
    return spec


def errors_promo(spec, story, recent, slot):
    norm_scenes(spec); F = []; S = spec.get("say") or []; C = spec.get("scenes") or []
    for k in ("way", "title", "hook", "say", "scenes", "choice", "theme"):
        if not spec.get(k): F.append(f"no {k}")
    if F: return F
    if len(S) != len(C): F.append(f"{len(S)} sentences but {len(C)} scenes")
    if not 8 <= len(S) <= 12: F.append(f"{len(S)} sentences: write 8 to 12")
    n = sum(len(x.split()) for x in S)
    if not 60 <= n <= 85: F.append(f"{n} words: write 60 to 85 (about 32 seconds)")
    kinds = [c.get("kind") for c in C]
    if kinds and kinds[0] != "hook": F.append("scene 1 is the hook beat")
    if "chart" not in kinds: F.append("no chart beat")
    if len(kinds) > 1 and (kinds[-1] != "blank" or kinds[-2] != "blank"): F.append("the last two scenes are blank")
    if len(set(kinds) - {"blank"}) < 4: F.append("use at least four kinds of beat")
    for i, k in enumerate(kinds):
        if k not in KINDS: F.append(f"scene {i + 1}: no beat called {k}")
    if S and S[-1].strip() != SLOTS[slot]["close"]: F.append(f'the last sentence is "{SLOTS[slot]["close"]}"')
    if len(S) > 1 and not S[-2].strip().endswith("?"): F.append("the second to last sentence is the vote: a question")
    if any(str(d.get("way", "")).lower() == str(spec.get("way")).lower() for d in recent[-7:]): F.append("this way in was used in the last seven days")
    if (spec.get("theme") or {}).get("motif") not in MOTIFS: F.append("theme.motif is one of " + ", ".join(MOTIFS))
    for i, c in enumerate(C):
        if i < len(S):
            for on in [c.get("on")] + [x.get("on") for x in c.get("items", []) + c.get("msgs", []) if isinstance(x, dict)] + [(c.get("stamp") or {}).get("on")]:
                if on and on not in S[i]: F.append(f"scene {i + 1}: \"on\": \"{on}\" is not a word of its sentence")
    for c in C:
        if c.get("kind") == "big" and c.get("to") == BASE and c.get("from") is None: c["from"] = BASE          # ($100,000 is where the money starts: never counted up from 0)
    for k in ("a", "b", "c"):
        if (spec.get("choice") or {}).get(k): spec["choice"][k] = re.sub(r"^[ABC][:.)]\s*", "", spec["choice"][k])
    # every figure: the game's, today's 60 days, or the past week's tables
    allowed = set(); txt = json.dumps({"game": story["game"], "past": story["past"], "history": story["history"], "number": story["number"]})
    for m in re.findall(r"\d[\d,]*(?:\.\d+)?", txt): m = m.rstrip(","); allowed.add(m.replace(",", "").rstrip("0").rstrip(".") if "." in m else m.replace(",", ""))
    seen = [x for t in S for x in re.findall(r"\d[\d,]*(?:\.\d+)?", t)]
    for c in C: seen += re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)", "", json.dumps({k: v for k, v in c.items() if k not in ("f", "from", "to", "y", "max", "dec")}, ensure_ascii=False)))
    bad = sorted({x for x in seen if (lambda v: not (v in allowed or v.rstrip("0").rstrip(".") in allowed or float(v) <= 12 or 1990 <= float(v) <= 2035))(x.rstrip(",").replace(",", ""))})
    if bad: F.append("these figures are not real ones from the game or the tables: " + ", ".join(bad[:8]))
    r = promo_reel(spec, story, "x", slot); F += [f for f in ST.lint(r)[0] if "this slot's reel is" not in f and "context is not in the first six" not in f]
    return F


def promo_reel(spec, story, name, slot):
    c = spec.get("choice") or {}
    return {"name": name, "slot": slot, "engine": "hf", "entry": "daily/index.html", "style": "ad: " + str(spec.get("way")), "title": spec["title"], "brands": [{"name": "Meme Street", "color": spec.get("brand_color", "#2f7cf6")}],
            "hook": spec["hook"], "say": spec["say"], "choice": c, "music": spec.get("music") or "Fun and Games", "tail": 1.0, "cover": {"t": 1.2}, "tags": "#stocks #trading #stockmarket #daytrading #MemeStreet",
            "caption": (spec.get("caption") or spec["title"]) + f"\nToday's mystery chart (Daily #{story['number']}) is live: memestreet.net",
            "props": {"prices": story["history"], "dates": [story["date"], story["date"]], "name": "MEME STREET", "color": spec.get("brand_color", "#2f7cf6"), "number": story["number"], "product": "none",
                      "label": "", "tag": str(spec.get("tag") or "MEME STREET").upper()[:16], "coverTag": "LIVE NOW · PLAY IT", "coverHead": f"DAILY CHART #{story['number']} IS LIVE", "counter": False, "vote": len(spec["say"]) - 2, "base": BASE,
                      "theme": spec.get("theme") or {}, "scenes": spec["scenes"], "when": datetime.date.fromisoformat(story["date"]).strftime("%b %d").upper().replace(" 0", " ")}}


def make_promo(date, where, slot):
    import make_spec as MS
    story = promo_story(date); st = state(); recent = [x for x in st["days"] if x.get("slot") in ("0900", "1600")]
    msgs = [{"role": "user", "content": ask_promo(story, recent, slot)}]; sysp = system(); fix = []
    for k in range(6):
        reply = MS.claude_cli(msgs, sysp, model=os.environ.get("STUDIO_MODEL", "opus"))
        try: spec = json.loads(re.search(r"\{[\s\S]*\}", reply).group(0)); fix = errors_promo(spec, story, recent, slot)
        except Exception as e: spec, fix = None, [f"the reply was not valid JSON ({str(e)[:80]})"]
        if not fix: break
        say("sent back:", "; ".join(fix)[:500])
        msgs += [{"role": "assistant", "content": reply}, {"role": "user", "content": "Sent back. Fix only these, keep the rest, reply with the whole JSON again: " + "; ".join(fix)}]
    if fix: raise SystemExit("not made: the ad failed its checks six times: " + "; ".join(fix))
    d = where or os.path.join(ROOT, "work", f"studio-{slot}-{date}"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    reel = promo_reel(spec, story, f"studio-{slot}-{date}", slot); json.dump(reel, open(os.path.join(d, "reel.json"), "w", encoding="utf-8"), indent=1)
    say("written:", spec["way"], "|", " ".join(spec["say"][:3]))
    os.environ.pop("DAILY_DATA", None); os.environ["EXPLAINER_EL_SPEED"] = os.environ.get("STUDIO_AD_SPEED", "1.04")      # (an ad reads a little brisker than the daily's story)
    ST.voice(d)
    if os.environ.get("STUDIO_STOP") == "voice": return d          # (to film on a faster machine: studio.py render there, then finish())
    ST.render(d)
    import sound as SN
    SN.mix(d); ST.pack(d); res = ST.check(d)
    if not res["ok"]: raise SystemExit("not queued: the frame check failed: " + "; ".join(res["faults"] + res["script"]["faults"]))
    if where: return d
    out = os.path.join(d, "out"); json.dump({"by": "studio", "note": "the owner, 2026-11-29: the 9am and 4pm are ads for Meme Street, a different way in every day, in the daily's style"}, open(os.path.join(out, "approved.json"), "w"))
    import news_reel as N
    qs = N.queue_out(out, f"{date}T{slot}", spec["title"])
    st["days"].append({"date": date, "slot": slot, "way": spec.get("way"), "kinds": [c["kind"] for c in spec["scenes"]], "motif": spec["theme"].get("motif"), "hook": spec["say"][0]}); st["days"] = st["days"][-40:]
    json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1); return qs


def daily(date, slot="2330"):
    """The auto timer's entry: does nothing once the slot has its reel or its time has passed; three tries a slot; -> 0 when the slot is filled."""
    q = os.path.join(ROOT, "queue", f"{date}T{slot}")
    if os.path.exists(os.path.join(q, ".auto")) or os.path.exists(os.path.join(q, "posted.json")): say(f"{date}T{slot} already has its reel"); return 0
    if slot != "2330" and datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H%M") > f"{date}T{slot}": say(f"{date}T{slot} has passed"); return 0
    tries = os.path.join(ROOT, "state", f"studio-{date}" + ("" if slot == "2330" else f"-{slot}") + ".tries"); n = int(open(tries).read()) if os.path.exists(tries) else 0
    if n >= 3: say(f"{date}T{slot}: tried three times, not made"); return 1
    os.makedirs(os.path.dirname(tries), exist_ok=True); open(tries, "w").write(str(n + 1))
    make(date, slot=slot); return 0


def demo():
    P = [10 + i * .1 for i in range(121)]
    story = {"stock": {"name": "Acme (widgets)", "ticker": "ACM", "start": "2020-01-01", "end": "2020-06-01"}, "day": "Today's", "number": 1, "chart": P,
             "window": {"first_price": "$10.00"}, "prices": {}, "research": {"facts": [{"claim": "sales hit $9.21 billion", "by": ["X"]}]}}
    mt = money_table(P); assert mt["end"] == 220000 and mt["peak"]["value"] == 220000, mt
    ex = json.load(open(os.path.join(HERE, "reels", "d26-tsmc", "reel.json"), encoding="utf-8"))
    spec = {"angle": "a", "title": "t t t t t t t t", "hook": dict(ex["hook"], context="You put $100,000 into a widget maker.", lean="It turned into $220,000.", snapback="But nobody saw it coming at all."),
            "say": ["You put $100,000 into a widget maker.", "It turned into $220,000.", "But nobody saw it coming at all."] + ex["say"][3:], "scenes": ex["props"]["scenes"], "choice": ex["choice"], "theme": {"motif": "grid"}, "product": "box"}
    spec["say"][3] = "Today's mystery chart on Meme Street was Acme."
    F = numbers_ok(spec, story); assert any("figures" in f for f in F), F                    # (TSMC's figures are not Acme's)
    spec2 = dict(spec, say=spec["say"][:3] + ["Today's mystery chart on Meme Street was Acme.", "Sales hit $9.21 billion that year in the end.", "Your money ended at $220,000 by June."], scenes=[{"kind": "hook"}, {"kind": "big", "to": 220000, "on": "$220,000"}, {"kind": "clip", "head": "Sales hit $9.21 billion"}, {"kind": "name"}, {"kind": "chart"}, {"kind": "blank"}])
    assert numbers_ok(spec2, story) == [], numbers_ok(spec2, story)
    E = errors(spec, story, [{"angle": "a", "motif": "grid"}]); assert any("angle" in e for e in E) and any("motif" in e for e in E), E
    print("ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "demo": demo()
    elif a[0] == "promos":                   # (the auto timer: the day's 09:00 and 16:00, each in its own twist)
        rc = 0
        for sl in ("0900", "1600"):
            try: rc |= daily(a[1], sl)
            except SystemExit as e: say(f"{a[1]}T{sl}:", e); rc = 1
        sys.exit(rc)
    elif "--dir" in a: print(make(a[0], a[a.index("--dir") + 1], a[a.index("--slot") + 1] if "--slot" in a else "2330"))
    else: sys.exit(daily(a[0], a[a.index("--slot") + 1] if "--slot" in a else "2330"))
