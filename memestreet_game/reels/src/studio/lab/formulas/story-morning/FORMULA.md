# Formula: yesterday's stock, the story, 9:00 (the owner, 2026-12-06: "the new format is the wayfair, electronic arts, etsy reels. what i wanted you to do was to use this style but go more into the story, less about the chart. like smooth camera zooms into different scenes that show what's going on from the outside and what happend in the markets etc over that time period. this is what the new 9am reel should be")

The look is the one of the Wayfair, Electronic Arts and Etsy reels (2, 4 and 1 December): premium 3D objects on a dark studio
stage, the camera pushing into them, tiny monospace labels, Meme Street's captions, the frames in `ref/` (take the FORM, PACING
and LOOK; never the host, the subjects, the words or the figures). What changes is the subject: the STORY of the stock, told
through scenes, with the chart only a small part.

The reel is the ANSWER to YESTERDAY's mystery chart, posted at 9:00 while today's chart is live. data.json `today.revealed` is
yesterday's chart: the company, what it is, the window, its prices (day 0 is the first day of the game), what $100,000 became,
and the researched facts with their dates and sources. Every claim comes from `today.revealed.research`; every figure is
computed from the data. Nothing invented.

## MORE STORY (the owner, 2026-12-06, again: "the 9am story reel should be MORE storytelling, with animation as i described before")

The reel is a short film with a plot, told by a narrator, never a list of what happened. Before writing a line, find in
`today.revealed.research` the STORY the facts tell and write it down for yourself in four parts:
- **Who** the story is about: the company, or one real public person the research names (the founder, the boss), or a
  stand-in the viewer can be (a shopper, a worker, a small investor holding the $100,000). One main character, all reel.
- **What they wanted** and **what stood in the way**: the bet, the plan, the promise; the rival, the debt, the headline,
  the customers who stopped coming. That conflict is the spine; every scene pushes it forward.
- **The turn**: the moment everything changed (the earnings call, the deal, the recall, the downgrade). It sits about two
  thirds in, gets the most time, and the camera slows for it.
- **How it ended** for the main character and for the $100,000, and the one line that makes the viewer see it differently.
Each scene is a beat of that plot, not a fact: say what the character did or felt, then what the market did about it and why.
Use time words that carry the viewer along ("by March", "three weeks later", "that night"), cause words ("so", "but",
"which meant"), and end most lines on a question the next line answers.

## The animation: scenes the camera travels through (as the owner described: "smooth camera zooms into different scenes that show what's going on from the outside and what happend in the markets")

- **Four to six scenes**, in date order, each a PLACE where a beat of the plot happened, built as premium 3D like a product
  shot: the factory or warehouse, the store shelf or the app on a phone, the boardroom with the plan on the table, the street
  outside the shop, the news desk the night the headline broke, the trading floor or the order book when the price moved,
  the customers' living room. Outside the company (customers, rivals, the economy) AND inside the market (earnings against
  expectations, a downgrade, short sellers, the gap at the open).
- **Everything is animated, all the time.** Each scene is alive: figures walk, turn, point, slump or cheer; trucks leave,
  doors open, screens flicker on, a newspaper lands, boxes pile up or empty out, lights go off floor by floor. The thing the
  narrator says is the thing that MOVES on screen at that moment.
- **The camera travels in one continuous take.** Smooth, eased zooms and glides from one scene to the next (pull back out of
  one, fly across the town or the map, push into the next), never a cut, never a fade to black. Inside a scene it pushes in
  to the detail that matters (the magnified cross-section of the look) and pulls back out.
- **People carry the story.** The main character appears in at least three scenes as a simple, well-made figure with a clear
  face and pose that shows the feeling of the beat. Others (shoppers, workers, traders) fill the scenes in small groups. No
  host and no narrator on screen.
- **The chart is a prop, small.** It opens the reel (the mystery chart, "???"), appears once or twice inside a scene (a screen
  on the trading floor, a paper on the desk) with the real value at that moment, and closes it. Never the stage of the reel.
- **The $100,000** is a real value at each scene (a monospace counter, or an object that fills or empties).

## The script

1. **The opening (0 to 3 s):** the hook (see "hooks" in KIT.md: five different openings, each true), spoken over a scene that
   is already moving. The best openings start inside the conflict ("In March, Target's own customers stopped coming in.").
2. **The reveal** within 8 seconds: "Yesterday's mystery chart on Meme Street was <name>", and what the company does.
3. **The plot, scene by scene:** who, what they wanted, what stood in the way, in date order, and why each beat moved the price.
4. **The turn**, slower, the biggest scene.
5. **Where it ended** for the character and for the $100,000 (best and worst moment too), and one line that turns it round.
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
- **Sound:** one of the formula's real-instrument tracks, quiet under the voice; a soft tick on a counter at most. Never a whoosh, ding, pop or cartoon sound, never comedy music (the owner, 2026-12-06).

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

**Length:** 50 to 75 seconds. Dense, not long: every beat earns its place.

**Glitches the robot looks for** (on top of the scene-change rules): titles overlapping during transitions; a number counter
flashing wrong in-between values (it rolls straight from one real value to the next, every frame a sensible number); flat,
ugly colour bands in gradients (add a little noise or use the stage's own lighting).
