# Formula: the game promo, 16:00 (the owner, 2026-12-05: "the promos should be unique each time but still promoting the website")

Why it exists: from 23 to 27 November the reels SOLD THE GAME ("Daily #23 is live", "Wordle, but for stocks", "Higher or
lower?", a story that opened on today's mystery chart) and 2 to 6 people played a day. From 29 November the reels explained
market machinery and stopped showing the game: the views stayed (110 to 400 a reel), the players fell to none. This reel is
the one a day whose whole job is to make a stranger open memestreet.net and play today's chart.

## What it is about: THE GAME, every time

The subject is Meme Street's Daily itself (data.json `game` and `today`): one REAL stock chart a day with its name hidden,
$100,000 of practice money, two minutes to buy, sell or short, then the reveal of what the stock was; free, no account, no app;
a new chart at midnight UTC; a streak for every day in a row. Show the game being PLAYED: the hidden chart, the money moving,
a trade, the clock, the reveal, the result.

Each promo takes a DIFFERENT angle (the ledger shows the earlier ones; never repeat an angle or a device). Some angles:
- a dare: today's first 60 days (`today.history_60_days`, the only part of today's chart you may show) and "what would you do?";
- a past chart's twist (`charts`: the company, what $100,000 became): "this one fooled most people", then the reveal;
- how a round feels, second by second, from the first candle to the reveal;
- "Wordle, but for stocks": the habit, the streak, one chart a day for everyone;
- a challenge with a number: "turn $100,000 into more in two minutes";
- a comparison the viewer knows (a quiz show, a scratch card, a weather forecast, a poker hand) shown, not just said;
- your money in a past chart: the best and worst moment for the $100,000, and the one decision between them.
Never invent a result, a player, a score or a count of players: only what data.json holds.

## The script

1. **Frame 0 shows the game** (the mystery chart with "???", the $100,000, a candle racing) and the first words say what it is or
   dare the viewer. A stranger knows within 2 seconds this is a game they can play.
2. **The hook is a question they want to answer by playing**, never answered in the reel when it is about today's chart.
3. **Show one round** or one moment of one, fast, concrete, with real numbers from data.json.
4. **The ask, once, at the end:** today's chart is live, link in bio. "memestreet.net" with "LINK IN BIO" under it, large, the last
   2 seconds or more. Free, two minutes, no account.
Words: plain, short, "you". No market lecture: one fact about markets at most, and only if it makes the dare sharper.

## The look: NEW every time

Every promo looks unlike every earlier reel: another device, technique, colour world, typeface and track (the bans in the brief
apply). It may be narrated or silent. What stays: smooth motion (the scene-change rules in KIT.md), Meme Street's captions
(`KIT.msCaptions`) when narrated, the real price line when a chart is shown, and the ending card.

**Title:** the game first, then the hook, under 60 characters. **Cover:** the hidden chart or the $100,000, with 2 to 4 words that
do not repeat the title. **Length:** 30 to 50 seconds.
