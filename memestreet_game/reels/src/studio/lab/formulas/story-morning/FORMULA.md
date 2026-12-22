# Formula: yesterday's stock, the story, 9:00

The owner: "go more into the story, less about the chart ... smooth camera zooms into different scenes that show what's going
on" (2026-12-06), and "the 9am story reel should be MORE storytelling, with animation". A short film about ONE thing that
somebody did, told with the real facts of yesterday's mystery chart. Not the company's year. Not a list of results.

Source: data.json `today.revealed` (company, window, prices, `your_100000`, `research`). Every claim comes from
`research.facts` or `research.numbers`; every money figure is computed from the prices. Nothing invented: no thoughts, quotes,
motives or feelings the research does not give. A fact marked "reported" carries its outlet's name small on screen.

Evidence (21 Dec 2026): 1,774 company-story Shorts of 59 channels, ranked inside their own channel; the scripts of 29 winners
against 47 losers of the same 15 channels. Winners had twice the "he/she/his/her", more than twice the "said, refused, sued,
offered", more "but/so/then/because", fewer numbers, less market talk. Titles about stocks, shares, earnings and investing ranked
lowest; titles where somebody refuses, rejects or laughs ranked highest. 46 of the 59 channels sit at a median of 1,300 views or less.

## Step 1. Find the story (write this at the top of plan.md before anything else)

Read all of `research.facts`. For each fact ask: did a PERSON or a company DO something you could film? Pick the ONE with the
strongest gap between the act and what followed. Then fill in this sentence, in under 30 words, with no market word in it:

    [Who] did [one act you can see]. Everyone would expect [A]. Instead [B]. Because [the hidden reason].

Prefer, in this order: (1) an act that backfired, or that worked when it looked mad; (2) somebody refused, was turned down, sued,
fired or threatened; (3) a mistake or a gap a stranger can picture (a server with one lock); (4) a product and the odd reason it
is made or sold that way. An earnings beat, an analyst's rating, a buyback or "the stock rose 50%" is never the story. It may be
the consequence.
If a customer, a worker or a shopper would not care about your sentence, pick another fact.
Then throw facts away: keep the act, ONE obstacle, ONE turn, the ending. Four dated events at most. A fact that does not cause
the next one is cut, however good it is.

## Step 2. The script: 105 to 135 words, 11 to 15 short lines, 42 to 62 seconds

| Beat | Seconds, about | Words | What it does |
|---|---|---|---|
| 1. The act | 0 to 7 | 14 to 20 | Who did what, and the result that does not fit. |
| 2. The question | 7 to 12 | 6 to 12 | Who they are in five words, then the question a stranger now has. |
| 3. The doubt | 12 to 18 | 12 to 18 | What they wanted, or what stood in the way. |
| 4. How it works | 18 to 27 | 18 to 25 | The one hidden mechanism that explains the gap in beat 1. |
| 5. The turn | 27 to 40 | 20 to 28 | Someone hits back, or it goes wrong. The biggest scene, the slowest camera. |
| 6. The money | 40 to 44 | 7 to 12 | What $100,000 became. |
| 7. The verdict and the game | 44 to 58 | 26 to 32 | A question people can argue about, what Meme Street is, the ask. |

**Line 1** is a complete little story: a brand everybody knows (the company is the actor: no real person is named, RULEBOOK), a verb you can film, a result that sounds wrong.
20 words at most, one big number, no date.
- Good: "General Motors took the work away from five of its own car plants. By lunchtime, its stock was up nearly 6%."
- Bad: "More than 70% of this company's engine revenue comes after the sale." (a statistic: nobody does anything)
- Bad: "Take-Two paid $108.9 million for its own stock. By the end of February, it touched $84.63 a share." (two sums to compare)
- Bad: "Five days in, $100,000 in Coinbase was up 5%." (a chart read aloud)

**Never spend line 2 on us.** "Yesterday's mystery chart on Meme Street was ..." means nothing to a stranger at second 5. The
company is named inside the story, in line 1 or 2. Meme Street comes in beat 7, where it explains the ask.

**Every line is joined to the one before** by but, so, because, then, or until. Read the script with "and then" between the lines:
wherever that is the best join, a line is missing its cause or should be cut.

**Say it, do not report it.**
- they, it. Verbs people do: refused, paid, called, promised, threatened, walked in, walked out.
- No more than 5 numbers in the whole script, the $100,000 included. Round them for the ear ("nearly 6%", "about $6 billion").
- No more than 2 dates. Use "the next day", "six weeks later", "by May" for the rest.
- Never "a share" sums side by side ("$1.66 against $1.43"). Say "far more than Wall Street expected"; the sums may be small on screen.
- No analyst ratios, forecasts, guidance, basis points or "beat". Market words in at most three lines.
- Sentences of 6 to 16 words. Vary them. One very short line right after the turn.

