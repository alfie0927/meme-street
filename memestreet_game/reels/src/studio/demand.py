"""Demand evidence for the lab's topics (the owner's playbook, 2026-12-04: "Before writing, look at what already gets views ...
Make the topics that are proven to pull views. Question and mystery framings beat superlative facts. Take inspiration from proven
topics, never copy another channel's script, visuals or titles").

  python3 src/studio/demand.py            search YouTube (listing only, no download, no API key), keep the Shorts, rank by views
                                          -> state/demand.json; at most once a week unless forced
  python3 src/studio/demand.py --force    search again now
  python3 src/studio/demand.py show       the table the writer sees
  python3 src/studio/demand.py demo       self-check (no network)
"""
import datetime, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(ROOT, "state", "demand.json")
QUERIES = ["how the stock market really works", "gamma squeeze explained", "short squeeze explained", "payment for order flow", "market makers explained",
           "why stocks gap up at open", "options explained shorts", "dark pools explained", "how hedge funds make money", "why stocks drop after good earnings",
           "stock market secrets", "how wall street really works", "why the stock market crashed", "how ETFs work", "high frequency trading explained"]
MAX_S = 90                                  # (a Short: at most this long)


def search(q, n=40):
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "-J", "--no-warnings", f"ytsearch{n}:{q} shorts"], capture_output=True, text=True, timeout=240)
    try: return json.loads(r.stdout).get("entries") or []
    except ValueError: return []


def rank(rows):
    """Shorts only, one row per video, most viewed first. -> [{title, views, channel, query}]"""
    seen, out = set(), []
    for e in rows:
        if not e.get("id") or e["id"] in seen or not e.get("view_count") or not e.get("duration") or e["duration"] > MAX_S: continue
        seen.add(e["id"]); out.append({"title": e.get("title"), "views": int(e["view_count"]), "channel": e.get("channel"), "query": e.get("_q")})
    return sorted(out, key=lambda x: -x["views"])


def run(force=False):
    if not force and os.path.exists(OUT) and (datetime.datetime.now().timestamp() - os.path.getmtime(OUT)) < 6 * 86400: return json.load(open(OUT, encoding="utf-8"))
    rows = []
    for q in QUERIES:
        for e in search(q): e["_q"] = q; rows.append(e)
    top = rank(rows)[:80]
    if len(top) < 10: raise SystemExit(f"demand: only {len(top)} Shorts found; the old table is kept")
    d = {"when": datetime.date.today().isoformat(), "shorts": top}
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(d, open(OUT, "w", encoding="utf-8"), indent=1); return d


def table(n=40):
    """The writer's view: the most watched market Shorts, their views and their title form."""
    if not os.path.exists(OUT): return ""
    d = json.load(open(OUT, encoding="utf-8"))
    return (f"PROVEN DEMAND (YouTube Shorts about markets, most viewed first, searched {d['when']}). Choose a topic whose demand is proven here, "
            "at the level the formula asks; take the TOPIC and the FRAMING (a question, a mystery, 'what happens if', 'why'), never a title, script or picture:\n" +
            "\n".join(f"- {x['views']:,} views: {x['title']}" for x in d["shorts"][:n]))


def demo():
    rows = [{"id": "a", "view_count": 900, "duration": 40, "title": "A", "channel": "x"}, {"id": "a", "view_count": 900, "duration": 40, "title": "A"},
            {"id": "b", "view_count": 5000, "duration": 600, "title": "long"}, {"id": "c", "view_count": 3000, "duration": 59, "title": "C"}, {"id": "d", "duration": 30}]
    r = rank(rows); assert [x["title"] for x in r] == ["C", "A"], r
    print("ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["demo"]: demo()
    elif a[:1] == ["show"]: print(table())
    else: d = run("--force" in a); print(len(d["shorts"]), "Shorts, searched", d["when"])
