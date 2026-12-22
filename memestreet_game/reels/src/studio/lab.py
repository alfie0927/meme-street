"""The lab: the 09:00 and 16:00 reels, each one its own invention. The owner, 2026-11-29: "i want these 9am and 4pm reels to be
UNIQUE. like they can be ANYTHING. I WANT YOU TO BE DYNAMIC AND MAKE THEM UNIQUE. they should also be completely different as
that's the whole POINT: to see what style works and gets people to watch. make SURE this time, every time a 9am and 4pm reel is
generated, it's UNIQUELY DIFFERENT to other reels, but make sure the animation is SMOOTH and not jerky. you can do voiceovers,
no voiceover reels or anything. i'm setting you free to make ANYTHING."

How one reel is made:
  1 the brief     the facts it may use (the game, today's 60 days, the revealed charts); every earlier reel (state/lab_ledger.json);
                  what is NOT ALLOWED this time: every device ever used, and the last reels' technique, hook form, music,
                  background, charts and voice; three sparks drawn by lot; what Instagram measured on the earlier ones
  2 the director  Claude Code on the owner's plan, shut in the reel's own folder (it reads and writes there and nowhere else, no
                  shell, no network): invents the reel and writes it as a page (reel.json, scene.js; lab/KIT.md is its manual)
  3 the look      the robot films stills, the first three seconds, the cover and the fastest moment; follows every object, shape
                  and word through every frame (lab/kit.js: anything jerky is named); checks the facts, the bans, the contract
  4 the review    the director is shown its own pictures and the faults, and fixes them (LOOKS rounds at most)
  5 the checker   a second Claude that saw none of the work looks once, as a viewer; what it blocks gets one fix
  6 the film      the real voice if it has one, every frame, the sound, the frame check, the cover's pill, the queue, the ledger

  python3 src/studio/lab.py day <YYYY-MM-DD>              the timer: that day's 09:00, 16:00 and 23:30 (TRIES tries a slot, then empty)
  python3 src/studio/lab.py make <date> <slot> [--now] [--hold] [--formula <dir>]   one reel; --now: it posts at the next queue run instead of
                                                          in the slot; --hold: made and checked, not queued; --formula: a folder with FORMULA.md
                                                          and ref/*.jpg (a reference reel's form and style to follow: lab/formulas/)
  python3 src/studio/lab.py queue <reel dir> <date> <slot> [--now]   queue a held reel
  python3 src/studio/lab.py revise <reel dir> <note file> <date> <slot> [--now] [--hold]   the owner's change to a written reel, then review, film, queue
  python3 src/studio/lab.py build <date> <slot>           write and review one reel into work/lab-<slot>-<date>-now, not filmed
  python3 src/studio/lab.py look <reel dir>               film the stills and run the checks on a reel folder
  python3 src/studio/lab.py finish <reel dir> <date> <slot> [--now]   film and queue a reel folder that passed its look
  python3 src/studio/lab.py board                         every lab reel: what it was, what Instagram measured
  python3 src/studio/lab.py demo                          self-check (no Claude, no browser)
"""
import asyncio, colorsys, datetime, json, os, random, re, shutil, subprocess, sys
# (the voice: make.py's default, the owner's Orbit Notes voice since 2026-12-05)
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); ROOT = os.path.dirname(SRC); EXPL = os.path.join(SRC, "explainer"); LAB = os.path.join(HERE, "lab")
sys.path.insert(0, HERE); sys.path.insert(0, EXPL); sys.path.insert(0, SRC)
import studio as ST
BASE = 100000; LEDGER = os.path.join(ROOT, "state", "lab_ledger.json"); MODEL = os.environ.get("LAB_MODEL", "sonnet"); LOOKS = int(os.environ.get("LAB_LOOKS", "3"))
FORMULAS = {"0900": "story-morning", "1600": "market-machinery", "2330": "trades-daily"}      # (2026-12-06, the owner: "the daily reel should show all peoples trades and where they traded and who won"; the story moves to 9am, about the day before)
#      # (before: 0900 under-the-hood, 2330 story-daily)      # (2026-12-05, the owner: the 16:00 promotes the game, "unique each time"; the daily "should go through the whole story with several stops")
#      # (the owner, 2026-11-30: "now all 9am and 4pm reels and daily reels should run on this formula")
NOT_SHOWN = ["GoPro"]          # (the owner reset the Daily on 2026-11-28 because they "didn't want 'gopro' again"; and on 2026-11-30: switch it out of a lab reel)
SECS = (12, 38); WORDS = (25, 70); LIM = {"secs": SECS, "words": WORDS}; SOUNDS = "pop whoosh swish click tick thud boom snap coin rise riser drop crumble buzz".split()      # (the owner's guide, 2026-12-11: an SFX on every visual event: pop on appear, whoosh on move, click or thud on contact, tick on counters, boom on impact frames)
say = lambda *a: print(datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S"), *a, flush=True)
TECH = {
 "3d-object": "one physical object in a small lit 3D set that changes with the data",
 "3d-pov": "a first-person ride, flight, fall or drive through a 3D world",
 "3d-diorama": "a miniature 3D world seen from above with many small things moving in it",
 "2d-flat": "flat vector shapes on a 2D canvas: bold cut-out motion graphics",
 "kinetic-type": "the words ARE the picture: huge type that moves, splits, stacks, fills the frame",
 "ui-screen": "a fake screen: a phone, a chat, notifications, a search bar, a desktop, a game HUD, a terminal",
 "pixel-art": "low-resolution pixel art: a retro arcade or handheld game",
 "paper-collage": "torn paper, tape, sticky notes, newsprint and photocopy textures, all drawn in code",
 "hand-drawn": "marker, chalk or pencil lines that draw themselves: a whiteboard, a notebook, a blueprint",
 "data-art": "the chart itself becomes the picture: a skyline, a landscape, rings, dots, bars with a life of their own",
 "physics": "many bodies pouring, stacking, sorting or bouncing (worked out in closed form, never simulated frame to frame)",
 "neon-vector": "glowing line art on dark: arcade vectors, an oscilloscope, a radar, synthwave",
}
HOOKF = ["first-person stunt (I did X with $100,000)", "pov (you are inside it)", "a dare to the viewer", "a guess the viewer makes before the answer", "a flat claim that sounds wrong",
         "a clock or countdown", "versus: two things side by side", "how it works in N seconds", "a person's story", "a ranking or a list", "a satisfying process to watch finish", "a game the viewer plays along with"]
SPARKS = ("an hourglass, a thermometer, a fuel gauge, a battery icon, a loading bar, a lift between floors, a diver's depth gauge, a mountain climb, a rocket's altitude, a tug of war, "
          "a pair of scales, a piggy bank, a slot machine, a marble run, falling blocks, a snake game, a claw machine, pinball, a tower of wooden blocks, dominoes, a plant growing, a candle, "
          "a bathtub filling, a vending machine, a jukebox, a weather forecast, a sports commentary, a museum label, a courtroom, a cooking recipe, a boarding pass, a train departure board, "
          "a taxi meter, a parking meter, a heart monitor, a seismograph, a tide table, a lighthouse, a submarine, an ant farm, a beehive, a fish tank, a snow globe, a kite, a paper plane, "
          "a yo-yo, a skate ramp, a ski jump, a trampoline, a diving board, a climbing wall, a zip line, a drawbridge, a canal lock, a dam, a windmill, a sundial, a metronome, a piano roll, "
          "an equaliser, a vinyl record, a cassette tape, a film strip, a flip book, a pop-up book, an advent calendar, a scratch card, a fortune cookie, a magic 8 ball, a compass, "
          "a treasure map, a maze, a jigsaw, a crossword, a chess clock, a dartboard, a bowling lane, a golf putt, a penalty kick, a speedometer, a tachometer, "
          "an odometer, a satellite orbit, a telescope, a microscope, a petri dish, a test tube rack, a periodic table, a blueprint, a city skyline, a subway map, a lift shaft, "
          "a construction crane, a demolition, a garden hose, a kettle, a toaster, a washing machine, a fridge door, a shopping receipt, a price tag gun, a cash register, a bank vault, "
          "a safe's dial, a keypad, a padlock, a text thread with a parent, a voicemail, a phone's lock screen, a browser history, a search autocomplete, a spreadsheet, a progress report card").split(", ")
SEED = [   # the reels made before the lab: their devices are never made again
 {"date": "2026-11-22", "slot": "seed", "title": "the studio's sample reels (shown to the owner, not posted)", "concept": {"device": "a rope pulled between buyers and sellers; lanes of a race between stocks; a ride along the chart", "nouns": ["race", "lane", "ride"], "technique": "2d-flat", "voice": "narrator", "hook_form": "versus: two things side by side", "bg": "#0b0b12", "font": "Montserrat"}},
 {"date": "2026-11-23", "slot": "seed", "title": "the 3D story explainer of the day's chart", "concept": {"device": "toy figures in a 3D town act out a company's story", "nouns": ["town", "figure", "factory"], "technique": "3d-diorama", "voice": "narrator", "hook_form": "a person's story", "bg": "#5aa9e6", "font": "Montserrat"}},
 {"date": "2026-11-26", "slot": "seed", "title": "chat story", "concept": {"device": "a text-message thread between two friends about a stock", "nouns": ["chat", "message", "bubble"], "technique": "ui-screen", "voice": "none", "hook_form": "a person's story", "bg": "#0b0d14", "font": "Montserrat"}},
 {"date": "2026-11-26", "slot": "seed", "title": "higher or lower", "concept": {"device": "a game-show quiz: will the line go higher or lower", "nouns": ["quiz", "gameshow"], "technique": "2d-flat", "voice": "none", "hook_form": "a game the viewer plays along with", "bg": "#1b1464", "font": "Montserrat"}},
 {"date": "2026-11-26", "slot": "seed", "title": "the pause challenge", "concept": {"device": "a recording of the real game frozen: pause, buy or short", "nouns": ["pause", "recording"], "technique": "ui-screen", "voice": "none", "hook_form": "a dare to the viewer", "bg": "#0b0d14", "font": "Montserrat"}},
 {"date": "2026-11-27", "slot": "seed", "title": "watch my $1,000 burn", "concept": {"device": "a stack of banknotes on a table that grows and burns", "nouns": ["cash", "banknote", "stack", "fire"], "technique": "3d-object", "voice": "none", "hook_form": "first-person stunt (I did X with $100,000)", "bg": "#120d0a", "font": "Montserrat"}},
 {"date": "2026-11-27", "slot": "seed", "title": "you bought at the top", "concept": {"device": "the chart as a rollercoaster ridden in first person", "nouns": ["rollercoaster", "coaster", "track"], "technique": "3d-pov", "voice": "none", "hook_form": "pov (you are inside it)", "bg": "#7fb6ff", "font": "Montserrat"}},
 {"date": "2026-11-28", "slot": "seed", "title": "your money (the daily's style)", "concept": {"device": "a kinetic collage: a live money counter, receipts, notifications, a newspaper clipping, a gauge, a face-off", "nouns": ["receipt", "notification", "newspaper", "gauge", "counter"], "technique": "kinetic-type", "voice": "narrator", "hook_form": "a flat claim that sounds wrong", "bg": "#0b0b12", "font": "Montserrat"}},
 {"date": "2026-11-29", "slot": "seed", "title": "I tied $100,000 to a balloon", "music": "Secret Garden", "concept": {"device": "a hot-air balloon whose height is the money", "nouns": ["balloon", "basket", "cloud"], "technique": "3d-object", "voice": "none", "hook_form": "first-person stunt (I did X with $100,000)", "bg": "#6fb0ff", "font": "Montserrat", "charts": ["Express"]}},
 {"date": "2026-11-29", "slot": "seed", "title": "I froze $100,000 in this stock", "music": "The Snail", "concept": {"device": "a block of ice with cash inside that melts under a heat lamp", "nouns": ["ice", "lamp", "puddle"], "technique": "3d-object", "voice": "none", "hook_form": "first-person stunt (I did X with $100,000)", "bg": "#1f8a8a", "font": "Montserrat", "charts": ["Nokia"]}},
]
OWNER = ('"i want these 9am and 4pm reels to be UNIQUE. like they can be ANYTHING... they should also be completely different as that\'s the whole POINT: to see what style works and gets '
         'people to watch... make sure the animation is SMOOTH and not jerky. you can do voiceovers, no voiceover reels or anything. i\'m setting you free to make ANYTHING."')


# ---------------------------------------------------------------- the ledger, and what is not allowed this time
def use(d):
    """The limits of the reel in folder d: its formula's (limits.json), or the lab's own."""
    try: f = json.load(open(os.path.join(d, "lab.json"))).get("limits") or {}
    except (OSError, ValueError): f = {}
    LIM["secs"] = tuple(f.get("secs") or SECS); LIM["words"] = tuple(f.get("words") or WORDS); LIM["music"] = f.get("music"); LIM["vary"] = f.get("vary")
    for k in ("ask", "pill", "literal", "twin"): LIM[k] = f.get(k)          # (the last spoken line; the cover's pill; a true story, or a deal told twice: neither has a "device" that must be new)
    LIM["trials"] = f.get("trials", True); LIM["day"] = int(f.get("day") or 0)      # ("trials": false posts it on the grid at once; "day": -1 tells the story of the day before)      # (a formula's own track: its reels share one sound; "vary": its look changes every reel, as the lab's own does)


def ledger():
    return SEED + (json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else [])


norm = lambda s: re.sub(r"(es|s)$", "", re.sub(r"[^a-z]", "", str(s).lower()))


def family(hexcol):
    """A background's colour family: dark, light, or one of six hues. Two reels in a row never share one."""
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", str(hexcol or "").strip())
    if not m: return None
    r, g, b = (int(m[1][i:i + 2], 16) / 255 for i in (0, 2, 4)); h, l, s = colorsys.rgb_to_hls(r, g, b)
    if l < .2: return "dark"
    if l > .82 or s < .12: return "light" if l > .5 else "dark"
    return ("red", "yellow", "green", "cyan", "blue", "magenta")[int(((h * 360 + 30) % 360) // 60)]


STOP = set("a an the and or but of to in on at for with by from is are was were be been it its this that these those your you yours their his her as into than then so if not no nor can could would should will just only very more most how why what when where who which does do did really one two".split())


def story_overlap(a, b):
    """How much two one-line stories share: their content words (lowercase, singular, no small words), as a share of the shorter."""
    w = lambda x: {norm(t) for t in re.findall(r"[a-z%]+|\d+", str(x or "").lower()) if t not in STOP and len(t) > 2}
    A, B_ = w(a), w(b)
    return len(A & B_) / max(1, min(len(A), len(B_))) if A and B_ else 0.0


def bans(L):
    C = [e.get("concept") or {} for e in L]; last = lambda k, n: [c.get(k) for c in C[-n:] if c.get(k)]
    return {"nouns": sorted({norm(n) for c in C for n in c.get("nouns") or []} - {""}), "technique": last("technique", 4), "hook_form": last("hook_form", 3),
            "bg": [f for f in (family(c.get("bg")) for c in C[-2:]) if f], "music": [e.get("music") for e in L[-6:] if e.get("music")],
            "charts": [] if LIM.get("literal") else sorted({n for c in C[-3:] for n in c.get("charts") or [] if n != "today"}),
            "voice": C[-1].get("voice") if len(C) >= 3 and C[-1].get("voice") == C[-2].get("voice") == C[-3].get("voice") else None}


def clash(noun, banned):
    n = norm(noun); return next((b for b in banned if n and (n == b or (len(n) >= 5 and len(b) >= 5 and (n in b or b in n)))), None)


def hook_faults(a, code):
    """The reel's opening (since 2026-12-11 each slot's trial is a reel of its own, so one opening): hooks[0] = {"say": the first
    sentence, "text": the words on frame 0, "caption": the caption's first line}. -> [fault]"""
    if not a.get("say"): return []
    H = a.get("hooks") or []
    if not H or not isinstance(H[0], dict) or not str(H[0].get("say") or "").strip() or not str(H[0].get("text") or "").strip():
        return ["reel.json needs \"hooks\": [{\"say\": the first sentence, \"text\": the words on frame 0, \"caption\": the first line of the caption}]"]
    F = []
    if H[0]["say"].strip() != str(a["say"][0]).strip(): F.append("hooks[0].say is not the reel's first sentence word for word")
    if len(str(H[0]["text"]).split()) > 6: F.append("the frame-0 text is over six words")
    return F


# ---------------------------------------------------------------- the playbook's duplicate gate (section 6.7)
# (the owner, 2026-12-11: Instagram warned "looks like something you've shared before" on Trial Reels that were the main film with
# a new opening, zoom and grade. The playbook: never post variants; a post whose frames match an earlier one is refused.)
def fingerprint(mp4):
    """frame 0 and 8 evenly spaced frames ((k + .5) / 8 of the length), each a 64-bit dHash (grey, 9x8, a bit = pixel > its right neighbour)."""
    import numpy as np
    T = probe_secs(mp4); H = []
    for t in [0] + [T * (k + .5) / 8 for k in range(8)]:
        r = subprocess.run([ST.FFMPEG, "-v", "error", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-vf", "scale=9:8:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        a = np.frombuffer(r[:72], np.uint8).reshape(8, 9).astype(int) if len(r) >= 72 else np.zeros((8, 9), int)
        H.append(int("".join("1" if x else "0" for x in (a[:, :8] > a[:, 1:]).ravel()), 2))
    return H


def probe_secs(mp4):
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", subprocess.run([ST.FFMPEG, "-i", mp4], capture_output=True, text=True).stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def same_as(H, G):
    """The playbook's rule: 3 or more of the 8 frames within 10 bits of the same frames of an earlier post, or frame 0 within 6."""
    ham = lambda x, y: bin(x ^ y).count("1")
    return ham(H[0], G[0]) <= 6 or sum(ham(x, y) <= 10 for x, y in zip(H[1:], G[1:])) >= 3


def dup_faults(mp4, days=60):
    """-> [fault] when the film matches a reel queued or posted in the last `days` days (queue/*/reel.mp4; each one's fingerprint kept in fp.json)."""
    import glob, time
    H = fingerprint(mp4); F = []
    for q in sorted(glob.glob(os.path.join(ROOT, "queue", "*", "reel.mp4"))):
        if time.time() - os.path.getmtime(q) > days * 86400 or os.path.abspath(q) == os.path.abspath(mp4): continue
        fp = os.path.join(os.path.dirname(q), "fp.json")
        try: G = json.load(open(fp))
        except Exception: G = fingerprint(q); json.dump(G, open(fp, "w"))
        if same_as(H, G): F.append(f"the film looks like {os.path.basename(os.path.dirname(q))}, already queued or posted (Instagram would call it shared before)")
    return F


def concept_faults(a, L, tracks, formula=False):
    """The reel.json the director wrote against the bans (with a formula, the formula sets the technique and the hook form). -> [fault]"""
    c = a.get("concept") or {}; B = bans(L); F = []
    fx = formula and not LIM.get("vary")               # (a formula that varies keeps the lab's bans on technique, hook, font, colour and voice)
    for k in ("device", "nouns", "technique", "voice", "hook_form", "hook_text", "bg", "why_new", "story"):
        if not c.get(k): F.append(f'reel.json concept has no "{k}"')
    if F: return F
    same = [e for e in L if story_overlap(c["story"], (e.get("concept") or {}).get("story") or e.get("title")) >= .45]
    if same: F.append("this story was told before: \"" + str((same[-1].get("concept") or {}).get("story") or same[-1].get("title")) + "\". Explain a DIFFERENT idea, not the same one from a new angle")
    hit = sorted({f"{n} (like the earlier reels' {clash(n, B['nouns'])})" for n in c["nouns"] if clash(n, B["nouns"])})
    if hit and not (LIM.get("literal") or LIM.get("twin")): F.append("this device was made before: " + ", ".join(hit) + ". Invent a different central picture")
    if c["technique"] in B["technique"] and not fx: F.append(f"the technique {c['technique']} was used by one of the last four reels: pick another (not {', '.join(B['technique'])})")
    if c["hook_form"] in B["hook_form"] and not fx: F.append("this hook form opened one of the last three reels: open another way")
    if not family(c["bg"]): F.append('concept.bg is a colour like "#1f8a8a"')
    elif family(c["bg"]) in B["bg"] and not fx: F.append(f"the background is {family(c['bg'])}, like one of the last two reels ({', '.join(B['bg'])}): choose another colour world")
    if c["voice"] not in ("none", "narrator"): F.append('concept.voice is "none" or "narrator"')
    elif B["voice"] == c["voice"] and not formula: F.append(f'the last three reels were all voice "{c["voice"]}": this one is the other')
    used = [n for n in c.get("charts") or [] if n in B["charts"]]
    if used: F.append("these charts were used by the last three reels: " + ", ".join(used) + ". Use another, or none")
    if (c["voice"] == "narrator") != bool(a.get("say")): F.append('"say" holds the narrator\'s sentences when concept.voice is "narrator", and is [] when it is "none"')
    if not a.get("music") or (tracks and a["music"] not in tracks): F.append("music is one of: " + ", ".join(tracks))
    elif LIM.get("music") and formula:
        M_ = LIM["music"] if isinstance(LIM["music"], list) else [LIM["music"]]
        if a["music"] not in M_: F.append(f"the music {a['music']} is not allowed here: choose one of these for this formula: " + ", ".join(M_))
        elif len(M_) > 1 and a["music"] in B["music"][-1:]: F.append(f"the track {a['music']} was on the last reel: pick another of " + ", ".join(M_))
    elif a["music"] in B["music"]: F.append(f"the track {a['music']} was on one of the last six reels: pick another")
    for k in ("title", "caption"):
        if not str(a.get(k) or "").strip(): F.append(f"reel.json has no {k}")
    if formula and len(str(a.get("title") or "")) > 60: F.append(f"the title is {len(str(a.get('title')))} characters: under 60, the subject first, then the hook")
    n = sum(len(str(s).split()) for s in a.get("say") or [])
    (w0, w1), (s0, s1) = LIM["words"], LIM["secs"]
    if a.get("say") and not w0 <= n <= w1: F.append(f"the narrator says {n} words: {w0} to {w1}")
    if not a.get("say") and not s0 <= float(a.get("T") or 0) <= s1 - 8: F.append(f'a silent reel gives its length "T": {s0} to {s1 - 8} seconds')
    return F


# ---------------------------------------------------------------- the facts
def traders(date, P, H=60, path=None):
    """Today's board with every trade, for the 23:30 trades reel (the owner, 2026-12-05: "shows where people's trades are, who did
    the best, and where they placed their trades"; "use the house traders names in the reel too"). Read from the site's own state
    file on this box, never the public API (a trade's price would give away the live chart). Visitors are left out (no name).
    -> [{name, return_pct, end_value, trades: [{day, action, price}]}], best first; [] when the file is missing or is another day."""
    try: d = json.load(open(path or os.environ.get("MS_STATE", "/opt/memestreet/data/state.json"), encoding="utf-8"))["daily_game"]
    except Exception: return []
    if d.get("day") != (datetime.date.fromisoformat(date) - datetime.date(1970, 1, 1)).days: return []
    k = (d["chart"].get("real") or {}).get("k", 1); out = []
    for x in d.get("plays", {}).values():
        if not x.get("done") or not x.get("name"): continue
        tr = [{"day": i - (H - 1), "action": a, "price": round(pr * k, 2)} for i, a, pr, _ in sorted(x["trades"]) if 0 <= i - (H - 1) < len(P)]
        out.append({"name": x["name"], "return_pct": round(100 * x["ret"], 2), "end_value": round(BASE * (1 + x["ret"])), "trades": tr})
    return sorted(out, key=lambda r: -r["return_pct"])


def span(r, n):
    """What one price of a chart covers: the Daily's candles are one day, two days or a week. (2026-12-22: every chart said "trading_days: 120", so two
    reels called 240 trading days "120 days".)"""
    tf = str(r.get("tf") or "1 day"); k = {"1 day": 1, "2 days": 2, "1 week": 5}.get(tf)
    return {"candles": n, "one_candle_is": {"1 day": "1 trading day", "2 days": "2 trading days", "1 week": "1 week (5 trading days)"}.get(tf, tf), **({"trading_days": n * k} if k else {})}


def unit_faults(texts, chart):
    """A count of days said about a chart whose candles are longer than a day. -> [fault]"""
    if not chart or chart.get("one_candle_is", "1 trading day") == "1 trading day": return []
    n = r"(?:\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|sixty)"; ok = {str(chart.get("trading_days")), "two" if chart["one_candle_is"].startswith("2") else "five"}
    hit = [m[0] for t in texts for m in re.finditer(rf"\b(?:day ({n})|({n}) (?:\w+ )?days?)\b", str(t or ""), re.I) if (m[1] or m[2]).lower() not in ok]
    return [f"CHECK THE DAYS ({', '.join(dict.fromkeys(hit))}): one candle of {chart['company']} is {chart['one_candle_is']}, so {chart['candles']} candles are {chart.get('trading_days')} trading days. Count candles x that, use the dates, or say how long it really was"] if hit else []


def pack(date, reveal=False):
    """What a lab reel may use: the game's rules, today's Daily number and its 60 days BEFORE the game (never what comes next,
    never its name), and the charts already revealed in the past two weeks with what $100,000 became in each."""
    import daily as D
    f = os.path.join(ROOT, "data", f"{date}.json")
    if not os.path.exists(f): subprocess.run([sys.executable, os.path.join(SRC, "fetch.py"), f], cwd=ROOT, check=True)
    d = json.load(open(f, encoding="utf-8")); g = d.get("game") or {}; rv = g.get("real") or {}; H = g.get("history", 60)
    charts = []
    for k in range(1, 15):
        dd = (datetime.date.fromisoformat(date) - datetime.timedelta(days=k)).isoformat(); p = os.path.join(ROOT, "data", f"{dd}.json")
        try: x = json.load(open(p, encoding="utf-8")); gx = x["game"]; r = gx["real"]; Hx = gx.get("history", 60); P = [round(c[3] * r["k"], 3) for c in gx["candles"][Hx - 1:]]
        except Exception: continue          # (no file, or a model chart: not a real stock)
        mt = D.money_table(P); about = None; rf = p.replace(".json", ".research.json")
        if os.path.exists(rf):
            try: about = (json.load(open(rf, encoding="utf-8")).get("company") or None)
            except Exception: pass
        if any(x.lower() in r["name"].lower() for x in NOT_SHOWN): continue
        charts.append({"company": r["name"].split(" (")[0], "what_it_is": about or (re.search(r"\((.+)\)", r["name"]) or [None, None])[1], "daily_number": x.get("number"), "window": [r["start"], r["end"]], **span(r, len(P) - 1),
                       "your_100000": {"peak": mt["peak"]["value"], "peak_day": P.index(max(P)), "low": mt["low"]["value"], "low_day": P.index(min(P)), "end": mt["end"], "change_pct": mt["change_pct"]}, "prices": P})
    today = {"daily_number": d.get("number"), "date": date, "history_60_days": [round(c[3] * rv.get("k", 1), 2) for c in (g.get("candles") or [])[:H]],
             "note": "today's mystery chart, live now: only these 60 days BEFORE the game may be shown; what it does next and its name are never shown or guessed"}
    if reveal:              # (the 23:30 daily: the answer, half an hour before the next chart)
        import make as M, daily as D
        st = M.day_story(date, f); P = st["chart"]; mt = D.money_table(P)
        today.update(note="today's mystery chart, REVEALED in this reel (it posts at 23:30 UTC, half an hour before the next chart)",
                     revealed={"company": st["stock"]["name"].split(" (")[0], "ticker": st["stock"]["ticker"], "window": [st["stock"]["start"], st["stock"]["end"]], **span(rv, len(P) - 1), "prices": P,
                               "your_100000": {"peak": mt["peak"]["value"], "peak_day": P.index(max(P)), "low": mt["low"]["value"], "low_day": P.index(min(P)), "end": mt["end"], "change_pct": mt["change_pct"]},
                               "by_month": st["prices"], "research": st["research"], "sources": st.get("sources", [])})
        today["board"] = traders(date, P); today["board_note"] = ("everyone who finished today's chart: their name, their return, what $100,000 became, and each trade "
            "(day = the candle's number, the index in revealed.prices: a candle may be longer than a day, see revealed.one_candle_is; action = buy / sell / short / cover, price). Names are shown as they are on the site's board.")
    return {"game": {"site": "memestreet.net", "practice_cash": BASE, "days_shown_first": 60, "days_you_trade": 120, "minutes": 2, "you_can": "buy, sell, short", "new_chart": "every midnight UTC",
                     "name": "hidden until the round ends", "money": "practice money, never real", "price": "free, no account, no app", "streak": "one for every day played in a row"},
            "today": today,
            "charts": charts}


def numbers_ok(texts, code, pk):
    """Every figure typed into the post's words, and every dollar amount typed into the page, is a real one. -> [fault]"""
    rev = pk["today"].get("revealed"); charts = pk["charts"] + ([rev] if rev else [])
    vals = [BASE * p / c["prices"][0] for c in charts for p in c["prices"]]; raw = {f"{p:g}" for c in charts for p in c["prices"]} | {f"{p:g}" for p in pk["today"]["history_60_days"]}
    for b in pk["today"].get("board") or []:                                  # (the traders' own results and trades)
        vals.append(b["end_value"]); raw |= {f"{t['price']:g}" for t in b["trades"]} | {f"{len(b['trades'])}"}
    if pk["today"].get("board"): raw.add(str(len(pk["today"]["board"])))
    if rev: raw |= {m.replace(",", "").rstrip(",.") for m in re.findall(r"\d[\d,]*(?:\.\d+)?", json.dumps([rev["research"], rev["by_month"], rev["window"]]))}      # (the researched figures)
    free = set(re.findall(r"\d+", json.dumps(pk["game"]))) | {str(c["daily_number"]) for c in pk["charts"]} | {str(pk["today"]["daily_number"]), str(BASE), "100", "24", "7", "30"} | {str(c.get(k)) for c in charts for k in ("trading_days", "candles")}
    def fine(x):
        v = x.replace(",", ""); f = float(v)
        if v in free or v.rstrip("0").rstrip(".") in raw or f <= 12 or 1990 <= f <= 2035: return True
        for a in vals:
            for b in (a, abs(a - BASE)):                                          # what the money was, or what was won or lost
                if abs(f - b) <= max(2, b * .004) or abs(f - b / 1000) <= max(.6, b / 1000 * .01): return True      # ($318,653, or 319 for $319K)
            if abs(f - abs(a / BASE - 1) * 100) < 1.01 or abs(f - a / BASE) < .06: return True                      # (a percent of it, or 3.2 times)
        return False
    seen = [x for t in texts for x in re.findall(r"\d[\d,]*(?:\.\d+)?", str(t))] + [m for m in re.findall(r"\$(\d[\d,]*(?:\.\d+)?)", code)]
    bad = sorted({x.rstrip(",.") for x in seen if x.rstrip(",.") and not fine(x.rstrip(",."))})
    return [f"these figures are not real ones from data.json: {', '.join(bad[:8])}. Never type a stock's figure: compute it from R.data in the page (KIT.money), and in the caption use only the tables' own values"] if bad else []


# ---------------------------------------------------------------- the brief
def worked(L):
    """What Instagram measured on the lab's own reels, best hold first."""
    try: led = json.load(open(os.path.join(ROOT, "state", "reel_ledger.json"), encoding="utf-8"))
    except Exception: return ""
    led = led.get("rows", led) if isinstance(led, dict) else led          # (the rows sit under "rows": until 2026-12-21 this section was always empty)
    by = {str(r.get("slot")): r for r in (led.values() if isinstance(led, dict) else led) if isinstance(r, dict)}; rows = []
    for e in {str(e.get("slot")): e for e in L if not e.get("trial_of")}.values():
        r = by.get(str(e.get("slot")))
        if r and r.get("hold") is not None: rows.append((r["hold"], f"- hold {r['hold']}%, watched {r.get('watch_s')} s of {e.get('T')}, views {r.get('views')}: {(e.get('concept') or {}).get('device')} | {(e.get('concept') or {}).get('technique')}, voice {(e.get('concept') or {}).get('voice')}, opened \"{(e.get('concept') or {}).get('hook_text')}\""))
    rows.sort(key=lambda x: -x[0])
    return ("WHAT INSTAGRAM MEASURED ON THE EARLIER LAB REELS (hold = % still watching after 3 seconds; the account's median is 52; no reel under 64% has ever passed 700 views, and those that did were watched 12 s or more). Learn from the first frames of the best; "
            "their devices stay forbidden:\n" + "\n".join(r for _, r in rows[:8]) + ("\nThe worst (do not repeat what they did):\n" + "\n".join(r for _, r in rows[-6:]) if len(rows) > 13 else "")) if rows else ""


def brief(date, slot, pk, L, tracks, attempt=0, formula=None):
    B = bans(L); rng = random.Random(f"{date}{slot}{attempt}"); free = [s for s in SPARKS if not any(clash(w, B["nouns"]) for w in s.split())]
    told = "\n".join(f"- {(e.get('concept') or {}).get('story') or e.get('title')}" for e in L if e.get("slot") != "seed")
    lines = "\n".join(f"- {e['date']} {e.get('slot', '')}: {(e.get('concept') or {}).get('device')} | {(e.get('concept') or {}).get('technique')} | voice {(e.get('concept') or {}).get('voice')} | {(e.get('concept') or {}).get('hook_form')} | {family((e.get('concept') or {}).get('bg'))}" for e in L[-60:])
    w = worked(L)
    try: import demand as DM; dm = DM.table()
    except Exception: dm = ""
    return (f"# The brief: Meme Street lab reel for {date} {slot[:2]}:{slot[2:]} UTC\n\n"
            "Meme Street (memestreet.net) is a free daily game: one REAL stock chart with its name hidden, $100,000 of practice money, two minutes to trade it "
            "(buy, sell, short) while 120 days print, then the name is revealed. A new chart every midnight.\n\n"
            "## The job\nOne short vertical video (" + (f"{LIM['secs'][0]} to {LIM['secs'][1] - 4} seconds, {LIM['words'][0]} to {LIM['words'][1]} spoken words if narrated" if LIM["secs"] != SECS else "12 to 30 seconds") + ") that makes a stranger who is scrolling stop, watch to the end, and want to play today's chart. "
            + (f"It tells ONE true story about {((pk['today'].get('revealed') or {}).get('company'))}, the stock of the day before (`today.revealed` and its `research`), as FORMULA.md says; no other company, no lesson about charts.\n\n" if LIM.get("literal") and pk["today"].get("revealed") else "It may be about anything that belongs to the game: money, nerve, charts, a past chart's true story, how a round feels, today's chart as a teaser. It is an experiment: "
            "the account posts two of these a day to learn which KIND of reel people watch, so each must be a different kind.\n\n") +
            f"The owner's words: {OWNER}\n\n"
            "## It must be unlike every reel before it\nEvery earlier reel (device | technique | voice | hook form | background):\n" + lines + "\n\n"
            "## The story must be new too\nEvery story the earlier reels told (never tell one of these again, and never the same IDEA from another angle: "
            "'down 50% then up 50% leaves you down 25%' and 'a 47% loss needs an 88% gain' are ONE idea, the maths of recovering a loss):\n" + (told or "- (none yet)") + "\n\n"
            "NOT ALLOWED this time (the robot checks):\n"
            + ("" if LIM.get("literal") or LIM.get("twin") else f"- any device, object or scene above, or a cousin of one. Things already used: {', '.join(B['nouns'])}.\n") +
            (f"- technique: {', '.join(B['technique']) or 'none banned'}.\n- hook form: {'; '.join(B['hook_form']) or 'none banned'}.\n" if not formula or LIM.get("vary") else "") +
            (f"- background colour family: {', '.join(B['bg']) or 'none banned'} (families: dark, light, red, yellow, green, cyan, blue, magenta).\n" if not formula or LIM.get("vary") else "") +
            (f"- any music except these, the formula's own tracks (choose one of them): {LIM['music'] if isinstance(LIM['music'], str) else ', '.join(LIM['music'])} (real instruments; never a comedy or cartoon track).\n" if formula and LIM.get("music") else f"- music: {', '.join(B['music']) or 'none banned'}.\n") + f"\n- charts: {', '.join(B['charts']) or 'none banned'}.\n" + (f"- voice \"{B['voice']}\" (three in a row already).\n" if B["voice"] and not formula else "") +
            ("\n## THE FORMULA FOR THIS REEL (the owner chose it: follow its beats; the look is NEW every time, so the bans above all apply; read FORMULA.md)\n" if formula and LIM.get("vary") else "") +
            ("\n## THE FORMULA FOR THIS REEL (the owner chose it: follow its beats and its animation style; it decides the technique and the hook form, "
             "everything else above still applies)\nRead FORMULA.md, then LOOK at every picture in ref/ (frames of the reference reel, by second). Copy the form, the pacing, "
             "the look and the caption style; never its character, its world, its words or its claims.\n" if formula and not LIM.get("vary") else "") +
            "\nDifferent means a stranger shown this reel and any earlier one would say two different people made them: another idea, another look, another rhythm, another sound.\n\n"
            "Techniques to choose from (or name a new one):\n" + "\n".join(f"- {k}: {v}" for k, v in TECH.items()) + "\n\nHook forms: " + "; ".join(HOOKF) + ".\n\n"
            + ("" if LIM.get("literal") or LIM.get("twin") else f"Three sparks drawn by lot for this reel (use one, cross two, or beat them all with your own): {'; '.join(rng.sample(free, 3))}.\n\n") +
            "Music tracks: " + ", ".join(tracks) + ".\n\n" + (w + "\n\n" if w else "") + (lessons() + "\n\n" if lessons() else "") + (dm + "\n\n" if dm else "") +
            "## The facts (data.json; the page gets the same as R.data)\n" + (f"- {pk['today']['note']}\n" if LIM.get("literal") and pk["today"].get("note") else "") +
            "- `game`: the only claims you may make about Meme Street.\n- `today`: today's chart. Only its 60 days before the game. Never its name, never what it does next.\n"
            "- `charts`: revealed charts (company, what it is, dates, `prices`: day 0 is the day the game began, and `your_100000`: what $100,000 became). One price is one CANDLE, and `one_candle_is` says how long that is: never call candles days unless it is 1 trading day. A past company may be named.\n"
            "Every figure on screen, spoken or in the caption comes from these, computed by the page from `R.data` (never typed). No invented players, results, quotes, reviews or events. "
            "A company is described only by what it plainly is.\n\n"
            "## What a good one does\n"
            "- Frame 0: one striking picture a stranger recognises, already moving, with 2 to 6 huge words that say what this is. The first 3 seconds decide everything.\n"
            "- The first sentence is a rule, a dare or a guess that needs no market knowledge, or one act you can see; never results, a headline or a date. What it names HAPPENS on screen while it is said, large, from frame 0 (things fall, fill, run, get hit): an object that only sways under a title is a fail. One number or one path runs through the whole reel, and its outcome waits for the last quarter. (Both reels that passed 1,000 views did this; none of the still ones did.)\n"
            "- The words on frame 0 ASK; they never tell the outcome. \"WHO KEEPS THE EXTRA $5?\" keeps a stranger; \"SOLD FOR $5. RESOLD FOR $10.\" has already ended the reel.\n"
            "- Shots, not one set: the camera goes close on whoever acts (two people fill the width), wide when all matter, and a new framing at least every second sentence. A reel seen in one framing from start to end is a fail.\n"
            "- People have faces: eyes, a mouth and brows that change when they win, lose or are cheated. A blank head is a fail.\n"
            "- Every line of a headline sits inside its plate with clear space above and below.\n"
            "- One idea, shown, not explained. The picture changes all the time; the viewer always has something to wait for (a number rising, a thing about to break, an answer).\n"
            "- It ends by sending them to play: the last spoken line is \"" + (LIM.get("ask") or ASK) + "\", with \"memestreet.net\" and \"LINK IN BIO\" on screen" + ("" if LIM.get("ask") else ", over a card where `today.history_60_days` draws itself with a \"?\" where the next day would be and two buttons, UP and DOWN,") + " for the last 2 seconds or more (a caption link cannot be tapped on Instagram; the bio's can: the owner, 2026-12-04); then one short line loops back into the hook over the opening shot (GUIDE.md).\n"
            "- Polish: lighting, depth, colour, small secondary motion, an SFX on every visual event (GUIDE 4.7). It should look made by a studio, not a template.\n\n"
            "## What to write\nRead KIT.md first (the contract, the kit, the smoothness rule, the frame, the sound, the files), then GUIDE.md (the owner's reel-making method: beat sheet, density, clarity, the loop; its overrides at the top win). "
            "Write the beat sheet and the scene plan with its scene table into `plan.md` before any code. Then write `reel.json` and `scene.js` "
            "(and edit `index.html` only if you need HTML or CSS of your own). You cannot run anything: when you stop, the robot films stills and shows them to you, with its checks.\n")


def trial_note(date, slot, L):
    """The brief's last section for a slot's Trial Reel (the owner, 2026-12-11: one distinct trial a slot, never a variant)."""
    m = next((e for e in reversed(L) if str(e.get("slot", "")).startswith(f"{date}T{slot}") and not e.get("trial_of")), {}); c = m.get("concept") or {}
    return ("\n## THIS IS THE SLOT'S TRIAL REEL (strangers only; it tests a different reel against the main one)\n"
            f"Today's main reel for this slot: \"{m.get('title')}\", about: {c.get('story')}; device: {c.get('device')}; music: {m.get('music')}.\n"
            "Make a DIFFERENT reel on the same subject (GUIDE 6.6 and 6.7): another question for the title, its own beat sheet, structure, payoff and first frame, "
            "another look, another track. It must not look or sound like the main reel: a robot compares the frames of the two films and refuses one that matches.\n")


def director():
    return ("You are the director and animator of one short vertical video for Meme Street. Everything you make is code: a web page that a robot films frame by frame. "
            "You have complete freedom of idea, look and sound, and three rules that are never broken: it is unlike every reel before it; every motion glides; every number is true. "
            "You work in the current folder only. You are judged on the finished picture, so be ambitious in the idea and exact in the craft.\n\n"
            "THE HOOK (principles for the first three seconds; the forms are free, the reasons are not):\n" + open(os.path.join(HERE, "HOOKS.md"), encoding="utf-8").read())


# ---------------------------------------------------------------- the folder
def tracks():
    try: import make as M; return [t["title"] for t in json.load(open(os.path.join(M.MUSIC_DIR, "tracks.json"), encoding="utf-8")) if not t.get("credit") and os.path.exists(os.path.join(M.MUSIC_DIR, t["file"]))]
    except Exception: return []


def setup(d, date, slot, pk, L, attempt=0, formula=None, trial=False):
    page = os.path.join(d, "page"); shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.join(page, "vendor"))
    shutil.copytree(os.path.join(LAB, "fonts"), os.path.join(page, "fonts")); shutil.copy(os.path.join(LAB, "kit.js"), page); shutil.copy(os.path.join(LAB, "KIT.md"), page); shutil.copy(os.path.join(LAB, "GUIDE.md"), page)
    shutil.copy(os.path.join(SRC, "oneshot", "vendor", "three.min.js"), os.path.join(page, "vendor")); shutil.copy(os.path.join(HERE, "engines", "hf", "lib", "gsap.min.js"), os.path.join(page, "vendor"))
    faces = "@font-face{font-family:'Archivo';src:url('fonts/Archivo.woff2');font-weight:100 900;font-stretch:62% 125%}\n*{font-family:Archivo,sans-serif !important}"          # (the website's typeface and no other: the owner, 2026-12-22; kit.js does the same for canvas words)
    open(os.path.join(page, "index.html"), "w", encoding="utf-8").write(
        "<!doctype html>\n<html><head><meta charset=\"utf-8\">\n<style>\n" + faces + "\nhtml,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#000}\n</style></head>\n<body>\n"
        "<script src=\"vendor/three.min.js\"></script>\n<script src=\"vendor/gsap.min.js\"></script>\n<script src=\"kit.js\"></script>\n<script src=\"scene.js\"></script>\n</body></html>\n")
    json.dump(pk, open(os.path.join(page, "data.json"), "w", encoding="utf-8"), indent=1); json.dump({"date": date, "slot": slot}, open(os.path.join(d, "lab.json"), "w"))
    if formula:              # a folder holding FORMULA.md and the reference's frames (ref/*.jpg)
        shutil.copy(os.path.join(formula, "FORMULA.md"), os.path.join(page, "FORMULA.md"))
        lim = json.load(open(os.path.join(formula, "limits.json"))) if os.path.exists(os.path.join(formula, "limits.json")) else None
        rf = os.path.join(os.path.dirname(formula.rstrip("/")), (lim or {}).get("ref"), "ref") if (lim or {}).get("ref") else os.path.join(formula, "ref")      # (a formula may share another's frames)
        if os.path.isdir(rf): shutil.copytree(rf, os.path.join(page, "ref"))
        json.dump({"date": date, "slot": slot, "formula": os.path.basename(formula.rstrip("/")), "limits": lim}, open(os.path.join(d, "lab.json"), "w")); use(d)
    if trial: json.dump(dict(json.load(open(os.path.join(d, "lab.json"))), trial=True), open(os.path.join(d, "lab.json"), "w"))
    b = brief(date, slot, pk, L, tracks(), attempt, formula) + (trial_note(date, slot, L) if trial else ""); open(os.path.join(page, "BRIEF.md"), "w", encoding="utf-8").write(b); return b


def compose(d, pk):
    """The director's reel.json -> the studio's (the page, the facts in its props, the voice's sentences)."""
    d = os.path.abspath(d); page = os.path.join(d, "page"); a = json.load(open(os.path.join(page, "reel.json"), encoding="utf-8")); S = [str(s) for s in a.get("say") or [] if str(s).strip()]
    props = dict(a.get("props") or {}, data=pk)
    if not S: props["T"] = float(a.get("T") or 0)
    r = {"name": os.path.basename(d), "slot": json.load(open(os.path.join(d, "lab.json")))["slot"], "engine": "page", "entry": os.path.join(page, "index.html"), "style": "lab: " + str((a.get("concept") or {}).get("device")),
         "title": a.get("title") or "", "say": S, "brands": [], "music": a.get("music"), "caption": a.get("caption"), "cover": {"t": float(a.get("cover_t") or 1.5)}, "tail": 1.4, "props": props, "concept": a.get("concept") or {}}
    json.dump(r, open(os.path.join(d, "reel.json"), "w", encoding="utf-8")); return a, r


def timeline(d, fake=True):
    r = ST.load(d); os.environ.pop("DAILY_DATA", None)
    return ST.voice(d, fake=fake) if r["say"] else ST.silent_timeline(d)


# ---------------------------------------------------------------- the look
def pill(src, dst, number, k=1.0):
    """The cover's pill (the owner, 2026-11-29: "the thumbnail for the 9am and 4pm reels should reference the daily chart in them")."""
    t = f"DAILY CHART #{number}  ·  {LIM.get('pill') or 'LIVE NOW'}"
    subprocess.run([ST.FFMPEG, "-v", "error", "-y", "-i", os.path.abspath(src), "-vf", f"drawtext=fontfile=ArchivoBlack.ttf:text='{t}':fontsize={round(46 * k)}:fontcolor=0x111111:box=1:boxcolor=0xffd23f:boxborderw={round(22 * k)}:x=(w-text_w)/2:y={round(300 * k)}",
                    "-q:v", "2", os.path.abspath(dst)], check=True, cwd=os.path.join(LAB, "fonts"))


async def _look(R, index, out):
    import make as M
    from playwright.async_api import async_playwright
    rep = {"errors": [], "T": R.get("T")}; T = float(R["T"]); shot = lambda pg, f: pg.screenshot(path=os.path.join(out, f), type="jpeg", quality=82)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=M.GL); pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1 / 3); pg.set_default_timeout(180000)
        pg.on("pageerror", lambda e: rep["errors"].append(str(e)[:300])); pg.on("console", lambda m: rep["errors"].append("console: " + m.text[:300]) if m.type == "error" else None)
        try:
            await pg.add_init_script(f"window.__R={json.dumps(R)};window.__Q=0.34;"); await pg.goto("file:///" + index.replace("\\", "/").lstrip("/"))
            if not await pg.evaluate("typeof window.render === 'function' && !!window.ready"): raise RuntimeError("the page does not define window.render and window.ready")
            await pg.evaluate("window.ready"); at = round(T * .37, 2)
            await pg.evaluate("t=>render(t)", at); first = await pg.screenshot(type="png")
            for k in range(12): await pg.evaluate("t=>render(t)", round(T * (k + .5) / 12, 2)); await shot(pg, f"s{k:02d}.jpg")
            for k, t in enumerate((0, .3, .6, 1, 1.5, 2, 2.5, 3)): await pg.evaluate("t=>render(t)", t); await shot(pg, f"h{k:02d}.jpg")
            await pg.evaluate("t=>{window.__coverOn=1;render(t);window.__coverOn=0}", float((R.get("cover") or {}).get("t") or 1.5)); await shot(pg, "cover_raw.jpg")
            await pg.evaluate("t=>render(t)", at); rep["pure"] = (await pg.screenshot(type="png")) == first
            rep["motion"] = await pg.evaluate("KIT.smoothness(window.__R.T)"); f0 = max(0, min(T - .3, rep["motion"]["fastest"]))
            for k in range(8): await pg.evaluate("t=>render(t)", f0 + k / 30); await shot(pg, f"b{k:02d}.jpg")
            rep["events"] = await pg.evaluate("window.__events ? window.__events() : []")
        except Exception as e: rep["errors"].append("the page could not be filmed: " + str(e)[:400])
        await b.close()
    return rep


def polish_faults(m):
    """The probe's finds that a viewer sees as glitches (the owner, 2026-12-01: "sometimes the visuals are a bit glitchy, they should be smooth")."""
    F = [f"WORDS OVER WORDS at {w['t0']}s to {w['t1']}s: \"{w['a']}\" is drawn on top of \"{w['b']}\". At a scene change fade the old words OUT before the new ones come IN (or move one of them); two texts never share a place, not even for a few frames"
         for w in m.get("words") or []]
    F += [f"THE STAGE EMPTIES at {e['t0']}s to {e['t1']}s: almost nothing is drawn, so the cut reads as a pop to a blank screen. Cross-fade scenes over 0.3 to 0.5 s with the NEXT subject already in place (it may grow, but it starts at least half built), never an empty set between them"
          for e in m.get("empty") or []]
    return F


# (the owner, 2026-12-21: "make sure the reel pipeline is fixed, and reels start going out". Most slots from 12 to 21 Dec stayed empty, most of
# them finished reels thrown away for a rule of taste. A SOFT fault still goes to the director in every round; it never empties a slot. Broken things still do.)
SOFT = re.compile(r"are real 3D|density rule|^there is no plan\.md|^TOO BRIGHT|^THE LOOP DOES NOT CLOSE|^THE PICTURE FREEZES|^THE PICTURE IS VIOLENT|the background is |^the technique |"
                  r"^this hook form|^this device was made before|^the music .* is not allowed here|^CHECK THE DAYS|^the track |sounds: the guide puts|^the title is \d+ characters|^the frame-0 text is over|^JERKY|^the narrator says|^the sound peaks")


def hard(F):
    """The faults that may stop a reel: something is broken, wrong or unreadable. The rest are logged. -> [fault]"""
    soft = [f for f in F if SOFT.search(f)]
    if soft: say("let through:", "; ".join(soft)[:400])
    return [f for f in F if not SOFT.search(f)]


ASK = "This is today's mystery stock. Up or down next? Play it free, link in bio."


def look(d, pk):
    """Film the stills, run the probe and the checks. -> (report, faults). Everything the director is shown lands in page/look/."""
    d = os.path.abspath(d); use(d); page = os.path.join(d, "page"); out = os.path.join(page, "look"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out); F = []; rep = {"errors": []}
    try: a, r = compose(d, pk)
    except Exception as e: return rep, [f"reel.json could not be read: {str(e)[:200]}"]
    if not os.path.exists(os.path.join(page, "scene.js")): return rep, ["there is no scene.js"]
    day = json.load(open(os.path.join(d, "lab.json"))).get("date") or "9999"          # (a reel finished days late is compared with the reels before it, not after: 2026-12-15)
    F += concept_faults(a, [e for e in ledger() if e.get("dir") != d and str(e.get("date") or "") <= day], tracks(), formula=bool(json.load(open(os.path.join(d, "lab.json"))).get("formula")))
    code = "".join(open(os.path.join(page, f), encoding="utf-8", errors="ignore").read() for f in os.listdir(page) if f.endswith((".js", ".html")) and f != "kit.js")
    F += numbers_ok([a.get("title"), a.get("caption"), (a.get("concept") or {}).get("hook_text")] + list(a.get("say") or []) + [str(h.get(x) or "") for h in a.get("hooks") or [] if isinstance(h, dict) for x in ("say", "text", "caption")], code, pk)
    F += hook_faults(a, code); rev = pk["today"].get("revealed") or {}; used = (a.get("concept") or {}).get("charts") or []
    about = [c for c in ([rev] if rev else []) + pk["charts"] if any(str(u).lower() in c["company"].lower() or c["company"].lower() in str(u).lower() for u in used if len(str(u)) > 2)]
    F += [x for c in about for x in unit_faults(list(a.get("say") or []) + [a.get("title"), a.get("caption"), (a.get("concept") or {}).get("hook_text")], c)][:1]
    if LIM.get("literal") and rev and rev not in about: F.append(f"this reel is the story of {rev['company']} (today.revealed): tell that company's story from its research, and name it in concept.charts")
    if "memestreet.net" not in code: F.append('the page never shows "memestreet.net": the reel ends on it, large')
    if "link in bio" not in code.lower(): F.append('the page never shows "LINK IN BIO" under memestreet.net at the end (a caption link cannot be tapped)')
    if a.get("say") and "bio" not in str(a["say"][-1]).lower(): F.append(f"the last spoken line is \"{LIM.get('ask') or ASK}\"")
    if a.get("say") and not re.search(r"msCaptions\s*\(", code): F.append("a narrated reel shows its captions with KIT.msCaptions(ctx, t), drawn last every frame (big, low, no band: KIT.md)")
    for bad, why in ((r"Math\.random\s*\(", "Math.random (use KIT.hash)"), (r"requestAnimationFrame", "requestAnimationFrame"), (r"\bDate\.now|new Date\(", "the clock"), (r"https?://", "a network address")):
        if re.search(bad, code): F.append(f"the page uses {why}: a frame is a pure function of t, drawn from the files here")
    if any("could not be read" in f or "has no" in f for f in F) and not a.get("say") and not a.get("T"): return rep, F
    try: R = timeline(d, fake=True)
    except SystemExit as e: return rep, F + [str(e)]
    rep = asyncio.run(_look(R, os.path.join(page, "index.html"), out)); T = float(R["T"])
    def sheet(pat, n, cols, name):
        if os.path.exists(os.path.join(out, pat % 0)): subprocess.run([ST.FFMPEG, "-v", "error", "-y", "-start_number", "0", "-i", os.path.join(out, pat), "-vf", f"tile={cols}x{-(-n // cols)}", "-frames:v", "1", "-q:v", "3", os.path.join(out, name)], check=True)
    small = [round(T * (k + .5) / 12, 1) for k in range(12) if os.path.exists(os.path.join(out, f"s{k:02d}.jpg")) and os.path.getsize(os.path.join(out, f"s{k:02d}.jpg")) < 4500]
    sheet("s%02d.jpg", 12, 4, "sheet.jpg"); sheet("h%02d.jpg", 8, 4, "first3.jpg"); sheet("b%02d.jpg", 8, 4, "burst.jpg")
    if os.path.exists(os.path.join(out, "cover_raw.jpg")): pill(os.path.join(out, "cover_raw.jpg"), os.path.join(out, "cover.jpg"), pk["today"]["daily_number"], 1 / 3)
    for f in os.listdir(out):
        if re.fullmatch(r"[shb]\d\d\.jpg|cover_raw\.jpg", f): os.remove(os.path.join(out, f))
    F += ["page error: " + e for e in rep["errors"][:4]]
    if rep.get("pure") is False: F.append(f"render({round(T * .37, 2)}) drew two different pictures: the frame depends on something other than t (state kept between frames, a timer, an unfinished load)")
    if small: F.append(f"almost nothing is on screen at {', '.join(map(str, small))}s")
    for j in (rep.get("motion") or {}).get("jerky", [])[:5]:
        F.append(f"JERKY: {j['what']} near x {j.get('x')}, y {j.get('y')} {j['how']} {j['times']} times in a second ({j['axis']}, {j['t0']}s to {j['t1']}s). Drive it with a smoothed curve (series.glide / KIT.smooth) or an eased tween; no shakes; raw values only for digits and thin chart lines")
    F += polish_faults(rep.get("motion") or {})
    if not LIM["secs"][0] <= T <= LIM["secs"][1]: F.append(f"the reel is {T:.1f}s: {LIM['secs'][0]} to {LIM['secs'][1]} seconds")
    ev = rep.get("events") or []; wrong = sorted({str(e[1]) for e in ev if len(e) < 2 or e[1] not in SOUNDS})
    if wrong: F.append("no such sounds: " + ", ".join(wrong) + " (kinds: " + " ".join(SOUNDS) + ")")
    if len(ev) < 12 and not rep["errors"]: F.append(f"only {len(ev)} sounds: the guide puts an SFX on EVERY visual event (KIT.sound(t, kind) at set-up: pop on appear, whoosh on move, click or thud on contact, tick on counters, boom on impact frames)")
    if any(float(e[0]) > T for e in ev if len(e) > 1): F.append("a sound is placed after the reel ends")
    rep["faults"] = F; json.dump(rep, open(os.path.join(out, "report.json"), "w"), indent=1); return rep, F


# ---------------------------------------------------------------- Claude (the director and the checker)
def claude(prompt, cwd, system=None, resume=None, write=True, timeout=2700):
    """Claude Code on this server, logged in to the owner's plan (no API bill), shut in `cwd`: Read anywhere it is, Write and Edit
    only under it, no shell, no network. -> (its last words, the session to resume)."""
    cmd = ["claude", "-p", "--output-format", "json", "--model", MODEL, "--max-turns", "90", "--allowedTools", "Read(./**)"] + (["Edit(./**)", "Write(./**)"] if write else []) + \
          ["--disallowedTools", "Bash,Glob,Grep,WebFetch,WebSearch,Task,NotebookEdit"] + (["--resume", resume] if resume else ["--append-system-prompt", system or ""])
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=timeout, cwd=cwd, env={k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"})
    if re.search(r"hit your|usage limit|rate limit", (r.stderr or "") + r.stdout[:2000], re.I) and r.returncode: raise SystemExit("LIMIT: the plan's limit is reached")
    try: j = json.loads(r.stdout)
    except ValueError: raise SystemExit("claude failed: " + ((r.stderr or "") + r.stdout)[-400:])
    if j.get("is_error"): raise SystemExit("claude failed: " + str(j.get("result"))[-400:])
    return str(j.get("result") or ""), j.get("session_id")


LOOK_AT = "look/first3.jpg (0 to 3 seconds), look/sheet.jpg (twelve moments, in order), look/burst.jpg (eight consecutive frames at the fastest moment) and look/cover.jpg (the thumbnail, with the pipeline's pill)"


def build(d, date, slot, pk, L, attempt=0, formula=None, trial=False):
    page = os.path.join(d, "page"); b = setup(d, date, slot, pk, L, attempt, formula, trial)
    txt, sid = claude(b + "\n\nWrite the reel now. When the files are written, stop and say in one line what the reel is.", page, system=director() + "\n\n" + open(os.path.join(LAB, "KIT.md"), encoding="utf-8").read())
    say("the director:", txt.strip()[-300:]); return review(d, pk, L, sid)


def review(d, pk, L, sid):
    """The look-and-fix rounds, then the checker. -> d"""
    page = os.path.join(d, "page"); F = ["not looked at yet"]
    for k in range(LOOKS):
        rep, F = look(d, pk); say(f"look {k + 1}:", len(F), "faults", "|", "; ".join(F)[:600])
        ask = (f"The robot filmed your reel. Read look/report.json, then LOOK (Read each image) at {LOOK_AT}.\n" +
               ("FAULTS the robot found, all to be fixed:\n" + "\n".join("- " + f for f in F) + "\n" if F else "The robot found no faults.\n") +
               "Then judge the pictures as a stranger scrolling past, hard: Is frame 0 striking and clear in one glance? Does the subject fill the frame? Can every word be read, with nothing "
               "overlapping, cut off or under the app's buttons (top 250 px, bottom 440 px)? Put the twelve stills side by side: does the SUBJECT itself visibly change from one to the next (where it is, its size, its pose, what is left of it), in step with what the words say? If the stills look alike, a viewer sees a frozen picture, however much the numbers change: a camera that follows its subject exactly cancels the motion. Does it look made with care (light, colour, depth), and unlike the earlier reels? "
               "Does the end send the viewer to memestreet.net? Is the cover a thumbnail you would tap?\n"
               "Then audit the SCRIPT line by line (reel.json say), as FORMULA.md's playbook says: is a loop opened in the first 2 seconds and closed late? Is any word vague where a real number "
               "exists? Does any line end flat and resolved before the end? Does any beat carry two ideas? Is anything abstract that a concrete comparison would make clear? Is it BASIC "
               "(something the viewer already knows)? Rewrite what fails (the voice is recorded after you finish).\n"
               "Fix everything that is wrong by editing the files. On your last line reply with JSON: {\"done\": true or false, \"changed\": what you changed}. "
               "\"done\" is true only if there were no faults AND you changed nothing this round (you will be shown new pictures after any change).")
        txt, sid = claude(ask, page, resume=sid); m = re.findall(r"\{[^{}]*\"done\"[^{}]*\}", txt); done = bool(m) and '"done": true' in re.sub(r"\s+", " ", m[-1]).replace('"done":true', '"done": true')
        say(f"review {k + 1}:", "done" if done else "changed", "|", txt.strip()[-240:].replace("\n", " "))
        if done and not hard(F): break
    else:
        rep, F = look(d, pk); F = hard(F)
        for _ in range(2):          # (a repair is 1 to 3 minutes, a new try 30)
            if not F: break
            txt, sid = claude("The robot filmed it again. Fix ONLY these, touch nothing else:\n" + "\n".join("- " + f for f in F) + f"\nLook at {LOOK_AT}.", page, resume=sid); rep, F = look(d, pk); F = hard(F); say("repair:", len(F), "faults left")
        if F: raise SystemExit("not made: after its reviews the reel still has faults: " + "; ".join(F)[:600])
    # the checker: a viewer who saw none of the work
    led = "\n".join(f"- {(e.get('concept') or {}).get('device')} ({(e.get('concept') or {}).get('technique')})" for e in L[-40:]); a = json.load(open(os.path.join(page, "reel.json"), encoding="utf-8"))
    txt, _ = claude(f"You are the last check before a short vertical video is posted. You did not make it. Look (Read each image) at {LOOK_AT}.\n"
                    f"It is meant to be: {json.dumps(a.get('concept'))}.\n\nReport ONLY what a viewer would see wrong, as blockers: words cut off, overlapping, unreadable (small, low contrast, under the app's "
                    "buttons: the top 250 px and bottom 440 px of the frame), an empty or broken frame, things passing through each other by mistake, a subject too small or out of frame, a picture "
                    "that does not show what its words say, a dull or unclear first frame, a thing that jumps back and forth between the consecutive frames of burst.jpg, an unreadable or untempting cover, "
                    "no memestreet.net at the end. And SAMENESS: it is a blocker if it looks like one of the earlier reels, or explains the same idea as one of their stories:\n" + led + "\nTheir stories:\n" + "\n".join(f"- {(e.get('concept') or {}).get('story') or e.get('title')}" for e in L[-40:] if e.get("slot") != "seed") +
                    "\n\nDo not rewrite the idea and do not ask for taste changes. Reply with JSON only: {\"blockers\": [{\"where\": the second or picture, \"what\": the fault, \"fix\": what to change}]} (an empty list if it can post).",
                    page, system="You check finished reels. You are exact, brief and hard to fool.", write=False, timeout=900)
    try: blockers = json.loads(re.search(r"\{[\s\S]*\}", txt).group(0)).get("blockers") or []
    except Exception: blockers = []
    say("the checker:", len(blockers), "blockers", "|", json.dumps(blockers)[:600])
    if blockers:
        txt, sid = claude("A checker who had not seen your work looked at the same pictures and blocks the reel for these. Fix each one by editing the files (keep everything that already works), then say what you changed:\n" +
                          "\n".join(f"- {x.get('where')}: {x.get('what')} -> {x.get('fix')}" for x in blockers), page, resume=sid)
        rep, F = look(d, pk); say("after the checker's fix:", len(F), "faults", "|", "; ".join(F)[:400])
        if F:
            txt, sid = claude("The robot filmed it again and found:\n" + "\n".join("- " + f for f in F) + f"\nLook at {LOOK_AT} and fix them.", page, resume=sid); rep, F = look(d, pk)
        F = hard(F)
        if F: raise SystemExit("not made: the checker's fix left faults: " + "; ".join(F)[:600])
    return d


# ---------------------------------------------------------------- the film
def finish(d, date, slot, now=False, hold=False):
    import check as C, sound as SN, news_reel as N
    d = os.path.abspath(d); use(d); pk = json.load(open(os.path.join(d, "page", "data.json"), encoding="utf-8")); a, r = compose(d, pk); out = os.path.join(d, "out"); os.makedirs(out, exist_ok=True)
    os.environ.setdefault("EXPLAINER_EL_SPEED", "1.0")
    if r["say"]:
        timeline(d, fake=False); V = voice_faults(d)
        if V: say("the voice:", "; ".join(V), "| voiced again"); timeline(d, fake=False); V = voice_faults(d)
        if V: raise SystemExit("not made: the voice stops inside sentences: " + "; ".join(V))
        rep, F = look_real(d, pk); F = hard(F)          # (the real voice moved every cut: the probe and the page run once more on the true times)
        sid = director_session(d) if F else None
        if F and sid:                      # (2026-12-06: the Target story died twice here on one 0.2 s gap; the director gets one fix, as for the film's glitches)
            say("with the real voice:", "; ".join(F)[:300], "| sent back")
            claude("With the real voice every cut moved, and the page now has these faults on the true times. Fix each by editing the files, then say what you changed:\n" + "\n".join("- " + f for f in F), os.path.join(d, "page"), resume=sid)
            F = revoice(d, pk)
        if F: raise SystemExit("not made: with the real voice the reel has faults: " + "; ".join(F)[:500])
    ST.render(d); r = ST.load(d); ev = os.path.join(d, "work", "events.json")
    if not os.path.exists(ev): raise SystemExit("not made: the page named no sounds")
    evs = json.load(open(ev)); G = hard(film_faults(os.path.join(d, "work", "silent.mp4"), evs))          # (a soft fault cost a call and a re-render, 12 to 32 minutes, and broke 4 reels of 32)
    if G:
        sid = director_session(d)
        if not sid and hard(G): raise SystemExit("not made: the film has glitches: " + "; ".join(G))
    if G and sid:
        say("the film:", "; ".join(G), "| sent back"); claude("The robot watched every frame of the finished film and saw these glitches. Fix each by editing the files, then say what you changed:\n" + "\n".join("- " + g for g in G), os.path.join(d, "page"), resume=sid)
        rep, F = look(d, pk); F = hard(F)
        if F: raise SystemExit("not made: the fix for the film's glitches left faults: " + "; ".join(F)[:500])
        if r["say"]: F = revoice(d, pk)
        if F: raise SystemExit("not made: the fix for the film's glitches left faults in the real voice's times: " + "; ".join(F)[:500])
        ST.render(d); G = film_faults(os.path.join(d, "work", "silent.mp4"), json.load(open(ev))); G = hard(G)
        if G: raise SystemExit("not made: the film still has glitches: " + "; ".join(G))
    SN.mix(d); res = C.check(os.path.join(out, "reel.mp4"), os.path.join(d, "check"), LIM["secs"][0] - 2, LIM["secs"][1] + 4)
    res["faults"] = [f for f in res["faults"] if not f.startswith("frame 0 is empty")]; res["faults"] = hard(res["faults"]); res["ok"] = not res["faults"]      # (a near-black stage reads as "flat" to it; frame 0 was looked at in the look and by the checker)
    if not res["ok"]: raise SystemExit("not queued: the frame check failed: " + "; ".join(res["faults"]))
    D = dup_faults(os.path.join(out, "reel.mp4"))
    if D: raise SystemExit("not queued: " + "; ".join(D))
    pill(os.path.join(d, "work", "cover.jpg"), os.path.join(out, "cover.jpg"), pk["today"]["daily_number"])
    live = "A new mystery chart goes live at midnight UTC." if LIM.get("ask") else "Today's mystery chart is live." if LIM.get("day") else f"Today's mystery chart (Daily #{pk['today']['daily_number']}) is live."      # (a story of the day before: that number is not today's)
    B = ST.BIBLE; open(os.path.join(out, "caption.txt"), "w", encoding="utf-8").write("\n".join([str(a["caption"]).strip(), "", f"{live} Play it free: tap the link in our bio (memestreet.net)", B["disclaimer"], B["tags"]]) + "\n")
    json.dump({"by": "lab", "note": "the owner, 2026-11-29: every 9am and 4pm reel unique, smooth, anything", "check": {k: res[k] for k in ("faults", "warns")},
               "hook": (a.get("hooks") or [None])[0]}, open(os.path.join(out, "approved.json"), "w"))
    if hold: say("made, not queued (held):", out); return out          # (to show the owner first; queue it with `lab.py queue`)
    return enqueue(d, date, slot, now, trial=bool(json.load(open(os.path.join(d, "lab.json"))).get("trial")))


def enqueue(d, date, slot, now=False, trial=False):
    import news_reel as N
    d = os.path.abspath(d); out = os.path.join(d, "out"); a = json.load(open(os.path.join(d, "page", "reel.json"), encoding="utf-8")); res = json.load(open(os.path.join(d, "check", "check.json")))
    if hard([f for f in res["faults"] if not f.startswith("frame 0 is empty")]): raise SystemExit("not queued: its frame check failed")
    r = ST.load(d); q = N.queue_out(out, f"{date}T{slot}-h2" if trial else None if now else f"{date}T{slot}", a["title"], auto=True,
                                    files={"trial.json": json.dumps({"of": f"{date}T{slot}", "hook": (a.get("hooks") or [None])[0]})} if trial else None)
    L = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else []
    L.append({"date": date, "slot": q, "title": a["title"], "music": a.get("music"), "T": res["info"]["secs"], "words": sum(len(s.split()) for s in r["say"]), "concept": a["concept"], "dir": d,
              **({"trial_of": f"{date}T{slot}"} if trial else {})})
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True); json.dump(L, open(LEDGER, "w", encoding="utf-8"), indent=1); say("queued", q, "|", a["concept"].get("device")); return q


def voice_faults(d):
    """Where the recorded voice goes silent for more than half a second inside a sentence (the owner, 2026-12-01: "sometimes the audio is a bit
    screwed up especially when saying numbers": it stopped 1.3 s inside "$101,221", and the transcriber hid it by stretching "221" over the
    silence, so the silence is measured in the sound itself). -> [fault]"""
    import numpy as np, soundfile as sf, make as M
    R = json.load(open(os.path.join(d, "work", "timeline.json"), encoding="utf-8")); a, sr = sf.read(os.path.join(d, "work", "voice.wav"), dtype="float32")
    a = a.mean(1) if a.ndim > 1 else a; spans = R.get("spans") or []; W = [w for w in R.get("words") or [] if len(w) > 2]; F = []
    for q0, ql in M.quiet(a, sr):
        if ql < .5: continue
        q1 = q0 + ql
        if not any(s0 + .12 < q0 and q1 < s1 - .12 for s0, s1 in spans): continue          # (between two sentences: a pause is right there)
        inword = [w for w in W if w[1] < q0 and q1 < w[2]]
        before = [w for w in W if w[2] <= q0 + .15]; prev = str(before[-1][0]) if before else ""
        if not inword and prev.rstrip()[-1:] in ",;:" and ql < .85: continue              # (a comma's pause)
        what = f'inside "{inword[0][0]}"' if inword else f'after "{prev}"'
        F.append(f"the voice goes silent for {ql:.1f}s {what} at {q0:.1f}s")
    return F


def revoice(d, pk):
    """After ANY edit to a narrated reel: the voice recorded again from the script as it stands, and the look on its times. (2026-12-21: a film
    fix left the guessed times in work/timeline.json, so six posted reels ran up to 15 s short of their own voice, and "too long" could never be
    repaired because the shortened script was never recorded.) -> [fault that stops the reel]"""
    compose(d, pk); timeline(d, fake=False); V = voice_faults(d); _, F = look_real(d, pk); return hard(V + F)


def look_real(d, pk):
    """The look again on the timeline the real voice wrote (work/timeline.json as it stands)."""
    R = json.load(open(os.path.join(d, "work", "timeline.json"), encoding="utf-8")); out = os.path.join(d, "page", "look_voice"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    rep = asyncio.run(_look(R, os.path.join(d, "page", "index.html"), out)); F = ["page error: " + e for e in rep["errors"][:4]]
    F += [f"JERKY: {j['what']} {j['how']} {j['times']} times in a second ({j['t0']}s to {j['t1']}s)" for j in (rep.get("motion") or {}).get("jerky", [])[:4]]
    F += polish_faults(rep.get("motion") or {})
    if not LIM["secs"][0] <= float(R["T"]) <= LIM["secs"][1] + 4: F.append(f"the reel is {R['T']}s with the real voice: cut the say lines to about {int(sum(len(str(x).split()) for x in (json.load(open(os.path.join(d, 'reel.json'), encoding='utf-8')).get('say') or [])) * LIM['secs'][1] / float(R['T']))} words in all")
    shutil.rmtree(out, ignore_errors=True); return rep, F


def revise(d, note, date, slot, now=False, hold=False):
    """The owner's note to a reel already written: the director's own session takes it up, then the usual reviews, the checker and the film."""
    d = os.path.abspath(d); page = os.path.join(d, "page"); pk = json.load(open(os.path.join(page, "data.json"), encoding="utf-8"))
    proj = os.path.join(os.path.expanduser("~"), ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", page))
    sessions = sorted((f for f in os.listdir(proj) if f.endswith(".jsonl")), key=lambda f: os.path.getmtime(os.path.join(proj, f))) if os.path.isdir(proj) else []
    if not sessions: raise SystemExit("no director session to resume for " + page)
    txt, sid = claude("The owner looked at what you are making and asks for this change. Make it by editing the files (keep everything else that works), then say what you changed:\n" + note,
                      page, resume=sessions[-1][:-6]); say("the director, on the owner's note:", txt.strip()[-300:])
    review(d, pk, ledger(), sid); return finish(d, date, slot, now, hold)


def film_faults(mp4, events=()):
    """Every frame of the film: a dip toward black between scenes, a frame that flashes (unlike both neighbours, which agree), and the
    playbook's gates (5.1): brightness, the loop, frozen or violent stretches (impacts, "boom" events, are let through the violent test). -> [fault]"""
    import numpy as np
    r = subprocess.run([ST.FFMPEG, "-v", "error", "-i", mp4, "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    Fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, 160, 90).astype(np.float32); n = len(Fr)
    if n < 30: return []
    L = Fr.mean((1, 2)); med = float(np.median(L)); D = np.abs(np.diff(Fr, axis=0)).mean((1, 2)); out = []
    lo = L < .4 * med; i = 15
    while i < n - 45:                          # (the last second and a half may fade out)
        if lo[i]:
            j = i
            while j < n and lo[j]: j += 1
            if j - i >= 2: out.append(f"THE PICTURE DIPS TOWARD BLACK at {i / 30:.2f}s to {j / 30:.2f}s: cross-fade straight from one scene to the next, never through black")
            i = j
        i += 1
    bright = [k for k in range(n) if L[k] > .35 * 255 or (Fr[k] > 235).mean() > .08]          # (the owner's guide, 2026-12-11: stay dark in every frame)
    if bright: out.append(f"TOO BRIGHT at {bright[0] / 30:.2f}s ({len(bright)} frames): mean brightness 0.35 at most and 8% near-white pixels at most in every frame (no white stage, no white flash)")
    keep = np.r_[0:108, 122:160]; loop = float(np.abs(Fr[-1, keep] - Fr[0, keep]).mean())          # (the loop, the playbook 5.3: the last frame IS frame 0, outside the captions, y 1300 to 1460; at most 4 of 255)
    if loop > 4: out.append(f"THE LOOP DOES NOT CLOSE: the last frame differs from frame 0 by {loop:.1f} (at most 4 of 255): end on exactly the opening camera pose and object state")
    r = subprocess.run([ST.FFMPEG, "-v", "error", "-i", mp4, "-vf", "crop=iw:ih*0.55:0:ih*0.13,scale=27:28:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    P = np.frombuffer(r.stdout, np.uint8).reshape(-1, 28, 27).astype(np.float32)          # (motioncheck, the playbook 5.1 #7: the picture area, each frame z-scored)
    Z = (P - P.mean((1, 2), keepdims=True)) / (P.std((1, 2), keepdims=True) + 1); M = np.abs(np.diff(Z, axis=0)).mean((1, 2))
    win = [float(M[k:k + 15].mean()) for k in range(0, len(M) - 14, 15)]; hit = {int(float(e[0]) * 2) for e in events if len(e) > 1 and e[1] == "boom"}
    frozen = [k / 2 for k, x in enumerate(win) if x < .0055 and k < len(win) - 3]          # (the last second and a half may hold on the loop frame)
    # (the owner, 2026-12-14, on a 4pm stopped for a still opening: "it looks fine". A still stretch in the first 3 s is a note, not a block)
    if [x for x in frozen if x < 3]: say(f"note: the opening is still at {', '.join(f'{x:.1f}s' for x in frozen if x < 3)} (not blocking)")
    frozen = [x for x in frozen if x >= 3]
    if frozen: out.append(f"THE PICTURE FREEZES at {', '.join(f'{x:.1f}s' for x in frozen[:4])}: something must move in every half second (a part working, a slow push, a glide), never a held still")
    wild = [k / 2 for k, x in enumerate(win) if x > .7 and not hit & {k - 1, k, k + 1}]
    run_ = max((len(g) for g in "".join("1" if x > .15 and not hit & {k - 1, k, k + 1} else "0" for k, x in enumerate(win)).split("0")), default=0)
    if wild or run_ > 6: out.append("THE PICTURE IS VIOLENT " + (f"at {wild[0]:.1f}s" if wild else f"for {run_ / 2:.1f}s on end") + ": calm the camera and the cuts (glides of 0.5 to 0.8 s, one eased move a shot)")
    fl = [k for k in range(1, n - 1) if D[k - 1] > 5 and D[k] > 5 and np.abs(Fr[k + 1] - Fr[k - 1]).mean() < .3 * min(D[k - 1], D[k])]
    if fl: out.append("A FRAME FLASHES at " + ", ".join(f"{k / 30:.2f}s" for k in fl[:5]) + ": one frame unlike both of its neighbours (a thing drawn for a single frame, a state that resets)")
    return out[:5]


def director_session(d):
    page = os.path.join(os.path.abspath(d), "page"); proj = os.path.join(os.path.expanduser("~"), ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", page))
    ss = sorted((f for f in os.listdir(proj) if f.endswith(".jsonl")), key=lambda f: os.path.getmtime(os.path.join(proj, f))) if os.path.isdir(proj) else []
    return ss[-1][:-6] if ss else None


def with_live(pk, live):
    """The 09:00 pack tells yesterday's chart; the chart it calls "today's", its number and its 60 days, is the one live when it posts.
    (2026-12-22: the cover said #50 while #51 was live, and "today's chart" at the end was yesterday's.)"""
    t = pk["today"]; t["revealed"]["daily_number"] = t["daily_number"]
    t.update({k: live[k] for k in ("daily_number", "date", "history_60_days")}, note="daily_number, date and history_60_days are TODAY's chart, live when this posts: its name and what it does next are never shown or guessed. `revealed` is YESTERDAY's chart, whose story this reel tells.")
    return pk


def make(date, slot, now=False, attempt=0, formula=None, hold=False, trial=False):
    fl = os.path.join(formula or "", "limits.json"); back = int((json.load(open(fl)) if formula and os.path.exists(fl) else {}).get("day") or 0)
    told = (datetime.date.fromisoformat(date) + datetime.timedelta(days=back)).isoformat()      # (the 9am story is about the chart before: revealed, and not today's live one)
    pk = pack(told, reveal=slot == "2330" or back < 0); pk = with_live(pk, pack(date)["today"]) if back < 0 else pk; L = ledger(); d = os.path.join(ROOT, "work", f"lab-{slot}-{date}" + ("-now" if now or hold else "") + ("-trial" if trial else "") + (f"-{os.path.basename(formula.rstrip('/'))}" if formula else ""))
    say(f"=== lab {date} {slot}: {len(L)} reels in the ledger, {len(pk['charts'])} revealed charts" + (f", formula {formula}" if formula else "")); build(d, date, slot, pk, L, attempt, formula, trial); return finish(d, date, slot, now, hold)


TRIES = 5      # (the owner, 2026-12-06: cut plan usage, three tries; 2026-12-22: "make sure reels go out on time", so two more, used only when three have failed with time left)
STUCK = 6000   # seconds one try may take (a normal one takes 25 to 40 minutes)


def limited(f, *a, **k):
    """f(...), stopped after STUCK seconds with every process it started, so one hung step cannot hold the lock and empty the later slots."""
    import signal
    if not hasattr(signal, "SIGALRM"): return f(*a, **k)
    def stop(*_):
        import make as M
        for p in subprocess.run(["pgrep", "-P", str(os.getpid())], capture_output=True, text=True).stdout.split(): M.kill_tree(int(p))
        raise RuntimeError(f"stuck: stopped after {STUCK} s")
    signal.signal(signal.SIGALRM, stop); signal.alarm(STUCK)
    try: return f(*a, **k)
    finally: signal.alarm(0)


def day(date):
    """The timer's entry: each slot once a run; does nothing for a slot that has its reel or whose time has passed; after
    TRIES failed tries the slot stays empty. -> 0 when every slot made its reel."""
    rc = 0
    for slot in ("0900", "1600", "2330"):
        q = os.path.join(ROOT, "queue", f"{date}T{slot}")
        if os.path.exists(os.path.join(q, ".auto")) or os.path.exists(os.path.join(q, "posted.json")): continue
        if datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H%M") > f"{date}T{slot}": continue
        fl = os.path.join(LAB, "formulas", FORMULAS.get(slot) or "-", "limits.json")
        start = (json.load(open(fl)) if os.path.exists(fl) else {}).get("start")          # (the trades reel waits for the day's board: "start": "1930")
        if start and datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H%M") < f"{date}T{start}": continue
        tf = os.path.join(ROOT, "state", f"lab-{date}-{slot}.tries"); n = int(open(tf).read()) if os.path.exists(tf) else 0
        if n >= TRIES: say(f"{date}T{slot}: {TRIES} tries failed, the slot stays empty (the owner, 2026-12-06: only the three formulas post)"); continue
        os.makedirs(os.path.dirname(tf), exist_ok=True); open(tf, "w").write(str(n + 1))
        try: limited(make, date, slot, attempt=n, formula=os.path.join(LAB, "formulas", FORMULAS[slot]) if FORMULAS.get(slot) else None)
        except SystemExit as e:
            say(f"{date}T{slot}:", e); rc = 1
            if str(e).startswith("LIMIT") or re.search(r"hit your|spend limit|usage limit|rate limit|weekly limit", str(e), re.I): open(tf, "w").write(str(n))          # (the plan's limit is not the reel's fault: the try is given back)
        except Exception as e: say(f"{date}T{slot}: failed:", repr(e)[:400]); rc = 1
    for slot in ("0900", "1600", "2330"):              # (then each slot's ONE Trial Reel, a distinct reel: the owner, 2026-12-11; mains go first)
        q, t = (os.path.join(ROOT, "queue", f"{date}T{slot}{x}") for x in ("", "-h2"))
        fl = os.path.join(LAB, "formulas", FORMULAS.get(slot) or "-", "limits.json")
        if (json.load(open(fl)) if os.path.exists(fl) else {}).get("trials") is False: continue
        if not any(os.path.exists(os.path.join(q, f)) for f in (".auto", "posted.json")) or any(os.path.exists(os.path.join(t, f)) for f in (".auto", "posted.json")): continue
        tf = os.path.join(ROOT, "state", f"lab-{date}-{slot}-trial.tries"); n = int(open(tf).read()) if os.path.exists(tf) else 0
        if n >= 2: continue
        open(tf, "w").write(str(n + 1))
        try: limited(make, date, slot, attempt=n + 7, formula=os.path.join(LAB, "formulas", FORMULAS[slot]) if FORMULAS.get(slot) else None, trial=True)
        except SystemExit as e:
            say(f"{date}T{slot} trial:", e); rc = 1
            if str(e).startswith("LIMIT") or re.search(r"hit your|spend limit|usage limit|rate limit|weekly limit", str(e), re.I): open(tf, "w").write(str(n))
        except Exception as e: say(f"{date}T{slot} trial: failed:", repr(e)[:400]); rc = 1
    try: compare()
    except Exception as e: say("compare failed:", repr(e)[:300])
    return rc


LESSONS = os.path.join(ROOT, "state", "hook_lessons.md")
WIN = 2.0          # (a trial must reach twice the views, both seen 60 times or more, than the main post to count as beating it: one reel's numbers are noisy)


def beat(main, trials):
    """(main's views, [(name, views)]) -> the trial that beat the main post by WIN or more, or None."""
    got = [(v, n) for n, v in trials if isinstance(v, (int, float))]
    if not isinstance(main, (int, float)) or main < 60 or not got: return None
    v, n = max(got)
    return n if v >= WIN * max(main, 1) and v - main >= 20 else None


def compare(now=None):
    """The owner, 2026-12-06: "the reel you THINK will perform the best, post that on the main channel, then the other 4 as trial
    reels. after 24 hours, if one of the trial reels outperforms the reel on the main channel, figure out why and use those ideas for
    future reels." 24 hours after a batch's main post (queue/<slot>, on the grid) its four Trial Reels (trial.json "of" = <slot>) are
    read; if one beat it (`beat`), Claude compares the openings and writes why and one rule into state/hook_lessons.md, which every
    brief carries. compared.json marks a batch done. -> [batches read]"""
    import calendar, glob, time, own_reels as O, post_instagram as P
    now = now or time.time(); B, done, tok = {}, [], None
    for f in glob.glob(os.path.join(ROOT, "queue", "*", "trial.json")):
        try: t = json.load(open(f, encoding="utf-8"))
        except Exception: continue
        if t.get("of") and not t.get("rerun"): B.setdefault(t["of"], []).append(os.path.dirname(f))
    for of, qs in sorted(B.items()):
        m = os.path.join(ROOT, "queue", of)
        if not os.path.exists(os.path.join(m, "posted.json")) or os.path.exists(os.path.join(m, "trial.json")) or os.path.exists(os.path.join(m, "compared.json")): continue
        mp = json.load(open(os.path.join(m, "posted.json")))
        age = now - calendar.timegm(time.strptime(mp["posted_at"], "%Y-%m-%d %H:%M:%S UTC"))
        if not 86400 <= age <= 4 * 86400: continue
        tok = tok or P.token(); want = ["views", "reach", "ig_reels_avg_watch_time", "reels_skip_rate", "shares", "saved"]
        num = lambda mid: O.insights(mid, tok, want) or {}
        main = num(mp["media_id"]); rows = []
        for q in qs:
            if os.path.exists(os.path.join(q, "posted.json")):
                rows.append((q, json.load(open(os.path.join(q, "trial.json"))).get("hook") or {}, num(json.load(open(os.path.join(q, "posted.json")))["media_id"])))
        if not rows: continue
        mh = (json.load(open(os.path.join(m, "approved.json"))).get("hook") if os.path.exists(os.path.join(m, "approved.json")) else None) or {}
        w = beat(main.get("views"), [(q, n.get("views")) for q, _, n in rows])
        rec = {"main": {"hook": mh, "numbers": main}, "trials": [{"q": os.path.basename(q), "hook": h, "numbers": n} for q, h, n in rows], "winner": os.path.basename(w) if w else None}
        if w:
            wh, wn = next((h, n) for q, h, n in rows if q == w)
            ask = ("Two different Instagram reels on the same subject went out the same day: one on the main channel (followers and strangers), one "
                   "as a Trial Reel (strangers only). Each has its own script, look and opening. The Trial Reel beat the main post.\n\n" + json.dumps(rec, indent=1) + "\n\nThe numbers: views; reach; average watch time (ms); skip rate (% gone in 3 s); shares; saves. "
                   "One reel's numbers are noisy at this size: say how sure you are. In plain words, answer in exactly this form:\n"
                   "WHY: two or three sentences on what the winning opening did that the main one did not (what a stranger saw and heard in the first three seconds).\n"
                   "RULE: one imperative sentence a writer can follow when choosing the opening of a future reel (an idea, never a copy of these words).")
            try: txt, _ = claude(ask, m, system="You read short-video numbers for a small account and explain them honestly.", write=False, timeout=600)
            except (Exception, SystemExit) as e: say(f"{of}: the comparison could not be written:", str(e)[:200]); continue
            rec["why"] = txt.strip()
            os.makedirs(os.path.dirname(LESSONS), exist_ok=True)
            open(LESSONS, "a", encoding="utf-8").write(f"\n## {of}: \"{wh.get('text')}\" ({wn.get('views')} views as a Trial Reel) beat \"{mh.get('text')}\" ({main.get('views')} views on the main channel)\n{txt.strip()}\n")
            say(f"{of}: a trial opening beat the main post; the lesson is in {LESSONS}")
        else: say(f"{of}: the main post held its own ({main.get('views')} views; trials {[n.get('views') for _, _, n in rows]})")
        json.dump(rec, open(os.path.join(m, "compared.json"), "w"), indent=1); done.append(of)
    return done


def lessons(n=12):
    """The last n lessons from openings that beat the main post, for the brief."""
    try: t = open(LESSONS, encoding="utf-8").read()
    except OSError: return ""
    parts = [x.strip() for x in t.split("\n## ") if x.strip()][-n:]
    return ("## WHAT THE TRIAL REELS TAUGHT (a Trial Reel's opening that beat the main post, and why; use the ideas, never the words)\n- "
            + "\n- ".join(p.lstrip("# ").replace("\n", " ") for p in parts)) if parts else ""


def board():
    try: led = json.load(open(os.path.join(ROOT, "state", "reel_ledger.json"), encoding="utf-8"))
    except Exception: led = {}
    led = led.get("rows", led) if isinstance(led, dict) else led
    by = {str(r.get("slot")): r for r in (led.values() if isinstance(led, dict) else led) if isinstance(r, dict)}
    for e in ledger():
        c = e.get("concept") or {}; r = by.get(str(e.get("slot"))) or {}
        print(f"{e['date']} {str(e.get('slot'))[-5:]:>5} | hold {str(r.get('hold', '-')):>5} watched {str(r.get('watch_s', '-')):>5}s views {str(r.get('views', '-')):>5} | {c.get('technique', ''):13} voice {c.get('voice', ''):8} | {c.get('device')}")


def demo():
    assert hard(["only 0 of 9 scenes are real 3D (4.1: half or more)", "page error: x", "THE PICTURE FREEZES at 9.0s"]) == ["page error: x"]
    assert family("#000000") == "dark" and family("#ffffff") == "light" and family("#1f8a8a") == "cyan" and family("#ff3b30") == "red" and family("nope") is None
    assert clash("Balloons", ["balloon"]) == "balloon" and clash("rollercoasters", ["coaster"]) == "coaster" and clash("kite", ["balloon", "ice"]) is None
    B = bans(SEED); assert "balloon" in B["nouns"] and B["technique"][-1] == "3d-object" and B["voice"] is None and "Nokia" in B["charts"], B
    L3 = SEED + [{"date": "x", "concept": {"voice": "none", "nouns": ["kettle"]}}]; assert bans(L3)["voice"] == "none"
    P = [10 + i * .1 for i in range(121)]; pk = {"game": {"cash": 100000, "minutes": 2}, "today": {"daily_number": 28, "history_60_days": [5.0, 5.5]},
                                                 "charts": [{"company": "Acme", "daily_number": 27, "trading_days": 120, "prices": P, "your_100000": {"peak": 220000, "low": 100000, "end": 220000}}]}
    assert numbers_ok(["$220,000 from $100,000, up 120%, 2.2 times, $120K won in 2 minutes"], "big('$220,000')", pk) == []
    gm = {"company": "General Motors", **span({"tf": "2 days"}, 120)}; assert gm["trading_days"] == 240 and span({}, 120)["trading_days"] == 120
    assert unit_faults(["Eight days in, it's level.", "61 red days"], gm) and unit_faults(["day 60: 31-28"], gm)
    assert not unit_faults(["Checked every two days, it fell 61 times over 240 trading days"], gm) and not unit_faults(["120 days"], {"company": "Acme", **span({}, 120)})
    w = with_live({"today": {"daily_number": 50, "date": "a", "history_60_days": [1], "revealed": {"company": "Expedia"}, "board": []}}, {"daily_number": 51, "date": "b", "history_60_days": [2], "note": "n"})["today"]
    assert (w["daily_number"], w["history_60_days"], w["revealed"]["daily_number"]) == (51, [2], 50)
    was = LIM.get("literal"); LIM["literal"] = True; assert bans(SEED)["charts"] == []
    bl = brief("2026-11-30", "0900", dict(pk, today=dict(pk["today"], revealed={"company": "Expedia"})), SEED, ["A", "B"]); assert "ONE true story about Expedia" in bl and "It may be about anything" not in bl; LIM["literal"] = was
    assert numbers_ok(["it hit $999,999"], "", pk) and numbers_ok([], "x = '$431,000'", pk)
    ok = {"title": "t", "caption": "c", "music": "A", "T": 20, "say": [], "concept": {"device": "a kite on a string", "nouns": ["kite"], "technique": "2d-flat", "voice": "narrator", "hook_form": "a clock or countdown", "hook_text": "X", "bg": "#ff3b30", "font": "Anton", "why_new": "w", "story": "a kite climbs on the wind the way a price climbs on buyers"}}
    F = concept_faults(ok, SEED, ["A", "B"]); assert any('"say" holds' in f for f in F) and len(F) == 1, F
    ok["say"] = ["word " * 30]; assert concept_faults(ok, SEED, ["A", "B"]) == []
    assert beat(100, [("a", 110), ("b", 230)]) == "b" and beat(100, [("a", 190)]) is None and beat(None, [("a", 9)]) is None and beat(10, [("a", 25)]) is None
    H = [{"say": f"opening {i} " + "word " * 5, "text": f"HOOK {i}", "caption": "x"} for i in range(5)]
    assert hook_faults(dict(ok, say=["word"]), "") and hook_faults({"say": []}, "") == []
    h = dict(ok, say=[H[0]["say"], "more"], hooks=H[:1]); assert hook_faults(h, "") == [], hook_faults(h, "")
    assert hook_faults(dict(h, say=["other", "more"]), "") and hook_faults(dict(h, hooks=[dict(H[0], text="one two three four five six seven")]), "")
    bad = json.loads(json.dumps(ok)); bad["concept"].update(nouns=["balloon"], technique="3d-object", bg="#1a8f8f", voice="none"); bad["say"] = []
    F = concept_faults(bad, L3, ["A"]); assert sum(any(w in f for f in F) for w in ("made before", "technique", "background", "last three reels were all")) == 4, F
    b = brief("2026-11-30", "0900", dict(pk, charts=pk["charts"]), SEED, ["A", "B"]); assert "NOT ALLOWED" in b and "balloon" in b and "sparks" in b
    assert os.path.exists(os.path.join(LAB, "kit.js")) and all(os.path.exists(os.path.join(LAB, "fonts", f)) for f in ("Archivo.woff2", "ArchivoBlack.ttf"))
    told = SEED + [{"date": "x", "slot": "x", "title": "Down 50%, up 50%, and still down 25%", "concept": {"story": "a 47% loss needs an 88% gain to get back"}}]
    assert any("told before" in f for f in concept_faults(dict(ok, concept=dict(ok["concept"], story="why a 47% loss needs an 88% gain to recover")), told, ["A", "B"]))
    assert not any("told before" in f for f in concept_faults(ok, told, ["A", "B"]))
    assert same_as([0] * 9, [0] * 9) and not same_as([(1 << 7) - 1] + [0] * 8, [0] + [(1 << 11) - 1] * 8) and same_as([(1 << 6) - 1] + [0] * 8, [0] + [(1 << 11) - 1] * 8)
    assert same_as([(1 << 20) - 1] + [0, 0, 0] + [(1 << 30) - 1] * 5, [0] * 9)          # (three of eight frames match: refused)
    T = "| Scene | t0 | t1 | Words | Key anims | Moves | Components | 3D | Events | Part |\n|---|---|---|---|---|---|---|---|---|---|\n"
    assert "TRIAL REEL" in trial_note("2026-12-11", "1600", [{"slot": "2026-12-11T1600", "title": "T", "concept": {"story": "s"}}])
    global STUCK
    import time; was, STUCK = STUCK, 1
    if os.name == "posix":
        t = time.time()
        try: limited(subprocess.run, ["sh", "-c", "sleep 30 & wait"]); assert False
        except RuntimeError as e: assert "stuck" in str(e) and time.time() - t < 10
    STUCK = was
    print("ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "demo": demo()
    elif a[0] == "day": sys.exit(day(a[1]))
    elif a[0] == "make": print(make(a[1], a[2], now="--now" in a, formula=a[a.index("--formula") + 1] if "--formula" in a else None, hold="--hold" in a, trial="--trial" in a))
    elif a[0] == "revise": print(revise(a[1], open(a[2], encoding="utf-8").read(), a[3], a[4], now="--now" in a, hold="--hold" in a))
    elif a[0] == "queue": print(enqueue(a[1], a[2], a[3], now="--now" in a))
    elif a[0] == "build": d = os.path.join(ROOT, "work", f"lab-{a[2]}-{a[1]}-now"); print(build(d, a[1], a[2], pack(a[1]), ledger()))          # (written and reviewed, not filmed: to look before finish)
    elif a[0] == "look": rep, F = look(a[1], json.load(open(os.path.join(a[1], "page", "data.json"), encoding="utf-8"))); [say("FAULT", f) for f in F]; say(json.dumps(rep.get("motion"))[:600]); sys.exit(1 if F else 0)
    elif a[0] == "finish": print(finish(a[1], a[2], a[3], now="--now" in a, hold="--hold" in a))
    elif a[0] == "board": board()
    elif a[0] == "compare": print(compare())
    else: raise SystemExit(__doc__)