**The mechanism (beat 4) is where the depth goes** (the owner: "never basic"). One mechanism, two or three lines, said through this
story's own things: expectations, a buyback, a short squeeze, forced selling, why a stock jumps on bad news. Never define a stock,
a short or a percent. No second mechanism.

**Hold the answer back.** The question of beat 2 is answered in beat 4 or 5, not before. At the turn, open a second one ("Traders
weren't looking at the plants. Somebody else was."). The result of the $100,000 is not on screen before beat 6.

**The last lines, in this order:**
1. A question with two honest answers ("Would you have bought it that morning?").
2. One plain line saying what the game is: "That was yesterday's mystery chart on Meme Street: a real stock, name hidden, two minutes
   to trade."
3. Word for word, last: "This is today's mystery stock. Up or down next? Play it free, link in bio." Nothing is spoken after it. "memestreet.net" and
   "LINK IN BIO" are on screen for these last 2 seconds or more, while the camera glides back to the opening shot (the loop).

**Title:** the company first, then the gap, under 60 characters. **Frame-0 words:** 2 to 5, the act and the odd result, never the
spoken line again. **Cover:** the person or thing of line 1 at the moment of the act, 2 to 4 words that do not repeat the title.
**concept.story** in reel.json: the sentence from Step 1.

## Step 3. The picture: film what happened

- **Literal, never a metaphor.** Show the place and the thing in the sentence: the plant going dark, the letter on the desk, the shelf
  emptying. No fortune cookies, chess pawns, thermometers, scales, rings or coin piles standing in for a company. If the narrator
  says "five plants", five plants are in the frame.
- **Test:** with the sound off, could a stranger say what is HAPPENING in each scene? "A padlock" is a thing. "Someone gets in through the
  one door with no lock" is happening.
- **Five or six scenes, each a place**, joined by one smooth travelling camera or a 0.3 to 0.5 s cross-fade. One scene lasts one to three
  lines, never more than 9 seconds. Never return to a scene unless something in it has changed.
- **Frame 0 is the middle of the act**, already moving: the main character or product fills 50% or more of the picture.
- **The main character** is in at least three scenes, large: from the waist up, the face at least 220 px high, with eyes, brows and a mouth that
  change with the beat. A tiny figure at the edge does not count. People are nameless figures (a boss, a guard, a shopper): never a real person's name or likeness. No host and no narrator on screen.
- **What the voice says is what moves**, on the word. A new event in the picture every 2 to 3 seconds.
- **The chart is a prop**, once or twice, small, on a screen or a paper inside a scene. The $100,000 counter shows only in beats 1, 5 and 6.
- **The look** is the one in `ref/`: premium 3D, soft studio light, real materials, dark stage with a faint vignette. Copy the form, never
  the subjects. Light the subject so that it stands clear of the dark.
- **Words on screen:** the frame-0 title, then one label or one number at a time, 64 px or larger. Words stay between y 250 and y 1320: the captions
  sit below that. No label lies on another label, on a number, or on a face. A counter box and a title never share the lower half.
- Captions: `KIT.msCaptions(ctx, t)`, last, every frame. Sound: GUIDE 4.7, an SFX on every visual event, a quiet bed from the formula's tracks,
  almost nothing under the first line of the turn.

## Step 4. Check your own script before the code (write the answers in plan.md)

1. Cover the company's name. Is it still a story worth telling a friend? If not, go back to Step 1.
2. Underline the verbs in lines 1 to 5. Are at least four of them things a camera can see?
3. Count: words 105 to 135, numbers 5 or fewer, dates 2 or fewer, dated events 4 or fewer.
4. Take out any one line. If the story still makes sense, leave it out.
5. Which line answers the question of beat 2? It comes in beat 4 or later.
6. Does any line before beat 7 mention Meme Street or "mystery chart"? Move it.
7. Is every claim in `research`, and every cause the research's own? If the research gives no reason for a move, say what happened and stop.

## Worked example (GM, a past chart: learn the shape, never reuse the words)
General Motors took the work away from five of its own car plants. By lunchtime, its stock was up nearly 6%. / So why were traders cheering? / It
had just earned far more than Wall Street expected. / But a stock is priced on future profit, and her plan would save about $6 billion a year. / Traders weren't looking at the
plants. / Somebody else was. / The next day, the White House threatened to cut all of GM's subsidies. / The stock fell. / Then, in May, trade fights with China and Mexico hit it
again. / $100,000 in GM still ended at $110,009. / Would you have bought it that morning? / That was yesterday's mystery chart on Meme Street: a real stock, name hidden, two
minutes to trade. / This is today's mystery stock. Up or down next? Play it free, link in bio.
