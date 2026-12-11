# The lab reel: how the page is filmed, and the kit

You are making ONE vertical video, 1080 x 1920, 30 frames a second, as a web page: `index.html` + `scene.js` in this folder.
The page is not played. A robot asks it for one frame at a time, in any order, from two browsers at once. That decides the rules.

## The contract (a page that breaks one is not filmed)

1. `window.render(t)` draws the frame for second `t`, and only that. It is a PURE FUNCTION OF `t`:
   no `Date`, no `Math.random` (use `KIT.hash(n)`, a fixed 0..1 for any number n), nothing remembered from the frame before,
   no `requestAnimationFrame`, no CSS animations or transitions. With GSAP: build one PAUSED timeline at set-up and call
   `tl.seek(t)` inside `render`. The robot draws second 9.4 twice with other frames between and compares the two pictures.
2. `window.ready` is a promise that resolves when the page can draw (fonts loaded: `window.ready = KIT.fonts('Anton', 'Montserrat').then(() => { render(0); return true; })`).
3. `KIT.R` (= `window.__R`) is the reel's data:
   - `R.T` the length in seconds. A silent reel sets it itself (`"T"` in reel.json, 14 to 30). A narrated reel gets it from the voice.
   - `R.data` the facts (the same as data.json here). Everything in reel.json `"props"` is copied into `R` too.
   - narrated only: `R.cuts[i]` the second sentence i begins, `R.spans[i] = [start, end]` of its sound, `R.caps` the captions.
     The real voice is recorded AFTER you finish, so its times change: read every beat's time from `R.cuts` / `R.spans` at run
     time, never type a second into the code. (While you work, the times are estimates.)
4. The thumbnail: when `window.__coverOn` is true, `render(t)` draws the COVER instead of the frame: the reel's strongest
   picture with 2 to 5 huge words, everything that matters between y 420 and y 1640 (the profile grid crops the top and bottom).
   Keep y 250 to 400 empty on the cover: the pipeline prints a "DAILY CHART #N · LIVE NOW" pill there.
5. A WebGL canvas is sized by `KIT.Q` (the filming quality), stretched to 1080 x 1920 by CSS. `KIT.three()` does it for you.
   (ready-made realistic 3D props, optional), `fonts/` (see below), `kit.js`. No images, no video, no CDN: everything is drawn in code.

## The kit (`KIT`, already loaded before scene.js)

| | |
|---|---|
| `KIT.cl(x, a=0, b=1)`, `KIT.lerp(a, b, k)`, `KIT.hash(n)` | clamp, mix, a fixed random for n |
| `KIT.ease.out / in / io / back / spring` (each takes 0..1) | easings; `KIT.tween(t, t0, dur, ease)` = `ease((t - t0) / dur)` |
| `KIT.smooth(fn, secs=.5)` | a function of time made to GLIDE: `const y = KIT.smooth(t => rawValue(t), .6)` then `y(t)` |
| `KIT.series(prices, t0, t1, base=100000)` | a real price line played from second t0 to t1. `.exact(t)` the money at t (for DIGITS and thin chart lines); `.glide(t)` and `.slow(t)` the same, smoothed over about 0.5 s and 1.1 s (for anything that MOVES); `.price(t)`; `.at(i)` the money on day i; `.n` last index; `.hi`, `.lo` index of the top and the bottom; `.peak`, `.low`, `.end` the money there; `.tOf(i)` the second day i plays; `.first(v)` the first day the money reached v |
| `KIT.money(v)` -> `$318,653`, `KIT.pct(v)` -> `+65%` | always format real numbers with these |
| `KIT.canvas()` | a 1080 x 1920 2D canvas over everything; returns its context |
| `KIT.three({fov, bg, shadows})` | `{renderer, scene, camera, draw()}`: a WebGL layer under the 2D canvas |
| `KIT.texture(w, h, (ctx, w, h) => {...})` | a canvas texture for three.js (redrawn when the fonts arrive) |
| `KIT.fonts('Anton', ...)` | a promise: those fonts are loaded |
| `KIT.text(ctx, string, x, y, size, fill, {max, stroke, thick, rot, scale, alpha, align, font, weight})` | bold outlined words, shrunk to `max` px wide (980) |
| `KIT.captions(ctx, t, {y, size, font, color, hot, dim})` | a narrated reel's captions: the words of now, each lighting as it is said. A narrated reel MUST show them (or draw its own from `KIT.words(t)` -> `[{text, said, hot}]`) |
| `KIT.sound(t, kind, gain?)` | call at SET-UP, once per sound: "at second t this is heard". See Sound |
| `KIT.cover()` | true while the thumbnail is being drawn |
| `KIT.SAFE` | `{top: 250, bottom: 1480, left: 60, right: 1020}` |

Fonts in `fonts/` (all free to use): Montserrat (100-900, the plain one), Anton (tall poster), BebasNeue (condensed caps),
ArchivoBlack (heavy grotesque), SpaceGrotesk (300-700, techy), PressStart2P (8-bit pixels), VT323 (terminal), JetBrainsMono
(100-800, code), PermanentMarker (marker pen), Caveat (400-700, handwriting), Bangers (comic), PlayfairDisplay (400-900, elegant serif).
Pick the one or two that ARE the style; a reel set in the same face as the last one looks like the last one.

## SMOOTH, never jerky (the owner's hard rule; the robot measures it)

The owner on a reel whose balloon followed the raw daily price: "the animation is so jerky... it shouldn't be like that".
The robot follows every 3D object, every drawn shape, every word and every HTML element through all the frames. If one of them
reverses direction four times inside a second, or keeps stopping and starting, the reel is sent back with its name.

