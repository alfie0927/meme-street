# Formula: yesterday's stock, the whole story, 9:00 (the owner, 2026-12-05: "we can have the story of the stock at 9am"; 2026-12-06: the 23:30 shows the traders instead)

The reel is the ANSWER to yesterday's mystery chart, posted at 9:00 the morning after, while today's chart is live. data.json `today.revealed` has the
company, what it is, its window, its prices (day 0 is the first day of the game), what $100,000 became (peak, low, end) and the
researched facts with their dates and sources. Every claim comes from `today.revealed.research`; every figure is computed from
its data. Nothing invented.

## The form: a journey along the chart, with stops

The real price line (`today.revealed.prices`) is the ROUTE. The camera never stops travelling along it, from the first day to
the last, and it STOPS at each event on the way (four to six stops, in date order):
- **Each stop is one thing that happened**, with its date, and it gets its OWN animation that shows what happened, literally:
  the product launching, the earnings report landing, the analyst's downgrade, the lawsuit, the deal signed, the short sellers
  piling in. Never the same animation twice in a reel, never a caption over an empty route.
- **Between stops the camera keeps moving**: it travels along the line, climbs with the rallies, drops with the falls, swings
  round the turns. The $100,000 rides along and its value changes with the price (a real value at every frame).
- **The world of the journey is new every day** (a railway, a river, a ski run, a mountain road, a subway map, a race track, a
  mine shaft, a flight path...): pick one that fits the company and has never been used (the ledger lists the earlier devices).

## The script

1. **Frame 0 to 3 s:** "Yesterday's mystery chart on Meme Street" with the chart on screen and its name hidden ("???"), and a hook:
   the most surprising true thing about the ride (from the research and the prices), as a question or a contrast.
2. **The reveal** within the first 8 seconds: the company and, in a few words, what it does.
3. **The stops**, one to three sentences each: what happened that day, why it moved the price (the machinery: expectations
   against results, guidance, short interest, an index change, a downgrade and what it triggers, forced selling, a gap at the
   open; as deep as the research allows, never a lesson in basics), and what the $100,000 was worth there.
4. **The end of the route:** where it finished against where it began, and the best and the worst moment for the $100,000.
5. **One last fact with a sting** that turns the story round.
6. The ask: "Today's mystery chart is live now. Can you beat it? Link in bio", with "memestreet.net" and "LINK IN BIO" on screen.

## The look

New every day: another device, technique, colour world and typeface (the bans in the brief apply). It keeps: smooth, continuous
motion (KIT.md's scene-change rules; the camera eases, never jumps), Meme Street's captions (`KIT.msCaptions`), the real price
line, small date labels at each stop, the track Bob. Narrated.

**Title:** the company first, then the hook, under 60 characters. **Cover:** the route with the company's name and 2 to 4 words
that do not repeat the title. **Length:** 50 to 75 seconds.

## THE PLAYBOOK (the owner, 2026-12-04, for all reels)
Open a loop in the first 2 seconds and close it late; real numbers, each on screen as it is said (the yellow marker); each line
sells the next (end on tension, a contrast or a promise until the end); one idea per beat; concrete comparisons; one ask only.
Glitches the robot looks for: titles overlapping during transitions; a counter flashing wrong in-between values; flat colour bands.


## Posted at 9:00, the morning after its chart
The story is the ANSWER to yesterday's mystery chart (data.json `today` is yesterday's Daily, revealed). Say "Yesterday's mystery chart on Meme Street", never "today's". The ask: "Today's mystery chart is live now. Can you beat it? Link in bio".
