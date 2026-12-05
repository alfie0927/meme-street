# Formula: "under the hood", the 23:30 daily (the owner, 2026-11-30: "i want you to make all the reels in this style ... look at all the reels on this guys page, and try and replicate that style")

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
- **Sound:** a quiet, steady beat under the voice; ticks on counters, a click on each label, a soft pop on moves (never a whoosh or a ding: the owner hates them, 2026-12-05).

## The daily's version (the answer to today's mystery chart, posted at 23:30 UTC, half an hour before the next chart)

Today's chart is REVEALED in this reel: data.json `today.revealed` has its name, what the company is, its window, its prices
(day 0 is the first day of the game), what $100,000 became, and the researched facts with their sources. Every claim about the
company comes from `today.revealed.research` only; every figure is computed from its data.

The everyday thing is TODAY'S CHART itself: the viewer may have just played it. Follow it under the hood:
1. **The paradox:** two true facts about this chart that do not seem to fit (from the research and the prices).
2. **The question,** then the **reveal** in the first 10 seconds: "Today's mystery chart on Meme Street was <name>."
3. **The mechanism, step by step:** what moved it, each cause one magnified picture (the product, the deal, the earnings, the
   crowd, the order book on the day it gapped...), each with its date; the real price line drawn in 3D as you go, what
   $100,000 was worth at each step.
4. **Consequences:** where it ended, the best and worst moment for the $100,000.
5. **The one-line restatement,** turned around.
6. **The vote:** a question with two answers for the comments.
7. The last sentence, word for word: "A new mystery chart goes live at midnight."
Its cover shows the real chart and the company's name.

## THE LEVEL: advanced, never basic (the owner, 2026-12-04: "the reels are way too basic ... they want to understand more complex things. that's what will get views and get people coming back")

The viewer knows the basics (a stock, a short, a candle, that a 50% loss needs a 100% gain, that buyers and sellers set the
price). Never spend a sentence teaching those. Today's chart is explained through the MACHINERY that really moved it, as deep
as the research allows: expectations versus results and guidance (not just "it beat"), options and implied volatility around
earnings, short interest and squeezes, index or fund flows, analyst rating changes and what they trigger, margin calls and
forced selling, gaps at the opening auction. Each cause is shown step by step: who did what, in what order, and why that moved
the price on that day. Only what the research supports; every figure computed from data.json.

## THE PLAYBOOK (the owner, 2026-12-04: "use this information for the content and the hooks etc for all reels")

**The topic** is today's chart; use PROVEN DEMAND for the FRAMING and the angle (which of its causes viewers want explained). The brief carries PROVEN DEMAND: the most watched market Shorts with their views.
Pick a topic whose demand is proven there (crashes and what really happened in them, dark pools, squeezes, high-frequency
trading, why a stock falls on good news...), at the advanced level. Take the topic and its framing, never a title, script or
picture. Question and mystery framings beat superlative facts: "What happens if...", "Why does...", "...hidden under...",
"The X that...".

**The script (audit every line against these before you finish; the review asks you to):**
1. Open a loop in the first 2 seconds and close it LATE: a question or a surprising true fact the viewer cannot resolve yet,
   answered near the end, so leaving early means never finding out.
2. Real numbers, not vague words: "in 36 minutes, $1 trillion" beats "very fast, a lot". Each number goes on screen as it is
   said, highlighted (the yellow marker).
3. Each line sells the next: end lines on tension ("...but that is not the strange part"), contrast ("It looked like a crash.
   It was a single order.") or a promise. Never end a line with everything resolved, until the end.
4. One idea per beat: one sentence, one visual change, 2 to 4 seconds. Two facts are two beats.
5. Concrete over abstract: compare to things people know (a queue at a shop, a car's brakes, a house deposit).
6. Earn the ending: close the opening loop, then ONE next step: today's chart, link in bio (said, and "memestreet.net" with "LINK IN BIO" on screen: a caption link cannot be tapped,
   the bio's can). Not a list of asks.

**Title and cover:** the title puts the subject first, then the hook, under 60 characters ("Dark pools: the market you can't
see"). The cover shows one striking object and 2 to 4 words that do NOT repeat the title.

**Length:** 45 to 60 seconds. Dense, not long: every beat earns its place.

**Glitches the robot looks for** (on top of the scene-change rules): titles overlapping during transitions; a number counter
flashing wrong in-between values (it rolls straight from one real value to the next, every frame a sensible number); flat,
ugly colour bands in gradients (add a little noise or use the stage's own lighting).
