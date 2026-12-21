"""Step 6 of the studio: the sound. "Every footstep, every door, and the music under the voice."

  python3 sound.py <reel dir>          work/silent.mp4 (+ work/voice.wav when the reel has a narrator) -> out/reel.mp4
  python3 sound.py demo                self-check of the cue rules (no audio)

Since 2026-12-11 the owner's playbook (section 4.7) sets the numbers: music 24 dB under the voice while it speaks and 15 dB in
the gaps; every effect at its own level under the voice's loud peaks (LEVEL); same-kind cues 0.12 s apart at least and three
a second at most (the least important dropped); a riser into every impact ("boom"), peaking on it, and the music dropped to
nothing for 0.6 s before it; the master at -14 LUFS with peaks under -1.5 dB.

It runs where the music library and the voices are (the reel server). From reel.json it takes "music" (a track of the no-credit
library), "events" [[t, kind(, gain)], ...] (what is HEARD when something is SEEN) and "music_db".
  the music   starts where the track gets going, loops to the reel's length, fades out; with a narrator it sits MUSIC_UNDER dB
              under the voice and DUCKS a further DUCK dB while he speaks (it comes back up in the gaps); alone it is the bed.
  the hits    each lands ONE FRAME after its picture (a sound that leads its picture reads as a mistake), its peak HIT_OVER dB
              over the music where it lands, never over the voice.
  the level   one gain for the whole reel to -14.5 LUFS (measured, not guessed), a limiter for stray peaks only.
Nothing here can be judged by ear by the maker: check.py measures the result (loudness, peak, holes).
"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(SRC, "explainer")); sys.path.insert(0, SRC)
import numpy as np, soundfile as sf, sounds as SD
SR = SD.SR; MUSIC_UNDER, DUCK, HIT_OVER, LUFS = 15.0, 9.0, 5.0, -14.0
LEVEL = {"boom": -5, "thud": -8, "crumble": -8, "whoosh": -9, "swish": -10, "buzz": -11, "rise": -12, "riser": -12, "drop": -12, "pop": -12,
         "click": -13, "snap": -13, "coin": -14, "tick": -16}          # (the playbook's table, dB under the voice's 95th-percentile short-term peak)
RANK = {"boom": 9, "thud": 8, "crumble": 7, "buzz": 7, "whoosh": 6, "swish": 6, "rise": 6, "riser": 6, "drop": 6, "pop": 4, "coin": 4, "click": 3, "snap": 3, "tick": 2}


def cues(events):
    """The playbook's cue rules -> the events to play: a riser into each impact (unless one is already there), same-kind cues
    0.12 s apart at least, at most three starting in any one second (the least important go)."""
    ev = sorted([list(e) for e in events if e[1] not in SD.MUTED], key=lambda e: float(e[0]))
    for e in [e for e in ev if e[1] == "boom"]:
        if not any(x[1] in ("rise", "riser") and 0 <= float(e[0]) - float(x[0]) < 1.2 for x in ev): ev.append([float(e[0]), "riser", 1.0, "into"])
    ev.sort(key=lambda e: float(e[0])); keep, last = [], {}
    for e in ev:
        if float(e[0]) - last.get(e[1], -9) < .12: continue
        last[e[1]] = float(e[0]); keep.append(e)
    while True:
        over = next((i for i in range(len(keep)) if sum(0 <= float(x[0]) - float(keep[i][0]) < 1 for x in keep) > 3), None)
        if over is None: return keep
        win = [x for x in keep if 0 <= float(x[0]) - float(keep[over][0]) < 1]; keep.remove(min(win, key=lambda x: RANK.get(x[1], 1)))
rms = lambda x: float(np.sqrt((np.asarray(x, np.float64) ** 2).mean()) + 1e-9)


SFX = os.environ.get("STUDIO_SFX") or os.path.join(os.path.dirname(SRC), "assets", "sfx")      # (real CC0 recordings, judged by ears.py: manifest.json + wav/)
_LIB = None
def library():
    """kind -> [(wav samples, sync seconds)], best first: the recordings ears.py passed. {} when the library is not there."""
    global _LIB
    if _LIB is None:
        _LIB = {}; mf = os.path.join(SFX, "manifest.json")
        if os.path.exists(mf):
            for f in sorted(json.load(open(mf, encoding="utf-8"))["files"], key=lambda f: -float(f.get("score") or 0)):
                if f.get("fits") is False or str(f.get("licence")).lower() not in ("cc0", "pdm"): continue          # (never a sound that needs a credit)
                x, sr = sf.read(os.path.join(SFX, f["file"]), dtype="float32"); x = x if x.ndim == 1 else x.mean(1)
                if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
                _LIB.setdefault(f["kind"], []).append((x, float(f.get("sync_s") or 0)))
    return _LIB
ALIAS = {"rise": ["rise", "riser"], "riser": ["riser", "rise"], "tick": ["tick", "click"], "swish": ["swish", "whoosh"], "sparkle": ["sparkle", "bell"], "ding": ["ding", "bell"], "snap": ["snap", "click"], "drop": ["drop", "thud"]}


def real(kind, n):
    """The n-th use of a kind in a reel takes the next good recording of it (a repeat never sounds the same twice in a row). -> (samples, sync) or None."""
    L = library()
    for k in ALIAS.get(kind, [kind]):
        if L.get(k): return L[k][n % len(L[k])]
    return None


def synth(kind):
    """A hit by name: the library's (pop, whoosh, thud, ding, rise, boom) and a few made here."""
    t = lambda n: np.arange(int(n * SR)) / SR; env = lambda x, k: x * np.exp(-k * t(len(x) / SR)); rng = np.random.default_rng(7)
    if kind == "tick": return np.asarray(SD.pop(), np.float32) * .5
    if kind == "whoosh": return np.asarray(SD.whoosh(.3), np.float32)
    if kind == "swish": return np.asarray(SD.whoosh(.18), np.float32) * .7
    if kind in ("pop", "thud", "ding", "rise", "boom"): return np.asarray(getattr(SD, kind)(), np.float32)
    if kind == "coin": x = t(.35); return (env(np.sin(2 * np.pi * 1318 * x), 9) + .7 * np.roll(env(np.sin(2 * np.pi * 1975 * x), 11), int(.07 * SR))).astype(np.float32)
    if kind == "click": return env(rng.standard_normal(int(.03 * SR)), 160).astype(np.float32)
    if kind == "snap": x = t(.09); return (env(rng.standard_normal(len(x)), 60) + env(np.sin(2 * np.pi * 220 * x), 40)).astype(np.float32)
    if kind == "drop": x = t(.6); return env(np.sin(2 * np.pi * np.cumsum(180 * np.exp(-3.2 * x)) / SR), 3.5).astype(np.float32)               # a falling tone
    if kind == "riser": x = t(.9); n = rng.standard_normal(len(x)); k = np.cumsum(n) ; k = n - np.convolve(n, np.ones(40) / 40, "same"); return (k * (x / .9) ** 2 * .8).astype(np.float32)      # hiss that swells
    if kind == "crumble": x = t(.7); return (env(np.convolve(rng.standard_normal(len(x)), np.ones(24) / 24, "same") * (rng.random(len(x)) > .55), 4) * 4).astype(np.float32)
    if kind == "sparkle": x = t(.5); return sum(np.roll(env(np.sin(2 * np.pi * f * x), 14), int(k * .06 * SR)) for k, f in enumerate((2093, 2637, 3136, 3951))).astype(np.float32) * .5
    if kind == "buzz": x = t(.32); return (env(np.sign(np.sin(2 * np.pi * 110 * x)), 5) * .6).astype(np.float32)                                # a wrong-answer buzzer
    raise SystemExit("no such sound: " + kind)


