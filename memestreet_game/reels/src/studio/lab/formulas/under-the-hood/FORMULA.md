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
- **Sound:** a quiet, steady beat under the voice; ticks on counters, a click on each label, a soft pop on moves (never a whoosh or a ding: the owner hates them, 2026-12-05).

## Meme Street's version

The thing explained is a piece of the market's machinery at the level below (never a basic idea). Follow ONE of them through the machinery step by step (the order book, buyers and sellers, a trade, a candle drawn
from thousands of trades...). Use only facts that are plainly true of how markets work; no invented statistics. Then one
"and that's why" points at the game: on Meme Street you trade a real chart like that with $100,000 of practice money, name hidden,
two minutes. The ask: "Today's chart is live, link in bio" with memestreet.net and LINK IN BIO on screen.

## THE LEVEL: advanced, never basic (the owner, 2026-12-04: "the reels are way too basic. people know what a short is, and they know why when a stock goes down 50% it takes way more to get back. they want to understand more complex things. that's what will get views and get people coming back")

The viewer already knows the basics: what a stock, a share, a short, a candle, a chart, a dividend, a bull and a bear market are;
that a 50% loss needs a 100% gain; that percent moves compound; that prices are set by buyers and sellers. NEVER explain those,
not even as the main idea of a reel. They are at most a half-sentence on the way to the real subject.

The subject is a piece of the market's MACHINERY that most retail traders have heard of but could not explain, followed step by
step with the real mechanics (who does what, in what order, with what money, and why the price moves). The viewer should leave
knowing something their friends do not. Examples of the level (pick one, or anything as deep; never a topic in the earlier stories):
- a gamma squeeze: why market makers who sold call options must buy the stock as it rises, and how that feeds itself
- payment for order flow: who really fills a "free" trade, and where the money comes from
- the opening and closing auctions: why a stock gaps at 9:30, and why so much volume trades in the last second
- how an ETF stays at its fair price: authorised participants, creation and redemption baskets
- index rebalancing: why a stock jumps the day it is added to the S&P 500, and who front-runs it
- delta hedging and pinning: why prices cluster at round strikes on options expiry day
- short interest, borrow fees and the squeeze: days to cover, recalls, why shorts are forced to buy
- dark pools and hidden liquidity: why the order book you see is not the whole market
- VWAP and TWAP execution: how a fund buys a billion dollars of stock without moving the price, and how others spot it
- implied volatility crush: why a stock can beat earnings and the options still lose
- circuit breakers and limit up / limit down halts: what really happens in the pause
- the earnings "whisper" number and guidance: why beating the forecast is not enough
- stock buybacks: how they move the price and the earnings per share
- margin calls and forced selling: how a fall turns into a cascade
- market makers and the spread: how they earn, and why they widen it in panic
- futures, fair value and the overnight move: why the market "opens" before it opens
Facts must be plainly true of how these work; no invented statistics, no figures you cannot compute from data.json. When a
real chart in data.json shows the mechanism (a gap, a squeeze, an earnings drop), use it as the proof.

The script still follows the formula: the paradox a viewer cannot explain, the question, the flat answer that sounds wrong,
then the mechanism step by step, each step one magnified picture. Depth is in the steps, not in jargon: name each term once and
show what it means in the picture.

## THE PLAYBOOK (the owner, 2026-12-04: "use this information for the content and the hooks etc for all reels")

**The topic: proven demand, never taste.** The brief carries PROVEN DEMAND: the most watched market Shorts with their views.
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
