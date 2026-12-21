# Formula: today's traders, 23:30 (the owner, 2026-12-05: "test making the daily reel like this ... where it shows where people's trades are, who did the best, and where they placed their trades etc etc"; "it needs to look like there are traders so use the house traders names in the reel too")

The reel is the ANSWER to today's mystery chart, told through the people who traded it. It posts half an hour before the next
chart. data.json `today.revealed` has the company, its window and its prices (day 0 is the first day of the game);
`today.board` has everyone who finished today's chart, best first: their name, their return, what their $100,000 became and
every trade (`day` is the index in `revealed.prices`, `action` is buy, sell, short or cover, `price` what they paid or got).
Every name, result and trade comes from `today.board`; every figure is computed from the data. Nothing invented.

## The form: the chart as a map of everyone's trades

The real price line (`today.revealed.prices`) is the stage. On it, the traders' trades appear where they really happened:
a marker for each buy, sell, short and cover at its day and price, with the trader's name.
- **The crowd first:** the line draws itself while the trades pop on in time order, so the viewer sees where the crowd piled
  in (the busiest days) and where it ran.
- **The best trader:** follow their trades one by one along the line, their $100,000 counting as it goes, then their result.
- **The worst trader:** the same, and the one decision that cost them (bought the top, sold the bottom, shorted a rally).
- **The move nobody caught**, when the data shows one: the best entry and exit the chart offered against what the board did.
- The board as a ranking at the end: the top few names with their returns (real numbers from `today.board`).
Pick what the day's data makes most dramatic (a crowd that all lost, one trader who beat everyone, a split board); use the
real count of traders on the board, never a bigger one.

## The script

1. **Frame 0 to 3 s:** the price line is already drawing and the traders' marks are landing on it, large. Ask ONE guess the board answers, in words that
   need no market knowledge ("One of these 66 traders finishes last. Which one?"). No return, no ranking and no finished line before the last
   quarter: the outcome is what the viewer waits for. (The 6 Dec reel that held 76% opened on a guess; those that opened on the result held 46%.)
2. **The reveal** within the first 8 seconds: the company, in a few words.
3. **The crowd, the best, the worst** (above), each with what the price did there and why when it matters.
4. **The board:** the top names and returns.
5. The ask: "Can you beat them?", then word for word, last: "A new mystery chart goes live at midnight. Link in bio.", with "memestreet.net" and "LINK IN BIO"
   on screen.

## The look (the owner, 2026-12-06: "it should have better music (and no whewwww and stupid sound effects i hate), and the chart should look a bit more realistic (i like the 8bit pixel style but it's hard to tell it's actually a chart)")

New every day: another device, colour world and typeface, but the CHART is always readable as a real stock chart at a glance:
real candlesticks (green and red bodies with wicks) or a clean price line, a price axis with a few labelled prices, dates
along the bottom, faint gridlines, the price tag at the current point. The style can dress the frame around it (pixel art, a
board game, a stage), never the chart itself into blocks or shapes nobody would read as a chart. The trade markers sit on it at
their real day and price, with the trader's name. Smooth motion (KIT.md's scene-change rules), the guide's captions
(`KIT.msCaptions`), narrated, one of the formula's tracks. Sound: GUIDE 4.7 (an SFX on every visual event).

**Title:** the winner or the story of the board first, under 60 characters. **Cover:** the chart with the markers and 2 to 4
words that do not repeat the title. **Length:** 40 to 65 seconds. Posted ONCE, on the main channel: no Trial Reels.

## THE PLAYBOOK (the owner, 2026-12-04, for all reels)
Open a loop in the first 2 seconds and close it late; real numbers, each on screen as it is said (the yellow marker); each line
sells the next (end on tension, a contrast or a promise until the end); one idea per beat; concrete comparisons; one ask only.
Glitches the robot looks for: titles overlapping during transitions; a counter flashing wrong in-between values; flat colour bands.