- A real price line zigzags about 8 times a second when 120 days play in 15 seconds. NOTHING THAT MOVES may follow it raw:
  positions, sizes, rotations, the camera and anything attached to them use `series.glide(t)` / `series.slow(t)` or
  `KIT.smooth(...)`. The raw `series.exact(t)` is for the digits of a counter and for a thin chart line that draws itself.
- The camera follows a smoother curve than its subject or the same one, never a rougher one. No camera shake. No "vibrate" or
  "shiver" effects. An impact is shown by ONE overshoot that settles (`KIT.ease.back`, `KIT.ease.spring`), never a rattle.
- Never step time (`Math.floor(t * 10)`, `Math.round` on a position): 30 different frames a second. Counters may tick.
- Speed changes are eased. Nothing teleports unless it is a hard cut of the whole picture.
- The motion must be SEEN. A camera that follows its subject exactly cancels the motion: the subject sits still in the middle
  while only the background slides. Let the subject travel across the frame, grow, shrink, tip, fill or empty; the camera
  follows late and loosely, or not at all. Twelve stills spread over the reel must look clearly different from each other.
- Something is always moving, slowly: a drift of the camera, a breathing scale, particles. A frame that stands still for
  0.8 s is sent back too. Frame 0 is already moving.

## Scene changes (the owner, 2026-12-01: "sometimes the visuals are a bit glitchy, they should be smooth")

The robot checks every one of these:
- A scene change is a CROSS-FADE of 0.3 to 0.5 s (or a camera move that carries the eye from one subject to the next), never a hard
  cut and never through black. The next subject is already in place, at least half built, when it starts to show: nothing pops
  in onto an empty stage.
- The old scene's WORDS fade out before the new scene's words fade in. Two different texts never sit on the same place, not for
  a single frame (a label over a label reads as a glitch).
- Nothing is drawn for one frame only, and nothing resets between two frames (a counter, a position, a colour): every change is
  a change over time.
- Numbers on screen that move (counters) roll smoothly; a number that changes every frame is fine, one that jumps back and forth
  between two values is not.

## The frame

- The apps cover the top 250 px, the bottom 440 px and a column on the right (x > 920 below y 1100). Words and faces stay
  inside x 60..1020, y 250..1480. The picture itself fills the whole 1080 x 1920: no black bars, no small picture in a void.
- One subject, big: it owns at least 40% of the frame. If a still looks like small things in an empty set, it is wrong.
- Words: 1 to 5 at a time, at least 64 px tall (90+ for the hook), high contrast, an outline or a plate behind them when the
  picture is busy. A word is on screen at least 0.6 s. NOTHING OVERLAPS, ever: words never sit on other words, on the
  subject's face or on a number; keep one band for words and stay out of it with everything else. The caption band
  (KIT.msCaptions) owns y 270..385 whenever a caption shows: start titles and labels at y 400 or lower, or the check fails it.
- 3D: light it (a key light with soft shadows + sky fill), give the floor and the background colour or pattern (no black void
  unless the reel is about the dark), build objects from enough parts that a stranger names them at a glance. About 300 meshes
  at most and one 2048 shadow map: the film robot has no graphics card.

## Sound

Sound follows GUIDE.md section 8 (the owner, 2026-12-11: "use the guide for sound effects too"): an SFX on EVERY visual event, named at set-up with `KIT.sound(second, kind)`: `pop` when something appears, `whoosh` or `swish` when it moves, `click`, `snap` or `thud` on contact, `tick` on counters, `boom` on impact frames (also `coin rise riser drop crumble buzz`). At least 12 in a reel. The recordings are CC0. The music is a quiet bed under the voice: one track from the formula's list, named in reel.json.
A narrator (reel.json `"say"`) speaks at about 2.6 words a second; 25 to 70 words in all; short sentences; the picture
changes with every sentence. Numbers are written as figures in the text ($318,653): the voice reads them as words.

## The files you write

`reel.json`:
```
{"title": the post's title (6 to 14 words),
 "concept": {"device": the central picture in 3 to 8 words, "nouns": [its 1 to 3 key things, single words],
             "technique": one from the brief's list (or a new slug of your own), "voice": "none" | "narrator",
             "hook_form": one from the brief's list (or your own), "hook_text": the words on frame 0,
             "bg": "#rrggbb" the main background colour, "font": the main typeface, "charts": [company names used, or "today"],
             "why_new": one sentence: what no earlier reel had,
             "story": one sentence: the IDEA the reel explains (e.g. "a price is just the last trade, where a buyer and a seller met");
                      a story told before is refused, even from a new angle},
 "say": [] for a silent reel, or the narrator's sentences,
 "T": seconds (silent reels only), "music": a track from the brief's list, "cover_t": the second whose picture is the cover,
 "caption": the post's text, 2 to 4 short lines (the hook; what it was; the dates),
 "hooks": (narrated reels) FIVE openings, each {"say": the first sentence, "text": the words on frame 0 (6 words at most),
          "caption": the caption's first line}. hooks[0] is this reel's own (say[0] word for word, props.hook_text = its text) AND the one
          you predict will perform best: it is posted on the main channel; give each hook a "why" (one line: why it
          should stop a stranger). The other four are posted as Trial Reels with only the opening changed (the owner, 2026-12-05: "post each reel 5 times,
          each one having a different hook"). Make each from a different idea: a contrast with what the viewer believes, the
          viewer's own loss, someone with a stake and a clock, a question left open, a dare. Same topic, all true, all lead into
          say[1]. The page draws the frame-0 words from R.hook_text, and ONLY during the first sentence (until R.cuts[1]): from
          then on the picture must not depend on the hook, because each opening is filmed to R.cuts[1] and joined there.
 "props": {anything else the page wants in R}}
```
`scene.js` (and `index.html` if you need HTML or CSS of your own; keep its script tags).
