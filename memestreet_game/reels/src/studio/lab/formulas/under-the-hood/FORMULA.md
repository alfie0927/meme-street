# Formula: "under the hood" (the owner, 2026-11-30: "i want you to make all the reels in this style ... look at all the reels on this guys page, and try and replicate that style")

The model is an explainer account (268k followers) whose biggest reels (674k and 489k likes) answer "how does X really work
under the hood?" about an everyday thing. Frames of ten of its reels are in `ref/` (file names: reel id, second). Take its FORM,
its PACING and its LOOK. Never its host's design (a red tee and green glasses), its subjects, words or figures.

## The script: one everyday thing, followed step by step (its best reel, 281 words in 84 s, about 3.3 words a second)

1. **The paradox (0 to 6 s).** Two true facts about the thing that do not seem to fit: "Your phone screen reacts to the lightest
   brush of your finger, and ignores a pen pressed as hard as you can."
2. **The question (one line).** "So what is it actually feeling?"
3. **The flat answer (one line), which sounds wrong.** "It isn't feeling pressure. It's measuring the electricity in your body."
4. **One everyday scene the viewer has lived.** "Imagine it's winter, and you're trying to answer a call with your gloves on."
5. **The mechanism, step by step, each step one picture, magnified.** "Under the glass there's a grid of wires... rows... columns...
   everywhere a row crosses a column, a tiny charge... it checks every crossing, over and over." Name the parts with small labels.
6. **The payoff:** the mechanism meets the scene. "When your bare finger gets close, it pulls a little charge away... that's a touch."
7. **Two or three consequences the viewer recognises,** each a quick "and that's why": two fingers, the glove, the rain.
8. **One line that restates the whole idea, turned around.** "Your screen never felt your finger. It felt a tiny bit of charge go missing."
9. **The ask.** "Follow me, and send this to someone who..."

Plain words, short sentences, one narrator talking to "you", calm and sure. No hype words.

## The look

- **Stage:** near-black (#0b0b0d to #121216) with a faint vignette; whole sections may switch to a clean white stage (#f4f4f6)
  for contrast. The background is never busy.
- **Objects:** premium 3D, like a product shot: real proportions, bevelled edges, soft studio light (a key light, a rim light,
  a faint floor reflection), believable materials (brushed metal, glass, matte plastic, paper). One subject at a time, centred,
  filling the middle of the frame.
- **Magnification:** the camera pushes INTO the object and the inside appears as a cross-section or a grid: layers, rows of
  cells, glowing lines (gold #f5c542 or electric blue) that pulse along paths. A tiny grey "Magnified illustration" note in a corner.
- **Labels:** tiny monospace capitals (about 24 px, JetBrainsMono or SpaceGrotesk), white with a thin leader line to the part:
  "GLASS", "WIRES", "CHARGE". Numbers on objects in monospace.
- **Numbers:** big monospace counters that roll, gauges, 3D bars rising, a value under each cell.
- **No host, no character, no person.** (The owner, 2026-11-30, on the first one: "i dont like the guy being there... get rid of him".) The
  objects ARE the picture: they fill the frame from the captions down to about y 1480.
- **Captions: Meme Street's own, never the model's** (the owner: "make the text captions more unique to my style"). Draw them with
  `KIT.msCaptions(ctx, t, {y: 330})` on top of everything: heavy capitals, words lighting up as said, the key word black on a
  tilted yellow marker. Nothing else sits in the band y 260 to 420. No blue selection boxes.
- **Camera:** slow, smooth, continuous: push-ins, gentle orbits, a slide from one object to the next. Never a shake.
- **Rhythm:** a new picture or a new step every 2 to 3 seconds; something in the picture changes with every line.
- **Sound:** a quiet, steady beat under the voice; soft whooshes on moves, ticks on counters, a click on each label.

## Meme Street's version

The everyday thing is something every stock-curious stranger has seen and never understood: a stock price, a chart, a candle, a
gap, a crash. Follow ONE of them through the machinery step by step (the order book, buyers and sellers, a trade, a candle drawn
from thousands of trades...). Use only facts that are plainly true of how markets work; no invented statistics. Then one
"and that's why" points at the game: on Meme Street you trade a real chart like that with $100,000 of practice money, name hidden,
two minutes. The ask: "Follow for the next one, and play today's chart at memestreet.net" with memestreet.net on screen.
