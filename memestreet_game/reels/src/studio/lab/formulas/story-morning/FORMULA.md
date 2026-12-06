# Formula: yesterday's stock, the story, 9:00 (the owner, 2026-12-06: "the new format is the wayfair, electronic arts, etsy reels. what i wanted you to do was to use this style but go more into the story, less about the chart. like smooth camera zooms into different scenes that show what's going on from the outside and what happend in the markets etc over that time period. this is what the new 9am reel should be")

The look is the one of the Wayfair, Electronic Arts and Etsy reels (2, 4 and 1 December): premium 3D objects on a dark studio
stage, the camera pushing into them, tiny monospace labels, Meme Street's captions, the frames in `ref/` (take the FORM, PACING
and LOOK; never the host, the subjects, the words or the figures). What changes is the subject: the STORY of the stock, told
through scenes, with the chart only a small part.

The reel is the ANSWER to YESTERDAY's mystery chart, posted at 9:00 while today's chart is live. data.json `today.revealed` is
yesterday's chart: the company, what it is, the window, its prices (day 0 is the first day of the game), what $100,000 became,
and the researched facts with their dates and sources. Every claim comes from `today.revealed.research`; every figure is
computed from the data. Nothing invented.

## The form: the story through scenes, the camera moving from one to the next

- **Scenes, not a chart.** Four to six scenes, in date order, each a place where part of the story happened, built as premium
  3D like a product shot: the factory or the warehouse, the store shelf or the app on a phone, the boardroom table with the
  plan on it, the news desk the day the headline broke, the trading floor or the order book when the price moved, the
  customers' living room. What was going on OUTSIDE (the company, its customers, its rivals, the economy) and what happened IN
  THE MARKET over that time (earnings against expectations, a downgrade, short sellers, fund flows, the gap at the open).
- **The camera travels.** Smooth, continuous zooms and glides from one scene to the next (pull back out of one, fly across,
  push into the next), never a cut, never a fade to black; inside a scene it pushes in to the detail that matters (the
  "magnified" cross-section of the look) and pulls back out.
- **People, sometimes.** A simple figure where a person carries the moment (the boss making the bet, a shopper who stays
  away, a trader at a screen). No host, no narrator on screen.
- **The chart is small.** It appears at the start (the mystery chart, "???"), once or twice on the way as an object in a
  scene (a screen on the trading floor, a paper on the desk) with the real value at that moment, and at the end. Never the
  stage for the whole reel.
- **The $100,000** is a real value at each scene (a monospace counter, an object that fills or empties).

## The script

1. **The opening (0 to 3 s):** the hook (see "hooks" in KIT.md: five different openings, each true). The scene is already moving.
2. **The reveal** within 8 seconds: "Yesterday's mystery chart on Meme Street was <name>", and what the company does.
3. **The story, scene by scene:** what happened, in date order, and why each thing moved the price (the machinery, below).
4. **Where it ended** against where it began, and the best and worst moment for the $100,000.
5. **One line that turns the story round.**
6. **The ask, word for word at the end:** "Today's mystery chart is live now. Link in bio", with "memestreet.net" and
   "LINK IN BIO" on screen.

**Title:** the company first, then the hook, under 60 characters. **Cover:** one striking object from the story and 2 to 4
words that do not repeat the title.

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
- **No host.** (the owner, 2026-11-30: "i dont like the guy being there... get rid of him".) A simple figure only where a person
  carries the moment of the story; the objects and scenes ARE the picture: they fill the frame down to the captions at about y 1480.
- **Captions: Meme Street's own, never the model's** (the owner: "make the text captions more unique to my style"). Draw them with
  `KIT.msCaptions(ctx, t, {y: 330})` on top of everything: heavy capitals, words lighting up as said, the key word black on a
  tilted yellow marker. Nothing else sits in the band y 260 to 420. No blue selection boxes.
- **Camera:** slow, smooth, continuous: push-ins, gentle orbits, a slide from one object to the next. Never a shake.
- **Rhythm:** a new picture or a new step every 2 to 3 seconds; something in the picture changes with every line.
- **Sound:** a quiet, steady beat under the voice; ticks on counters, a click on each label, a soft pop on moves (never a whoosh or a ding: the owner hates them, 2026-12-05).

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

**Length:** 45 to 70 seconds. Dense, not long: every beat earns its place.

**Glitches the robot looks for** (on top of the scene-change rules): titles overlapping during transitions; a number counter
flashing wrong in-between values (it rolls straight from one real value to the next, every frame a sensible number); flat,
ugly colour bands in gradients (add a little noise or use the stage's own lighting).