def mix(d):
    import make as M
    r = json.load(open(os.path.join(d, "reel.json"), encoding="utf-8")); work, out = os.path.join(d, "work"), os.path.join(d, "out"); os.makedirs(out, exist_ok=True)
    silent = os.path.join(work, "silent.mp4"); R = json.load(open(os.path.join(work, "timeline.json"), encoding="utf-8")); T = float(R["T"]); n = int(T * SR)
    os.environ["EXPLAINER_TRACK"] = r.get("music") or ""; tr = M.track(r.get("title", "")); f = os.path.join(M.MUSIC_DIR, tr["file"])
    if tr.get("credit"): raise SystemExit("this track needs a credit line: the studio uses only the no-credit library")
    raw = np.frombuffer(subprocess.run([M.FFMPEG, "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    b = SR; lv = np.sqrt((raw[: len(raw) // b * b].mean(1).reshape(-1, b) ** 2).mean(1)); go = int(np.argmax(lv >= .8 * np.median(lv))); raw = raw[go * b:]       # (from where it gets going)
    m = np.concatenate([raw] * (n // len(raw) + 1))[:n].copy(); k = int(1.2 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]
    vf = os.path.join(work, "voice.wav"); v = None
    if r.get("say") and os.path.exists(vf):
        x = np.frombuffer(subprocess.run([M.FFMPEG, "-v", "error", "-i", vf, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        if len(x) > n + SR // 10: raise SystemExit(f"not made: the voice is {len(x) / SR:.1f} s and the film {T:.1f} s: the end of the voice would be cut")
        v = np.zeros(n, np.float32); v[: min(n, len(x))] = x[:n]
        talk = np.abs(v) > 10 ** (-38 / 20); ref = rms(v[talk]) if talk.any() else rms(v)                    # the voice's level while he speaks
        m *= ref * 10 ** (-MUSIC_UNDER / 20) / rms(m)
        w = int(.02 * SR); e = np.sqrt(np.convolve(v.astype(np.float64) ** 2, np.ones(w) / w, "same")); on = (e > ref * 10 ** (-24 / 20)).astype(np.float64)
        up, dn = np.exp(-1 / (.06 * SR)), np.exp(-1 / (.4 * SR)); g = np.empty(n); a = 0.0          # (down fast as he starts, back up slowly after)
        for i in range(n): a = on[i] + (a - on[i]) * (up if on[i] > a else dn); g[i] = a
        m *= (10 ** (-DUCK * g / 20))[:, None]
        vref = float(np.percentile([np.abs(v[i:i + int(.4 * SR)]).max() for i in range(0, max(1, n - int(.4 * SR)), int(.1 * SR)) if np.abs(v[i:i + int(.4 * SR)]).max() > 1e-4] or [.3], 95))
    else: m *= .25 * 10 ** (float(r.get("music_db", -6.0)) / 20) / rms(m)
    hits = np.zeros((n + SR, 2), np.float32); bed = rms(m) * 2.2; used = {}          # (about the music's peaks)
    evf = os.path.join(work, "events.json")             # (a page engine writes what is heard itself: ride.js's window.__events)
    E = cues(r.get("events") or (json.load(open(evf)) if os.path.exists(evf) else []))
    for ev in E:
        if ev[1] != "boom": continue                    # (the playbook: the music drops to nothing for 0.6 s before each impact, 50 ms fades)
        b0, b1 = int((float(ev[0]) - .6) * SR), int(float(ev[0]) * SR); f = int(.05 * SR)
        if b0 > f and b1 + f < n: g = np.ones(n); g[b0:b1] = 0; g[b0 - f:b0] = np.linspace(1, 0, f); g[b1:b1 + f] = np.linspace(0, 1, f); m *= g[:, None]
    for ev in E:
        t, kind = float(ev[0]) + 1 / 30, ev[1]; used[kind] = used.get(kind, -1) + 1; rx = real(kind, used[kind])
        x, sync = rx if rx else (synth(kind), len(synth(kind)) / SR if kind in ("rise", "riser") else 0.0); a = int((t - sync) * SR)          # (a recording lands with its own hit point on the frame; a swell peaks on it)
        if a < 0: x, a = x[-a:], 0
        if a >= n: continue
        x = x[: len(hits) - a]; gain = float(ev[2]) if len(ev) > 2 else 1.0
        peak = vref * 10 ** (LEVEL.get(kind, -12) / 20) * gain if v is not None else bed * 10 ** (HIT_OVER / 20) * gain
        hits[a:a + len(x)] += (x * (peak / (np.abs(x).max() + 1e-9)))[:, None]
    y = m + hits[:n] + (v[:, None] if v is not None else 0); pre = os.path.join(work, "mix.wav"); sf.write(pre, y, SR)
    heard = re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run([M.FFMPEG, "-hide_banner", "-nostats", "-i", pre, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)
    gain = LUFS - float(heard[-1]) if heard else 0; mp4 = os.path.join(out, "reel.mp4")
    subprocess.run([M.FFMPEG, "-v", "error", "-y", "-i", silent, "-i", pre, "-map", "0:v", "-map", "1:a", "-map_metadata", "-1", "-c:v", "copy", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.75:attack=1:release=40:level=false",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{T:.3f}", mp4], check=True)
    os.remove(pre); print(mp4, tr["title"], f"gain {gain:+.1f} dB", "voice" if v is not None else "no voice", len(r.get("events") or (json.load(open(evf)) if os.path.exists(evf) else [])), "hits"); return mp4


if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    if sys.argv[1] == "demo":
        E = cues([[1.0, "pop"], [1.05, "pop"], [1.1, "tick"], [1.2, "click"], [1.3, "whoosh"], [1.4, "tick"], [3.0, "boom"]])
        assert [e[1] for e in E if e[0] < 2] == ["pop", "click", "whoosh"], E          # (the twin pop goes; four in a second -> the two ticks go)
        assert any(e[1] == "riser" and e[0] == 3.0 for e in E) and len(cues([[2.5, "rise"], [3.0, "boom"]])) == 2
        print("ok")
    else: mix(sys.argv[1])
