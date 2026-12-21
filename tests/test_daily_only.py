"""memestreet.net as just the Daily (2026-11-18): real charts named at the end, streaks without an account carried into
one, a member's freeze, history and archive, the admin numbers, the market standing still, and the site serving the
Daily and nothing else (MS_FULL_SITE unset)."""
import http.client as httpc
import json
import os
import tempfile
import unittest
from types import SimpleNamespace

from _helpers import IsolatedServer, join, make_engine, quiet
from test_server import http
import daily

def head(srv, path):
    """A request that does not follow a redirect: (status, Location)."""
    c = httpc.HTTPConnection("127.0.0.1", srv.port, timeout=10)
    c.request("GET", path)
    r = c.getresponse()
    out = (r.status, r.getheader("location"))
    c.close()
    return out


V = lambda n: SimpleNamespace(token=f"v:visitor{n:013d}", name="You", visitor=True)


def play(e, p, side=None):
    """One whole game: start, maybe a trade, and the two minutes run out."""
    e.daily_start(p)
    if side:
        e.now += 3
        e.daily_trade(p, side, 1.0)
    e.now += daily.LIVE + 1
    return e.daily_view(p)


class RealChartTests(unittest.TestCase):
    def test_the_stock_is_named_only_after_the_game(self):
        e = make_engine(5)
        quiet(e)
        p = join(e, "revealer")
        v = e.daily_view(p)
        self.assertTrue(v["real"])
        self.assertNotIn("ticker", json.dumps(v))
        st = e.daily_start(p)
        self.assertNotIn("real", st)
        self.assertEqual(st["price"], round(e._dchart()["chart"]["real"]["first"], 4))   # (the stock's real price, since 2026-11-23)
        e.now += 30
        self.assertNotIn("real", e.daily_poll(p))
        e.now += daily.LIVE
        g = e.daily_view(p)["game"]
        r = g["real"]
        self.assertNotIn("i", r)
        self.assertIn(r["ticker"], {x["t"] for x in daily.real_bank()})
        self.assertTrue(r["name"] and r["from"] < r["start"] < r["end"])
        cs = e.daily_game["chart"]["candles"]
        self.assertAlmostEqual(cs[-1][3] * r["k"], r["last"], delta=0.006 * r["k"] + 1e-9)   # shown x k = real
        self.assertAlmostEqual(g["hold"], r["last"] / r["first"] - 1, delta=0.01)
        self.assertIn(r["tf"], ("1 day", "2 days", "1 week"))                 # the timeframe, revealed with the name
        self.assertIn(v["tomorrow"]["tf"], ("1 day", "2 days", "1 week"))      # (tomorrow's timeframe, never its stock)
        self.assertNotIn("levels", st)
        for lv in g["levels"]:                                               # the levels it tested, only now
            self.assertIn(lv["kind"], ("support", "resistance"))
            self.assertTrue(all(daily.HISTORY <= k < daily.HISTORY + daily.LIVE and o in ("held", "broke", "fake break") for k, o in lv["tests"]))

    def test_the_best_short_is_the_fall_over_the_price_it_was_sold_at(self):
        cs = [[100, 100, 100, 100, 1]] * daily.HISTORY + [[100 - k * 0.5] * 4 + [1] for k in range(daily.LIVE + 1)]
        b = daily.DailyMixin._daily_best(cs[:daily.HISTORY + daily.LIVE])
        self.assertEqual(b["side"], "short")
        self.assertAlmostEqual(b["ret"], 1 - cs[daily.HISTORY + daily.LIVE - 1][3] / 100, places=6)   # (100 to 40.5: 59.5%, not 147%)

    def test_every_real_chart_has_levels_from_its_own_swings(self):
        bank = daily.real_bank()
        counts = [len(daily.rebased(x, i)["levels"]) for i, x in enumerate(bank)]
        self.assertGreater(sum(c > 0 for c in counts), 0.9 * len(bank))
        self.assertTrue(all(c <= daily.LEVELS_SHOWN for c in counts))
        self.assertGreaterEqual({x.get("tf") for x in bank}, {"1 day", "2 days", "1 week"})

    def test_the_charts_are_in_a_secret_order_sound_and_a_year_without_a_repeat(self):
        bank = daily.real_bank()
        self.assertGreaterEqual(len(bank), 365)
        for x in bank:
            self.assertEqual(len(x["c"]), daily.HISTORY + daily.LIVE)
            self.assertTrue(all(0 < lo <= min(o, c) <= max(o, c) <= h for o, h, lo, c, v in x["c"]), x["t"])
        d0 = daily.EPOCH_DAY + 30
        live = [i for i, x in enumerate(bank) if not x.get("p")]   # (played under an older bank)
        order = daily.schedule("salt-a", bank)
        self.assertEqual(sorted(order), live)                                # every chart once before any repeats
        for k in range(60):
            r = daily.real_chart("salt-a", d0 + k)["real"]
            self.assertEqual(r["i"], order[(d0 + k - daily.EPOCH_DAY) % len(order)]) if "on" not in r else None
        close = sum(1 for k, i in enumerate(order) for j in order[max(0, k - daily.TICKER_GAP + 1):k] if bank[j]["t"] == bank[i]["t"])
        self.assertLessEqual(close, len(order) // 50)                        # one stock comes back only after a long gap
        self.assertEqual(daily.real_chart("salt-a", d0), daily.real_chart("salt-a", d0))
        self.assertNotEqual([daily.real_chart("salt-b", d0 + k)["real"]["i"] for k in range(5)], [daily.real_chart("salt-a", d0 + k)["real"]["i"] for k in range(5)])   # (the salt decides)
        self.assertNotEqual(daily.real_chart("salt-a", d0, resets=1)["real"]["i"], daily.real_chart("salt-a", d0)["real"]["i"])
        self.assertIsNone(daily.real_chart("salt-a", d0, bank=[]))            # no bank: the model's chart instead
        self.assertEqual(daily.real_bank(os.path.join(tempfile.gettempdir(), "no-such-bank.json")), [])

    def test_each_day_names_one_event_and_not_one_from_the_last_week(self):
        bank = daily.real_bank()
        order = daily.schedule("events", bank)
        ev = daily.day_events(bank, order)
        self.assertTrue(all(len(e) <= 1 for e in ev))
        self.assertGreater(sum(1 for e in ev if e), 0.95 * len(ev))
        for n, e in enumerate(ev):
            if e:
                self.assertIn(e[0], bank[order[n]]["e"])
                self.assertNotIn(e, ev[max(0, n - 7):n])
        self.assertEqual(daily.real_chart("events", daily.EPOCH_DAY + 3, bank=bank)["real"]["events"], ev[3])

    def test_recent_charts_are_in_the_mix_and_say_where_their_data_is_from(self):
        bank = daily.real_bank()
        recent = [i for i, x in enumerate(bank) if x.get("src") == "hf"]
        self.assertGreater(len(recent), 0.15 * len(bank))                       # (about one day in five, 2026-11-27)
        self.assertTrue(all(bank[i]["d"][1] >= "2022" for i in recent))
        self.assertEqual(daily.rebased(bank[recent[0]], recent[0])["real"]["src"], "hf")   # (the page credits the library)
        self.assertNotIn("src", daily.rebased(bank[0], 0)["real"])

    def test_a_special_day_plays_its_stock_on_the_anniversary(self):
        import datetime
        bank = daily.real_bank()
        day = (datetime.date(2027, 1, 27) - datetime.date(1970, 1, 1)).days
        r = daily.real_chart("any", day, bank=bank)["real"]
        self.assertEqual((r["ticker"], r["on"]), ("GME", "2021"))
        self.assertTrue(r["start"] <= "2021-01-27" <= r["end"] and len(r["events"]) == 1)
        self.assertNotEqual(daily.real_chart("any", day, resets=1, bank=bank)["real"].get("on"), "2021")   # (a reset leaves it)
        self.assertTrue(any(bank[i].get("on") for i in daily.schedule("any", bank)))   # (kept in the order, so adding special days reshuffles no day)

    def test_the_mix_is_mostly_up_then_flat_then_down(self):
        bank = [x for x in daily.real_bank() if not x.get("p")]
        h = daily.HISTORY
        ends = [x["c"][-1][3] / x["c"][h - 1][3] - 1 for x in bank]
        up, down = sum(r >= .1 for r in ends) / len(ends), sum(r <= -.1 for r in ends) / len(ends)
        self.assertGreater(up, .45)                                          # (7 in 15 up, 4 flat, 3 down, 1 wild: the owner, 2026-11-25)
        self.assertGreater(up, 1.8 * down)
        self.assertGreater(1 - up - down, .2)

    def test_a_past_day_replays_by_its_stock_and_dates_not_its_place_in_the_bank(self):
        e = make_engine(5)
        quiet(e)
        bank = daily.real_bank()
        k = next(i for i, x in enumerate(bank) if x.get("p"))
        x = bank[k]
        d = e._dchart()
        d.setdefault("arch", []).insert(0, {"day": d["day"] - 1, "number": 1, "hold": 0.0,
                                            "real": {"i": 0, "ticker": x["t"], "start": x["d"][1], "tf": x.get("tf", "1 day")}})
        p = join(e, "replayer")
        p.visitor = False
        r = e.daily_past(p, 1)
        self.assertNotIn("error", r)
        self.assertEqual(r["real"]["ticker"], x["t"])

    def test_the_market_stands_still_and_the_house_still_plays(self):
        e = make_engine(5, house_bots=True)
        prices = {t: s.price for t, s in e.stocks.items()}
        for k in range(200):
            e.daily_tick(e.now + 60)
        self.assertEqual(prices, {t: s.price for t, s in e.stocks.items()})   # (no market: not a cent moved)
        e.daily_view(join(e, "watcher"))
        self.assertIsNotNone(e.daily_game["day"])


class StreakTests(unittest.TestCase):
    def setUp(self):
        self.e = make_engine(5)
        quiet(self.e)

    def test_a_visitor_keeps_a_streak_without_an_account(self):
        e, v = self.e, V(1)
        for day in range(3):
            st = play(e, v, "buy" if day == 1 else None)["stats"]
            self.assertEqual((st["played"], st["streak"], st["freezes"]), (day + 1, day + 1, 0))
            e.now += daily.DAY_SECONDS
        e.now += daily.DAY_SECONDS                                              # a visitor has no freeze: a missed day ends it
        self.assertEqual(e.daily_view(v)["stats"]["streak"], 0)
        self.assertEqual(len(e.daily_game["hist"][v.token]), 3)

    def test_signing_up_brings_the_streak_the_history_and_today(self):
        e, v = self.e, V(2)
        for _ in range(2):
            play(e, v, "buy")
            e.now += daily.DAY_SECONDS
        e.daily_start(v)                                                      # today, still running
        p = join(e, "newbie")
        self.assertTrue(e.daily_claim(p, v.token[2:]))
        self.assertNotIn(v.token, e.daily_game["stats"])
        e.now += daily.LIVE + 1
        out = e.daily_view(p)
        self.assertEqual((out["stats"]["played"], out["stats"]["streak"], out["stats"]["freezes"]), (3, 3, 1))
        self.assertEqual([r["number"] for r in e.daily_history(p)["rows"]], [out["number"], out["number"] - 1, out["number"] - 2])
        self.assertIn("newbie", [b["name"] for b in out["board"]])

    def test_logging_in_merges_and_a_day_both_played_counts_once(self):
        e, v = self.e, V(3)
        p = join(e, "veteran")
        for _ in range(3):
            play(e, p, "buy")
            e.now += daily.DAY_SECONDS
        play(e, p, "sell")                                                     # the account plays today on one device...
        play(e, v)                                                             # ...and as a visitor on another
        before = dict(e.daily_game["stats"][p.token])
        self.assertFalse(e.daily_claim(p, v.token[2:]))                       # (today's board keeps the account's game)
        st = e.daily_game["stats"][p.token]
        self.assertEqual((st["played"], st["streak"]), (before["played"], before["streak"]))
        self.assertAlmostEqual(st["sum"], before["sum"])
        self.assertEqual(len(e.daily_game["hist"][p.token]), 4)

    def test_a_freeze_is_earned_every_seven_games_two_at_most(self):
        e, p = self.e, join(self.e, "grinder")
        for k in range(15):
            st = play(e, p)["stats"]
            e.now += daily.DAY_SECONDS
        self.assertEqual(st["freezes"], daily.FREEZES)                        # 1 to start, +1 at 7, +1 at 14 capped at 2
        self.assertEqual(st["streak"], 15)

    def test_history_and_the_archive_are_a_members_and_replay_the_real_past(self):
        e, p, v = self.e, join(self.e, "historian"), V(4)
        first = play(e, p, "buy")
        e.now += daily.DAY_SECONDS
        self.assertTrue(e.daily_history(v)["need_account"])
        self.assertTrue(e.daily_archive(v)["need_account"])
        arc = e.daily_archive(p)["days"]
        self.assertEqual([a["number"] for a in arc], [first["number"]])
        self.assertEqual(arc[0]["ticker"], first["game"]["real"]["ticker"])
        self.assertAlmostEqual(arc[0]["mine"], first["game"]["ret"], places=5)
        past = e.daily_past(p, first["number"])
        self.assertEqual(len(past["candles"]), daily.HISTORY + daily.LIVE)
        self.assertEqual(past["real"]["ticker"], first["game"]["real"]["ticker"])
        self.assertIn("error", e.daily_past(p, first["number"] + 1))          # (today's stock is never in the archive)
        self.assertIn("error", e.daily_past(p, "x"))

    def test_the_front_page_shows_past_stocks_and_never_todays(self):
        e = self.e
        v = V(7)
        first = e.daily_view(v)
        self.assertEqual(first["tape"], [])
        self.assertNotIn("yesterday", first)                                # (nothing before the first day)
        gone = e._dchart()["chart"]["real"]["ticker"]
        play(e, V(8))
        e.now += daily.DAY_SECONDS
        now = e.daily_view(v)
        today = e._dchart()["chart"]
        self.assertEqual([x["ticker"] for x in now["tape"]], [gone])
        self.assertEqual(now["yesterday"]["real"]["ticker"], gone)
        self.assertEqual(now["yesterday"]["day"], now["day"] - 1)
        self.assertNotEqual(now["yesterday"]["candles"], today["candles"])
        self.assertNotIn(today["real"]["name"], json.dumps(now))
        e.daily_start(v)
        self.assertNotIn("yesterday", e.daily_view(v))                      # (not sent again once today's game is on)

    def test_the_admin_numbers_for_the_dashboard(self):
        e = self.e
        a, v = join(e, "member"), V(5)
        e.daily_event(v, "share")
        e.daily_event(v, "nonsense")
        e.daily_event(v, "finish")
        e.daily_event(SimpleNamespace(token="v:reelbot0123456789ab", name="You", visitor=True), "finish")
        e.daily_start(v, ref="ig_bio")
        e.daily_start(a, ref="Bad Ref!")
        e.daily_start(SimpleNamespace(token="v:reelbot0123456789ab", name="You", visitor=True))   # (the reel pipeline: never a person)
        e.now += daily.LIVE + 1
        out = e.daily_admin()
        t = out["today"]
        self.assertEqual((t["people"], t["visitors"], t["refs"], t["ev"]), (1, 1, {"ig_bio": 1}, {"share": 1, "finish": 1}))
        self.assertEqual(t["new"], 2)
        self.assertEqual((out["members"]["players"], out["visitors"]["players"]), (1, 1))
        e.now += daily.DAY_SECONDS
        play(e, v)
        out = e.daily_admin()
        self.assertEqual(out["days"][0]["stock"], out["stocks"][0]["stock"])
        c = next(c for c in out["cohorts"] if c["day"] == out["days"][0]["day"])
        self.assertEqual((c["new"], c["members"], c["d1"], c["again"]), (2, 1, 1, 1))
        self.assertIn(("ig_bio", 1), out["refs"])
        self.assertEqual(out["archive"], 1)
        h = out["habit"]                                                    # (the coming-back numbers, 2026-11-25)
        self.assertEqual((h["dau"], h["wau"], h["d1"]["of"], h["d1"]["back"]), (1, 2, 2, 1))
        self.assertEqual((h["curve"][0]["k"], h["curve"][0]["of"], h["curve"][0]["back"]), (1, 2, 1))
        self.assertEqual(h["series"][-1]["players"], 1)
        self.assertEqual(sum(h["games"].values()), 2)


class SiteTests(unittest.TestCase):
    def test_memestreet_net_is_the_daily_and_nothing_else(self):
        with IsolatedServer(settings={"daily_chart": True}, env={"MS_FULL_SITE": ""}) as srv:
            status, text, _ = http(srv, "/")
            self.assertEqual(status, 200)
            self.assertIn("Meme Street: The Daily Trading Game", text)
            self.assertNotIn("<!--", text[:text.index("<title>")].split("-->")[-1])   # (the title is not inside a comment)
            self.assertIn('<link rel="canonical" href="https://memestreet.net/">', text)
            self.assertIn("One real stock.", text)                              # (the opening words, before the script)
            self.assertIn("got +3.1% on Meme Street #9", http(srv, "/?vs=Sam~310~9")[1])
            for path in ("/learn", "/portfolio", "/stock/ABC", "/lessons/stocks-shares", "/shop", "/vs", "/about", "/learn?l=x"):
                self.assertEqual(head(srv, path), (301, "/"), path)
            for path in ("/privacy", "/terms", "/robots.txt", "/admin", "/daily"):
                self.assertEqual(http(srv, path)[0], 200, path)
            self.assertIn("Meme Street Daily", http(srv, "/admin")[1])
            self.assertEqual(head(srv, "/ig"), (307, "/?ref=ig_bio"))                # (the Instagram bio's invite link)
            self.assertEqual(http(srv, "/api/portfolio")[0], 410)
            self.assertEqual(http(srv, "/api/learn")[0], 410)
            self.assertEqual(http(srv, "/api/shop/checkout", "POST", {})[0], 410)
            sm = http(srv, "/sitemap.xml")[1]
            self.assertEqual(sm.count("<loc>"), 1)
            h = {"X-Visitor": "q" * 20}
            self.assertTrue(json.loads(http(srv, "/api/daily", headers=h)[1])["real"])
            self.assertIn("candles", json.loads(http(srv, "/api/daily/start", "POST", {"ref": "reel"}, headers=h)[1]))
            self.assertTrue(json.loads(http(srv, "/api/daily/event", "POST", {"kind": "share"}, headers=h)[1])["ok"])
            self.assertTrue(json.loads(http(srv, "/api/daily/history", headers=h)[1])["need_account"])
            self.assertEqual(head(srv, "/play"), (307, "/?ref=reel"))


if __name__ == "__main__":
    unittest.main()
