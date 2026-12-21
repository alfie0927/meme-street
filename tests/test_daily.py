"""The Daily Chart (daily.py): the day's chart (the same for everyone, made by the price model, volatile, saved), a game
(the candles shown one a second and never ahead, trades at the last close, the end), one game a day, the board, the
day changing over, and the endpoints."""
import json
import math
import os
import statistics
import tempfile
import time
import unittest

from _helpers import IsolatedServer, engine, join, make_engine, quiet
from test_server import http
import daily


class ChartTests(unittest.TestCase):
    def test_the_chart_is_the_same_for_the_same_seed_and_sound(self):
        a, b, c = daily.make_chart(7), daily.make_chart(7), daily.make_chart(8)
        self.assertEqual(a, b)
        self.assertNotEqual(a["candles"], c["candles"])
        self.assertEqual(len(a["candles"]), daily.HISTORY + daily.LIVE)
        for o, h, lo, cl, v in a["candles"]:
            self.assertTrue(0 < lo <= min(o, cl) <= max(o, cl) <= h, (o, h, lo, cl))
            self.assertGreaterEqual(v, 0)

    def test_it_is_volatile_and_varies_from_day_to_day(self):
        ranges, vols = [], []
        for seed in range(30):
            ch = daily.make_chart(500 + seed)
            live = ch["candles"][daily.HISTORY:]
            ranges.append(max(c[1] for c in live) / min(c[2] for c in live) - 1)
            vols.append(ch["vol"])
        self.assertGreater(statistics.median(ranges), 0.06)          # the price usually swings 10% or more...
        self.assertGreater(max(ranges), 2 * min(ranges))              # ...more on some days than on others
        self.assertGreater(max(vols), 2 * min(vols))

    def test_the_moves_are_not_a_plain_random_walk(self):
        """The price model's structure is in it: one-second returns cluster in size (volatility clustering), as the
        market's do, and the moves have fat tails."""
        rs = []
        for seed in range(20):
            cs = daily.make_chart(900 + seed)["candles"]
            r = [math.log(b[3] / a[3]) for a, b in zip(cs, cs[1:])]
            sd = statistics.pstdev(r)
            rs += [x / sd for x in r]
        a = [abs(x) for x in rs]
        m = statistics.mean(a)
        ac = sum((a[i] - m) * (a[i + 1] - m) for i in range(len(a) - 1)) / sum((x - m) ** 2 for x in a)
        self.assertGreater(ac, 0.03)                                                  # big moves follow big moves
        kurt = statistics.mean(x ** 4 for x in rs) / statistics.mean(x ** 2 for x in rs) ** 2
        self.assertGreater(kurt, 3.0)


class GameTests(unittest.TestCase):
    def setUp(self):
        self.e = make_engine(5)
        quiet(self.e)
        self.p = join(self.e, "dasher")

    def test_the_reminder_email_is_opt_in_once_a_day_capped_and_stops_in_one_click(self):
        e, p = self.e, self.p
        self.assertFalse(e.daily_remind_set(p, True)["ok"])                          # no confirmed address: no email
        p.email, p.email_verified = "dasher@example.com", True
        self.assertTrue(e.daily_remind_set(p, True)["remind"])
        self.assertTrue(e.daily_view(p)["remind"])
        sent = e.daily_reminders("https://x")
        self.assertEqual([s[0] for s in sent], ["dasher@example.com"])
        self.assertIn("/daily?ref=mail_daily", sent[0][2])
        self.assertIn("Meme Street Game", sent[0][2])
        self.assertEqual(e.daily_reminders("https://x"), [])                        # once a day
        q = join(e, "capped")
        q.email, q.email_verified = "c@example.com", True
        e.daily_remind_set(q, True)
        self.assertEqual(e.daily_reminders("https://x", cap=1), [])                 # the day's cap is used up
        self.assertFalse(e.daily_unsubscribe("wrong"))
        self.assertTrue(e.daily_unsubscribe(sent[0][3].split("t=")[1]))
        self.assertFalse(p.remind)

    def test_the_chart_is_the_same_for_everyone_and_kept_for_the_day(self):
        e = self.e
        q = join(e, "other")
        a = e.daily_view(self.p)
        chart = e.daily_game["chart"]
        self.assertEqual(e.daily_view(q)["day"], a["day"])
        self.assertIs(e.daily_game["chart"], chart)
        e.now = (a["day"] + 1) * daily.DAY_SECONDS - 1                          # (the day's last second: an hour on failed after 23:00 UTC)
        e.daily_view(q)
        self.assertIs(e.daily_game["chart"], chart)                                 # (made once a day)

    def test_a_game_shows_the_candles_one_a_second_and_never_ahead(self):
        e, p = self.e, self.p
        st = e.daily_start(p)
        cs = e.daily_game["chart"]["candles"]
        self.assertEqual(len(st["candles"]), daily.HISTORY)                          # the lead-in only
        self.assertEqual(st["price"], cs[daily.HISTORY - 1][3])
        e.now += 10.4
        st = e.daily_poll(p, daily.HISTORY)
        self.assertEqual(st["from"], daily.HISTORY)
        self.assertEqual(len(st["candles"]), 10)                                     # ten seconds: ten more
        self.assertEqual(st["shown"], daily.HISTORY + 10)
        self.assertEqual(st["candles"], cs[daily.HISTORY:daily.HISTORY + 10])
        self.assertEqual(len(e.daily_poll(p, 10 ** 6)["candles"]), 0)                # asking ahead gets nothing
        self.assertNotIn("candles", json.dumps(e.daily_view(join(e, "spy"))))       # nor does anyone who has not started

    def test_trades_at_the_last_close_and_the_end(self):
        K = daily.START_CASH
        e, p = self.e, self.p
        e.daily_start(p)
        cs = e.daily_game["chart"]["candles"]
        e.now += 5.2
        price = cs[daily.HISTORY + 4][3]
        st = e.daily_trade(p, "buy", 0.5)
        self.assertNotIn("error", st)
        self.assertAlmostEqual(st["cash"], K / 2, places=6)
        self.assertAlmostEqual(st["shares"], K / 2 / price, places=9)
        for bad in (("buy", 0.3), ("short", 0.5), ("sell", "x")):
            self.assertIn("error", e.daily_trade(p, *bad))
        e.now += 20
        price2 = cs[daily.HISTORY + 24][3]
        st = e.daily_trade(p, "sell", 1.0)
        self.assertAlmostEqual(st["cash"], K / 2 + K / 2 / price * price2, places=6)
        self.assertEqual(st["shares"], 0)
        st = e.daily_trade(p, "buy", 1.0)
        held = st["shares"]
        self.assertEqual(st["trades"][-1][1], "buy")
        e.now += daily.LIVE                                                           # time is up
        self.assertIn("error", e.daily_trade(p, "buy", 0.25))
        st = e.daily_poll(p, 0)
        self.assertTrue(st["done"])
        self.assertEqual(len(st["candles"]), len(cs))                                # now the whole chart
        self.assertAlmostEqual(st["ret"], held * cs[-1][3] / K - 1, places=9)
        self.assertEqual(st["rank"], 1)

    def test_shorts_and_covering(self):
        K = daily.START_CASH
        e, p = self.e, self.p
        e.daily_start(p)
        cs = e.daily_game["chart"]["candles"]
        for c in cs[daily.HISTORY + 3:daily.HISTORY + 12]:                         # (a calm stretch: a wild chart could bust the short)
            c[3] = min(c[3], cs[daily.HISTORY + 2][3] * 1.5)
        e.now += 3.1
        price = cs[daily.HISTORY + 2][3]
        st = e.daily_trade(p, "sell", 1.0)                                           # no shares: a short
        self.assertNotIn("error", st)
        self.assertEqual(st["trades"][-1][1], "short")
        self.assertAlmostEqual(st["shares"], -K / price, places=9)
        self.assertAlmostEqual(st["cash"], 2 * K, places=6)
        self.assertAlmostEqual(st["equity"], K, places=6)                         # nothing gained or lost yet
        self.assertIn("error", e.daily_trade(p, "sell", 0.5))                        # already as short as the account allows
        e.now += 5
        price2 = cs[daily.HISTORY + 7][3]
        st = e.daily_trade(p, "buy", 0.5)                                            # buying covers half of it
        self.assertEqual(st["trades"][-1][1], "cover")
        self.assertAlmostEqual(st["shares"], -K / 2 / price, places=9)
        self.assertAlmostEqual(st["equity"], K + K / price * (price - price2), places=6)
        st = e.daily_trade(p, "buy", 1.0)
        self.assertEqual(st["shares"], 0)
        st = e.daily_trade(p, "sell", 0.5)                                           # flat again: a new short, half
        self.assertEqual(st["trades"][-1][1], "short")
        e.now += daily.LIVE
        st = e.daily_poll(p, 0)
        self.assertTrue(st["done"])
        self.assertAlmostEqual(st["ret"], st["equity"] / K - 1, places=9)

    def test_a_game_started_before_the_move_to_100000_keeps_its_own_start(self):
        e, p = self.e, self.p
        e.daily_start(p)
        play = e.daily_game["plays"][p.token]
        self.assertEqual(play["start"], daily.START_CASH)
        del play["start"]                                                            # a game saved on 2026-11-14
        play["cash"] = daily.OLD_START
        e.now += daily.LIVE
        self.assertAlmostEqual(e.daily_poll(p, 0)["ret"], 0.0, places=9)             # 1,000 MB held flat: 0%, not -99%

    def test_a_short_cannot_lose_more_than_everything(self):
        e, p = self.e, self.p
        e.daily_start(p)
        e.daily_trade(p, "sell", 1.0)
        cs = e.daily_game["chart"]["candles"]
        cs[-1][3] = cs[daily.HISTORY - 1][3] * 3                                     # (the price triples by the end)
        e.now += daily.LIVE
        st = e.daily_poll(p, 0)
        self.assertEqual(st["ret"], -1.0)
        self.assertEqual(st["equity"], 0.0)

    def test_a_short_that_wipes_the_account_out_is_closed_and_the_game_ends(self):
        e, p = self.e, self.p
        e.daily_start(p)
        cs = e.daily_game["chart"]["candles"]
        e.daily_trade(p, "sell", 1.0)                                                # short at the last lead-in close
        bust = daily.HISTORY + 10
        cs[bust][3] = cs[daily.HISTORY - 1][3] * 2.5                                 # (the price more than doubles here)
        e.now += 5
        self.assertFalse(e.daily_poll(p, 0)["done"])                                 # not seen yet: still playing
        e.now += 10
        st = e.daily_poll(p, 0)
        self.assertTrue(st["done"] and st["bust"])
        self.assertEqual((st["ret"], st["equity"], st["shares"]), (-1.0, 0.0, 0.0))
        self.assertEqual(st["trades"][-1][:3], [bust, "cover", cs[bust][3]])         # closed at the candle that wiped it out
        self.assertIn("error", e.daily_trade(p, "buy", 1.0))                         # and no more trades

    def test_the_summary_at_the_end(self):
        e = self.e
        players = [join(e, f"s{i}") for i in range(4)]
        for i, pl in enumerate(players):
            e.daily_start(pl)
            if i % 2:
                e.daily_trade(pl, "buy", 1.0)
            elif i:
                e.daily_trade(pl, "sell", 1.0)
        e.now += daily.LIVE + 1
        st = e.daily_poll(players[1], 0)
        cs = e.daily_game["chart"]["candles"]
        self.assertEqual(len(st["dist"]), 4)                                         # everyone's return, no names
        self.assertEqual(st["dist"], sorted(st["dist"]))
        self.assertIn(round(st["ret"], 6), [round(r, 6) for r in st["dist"]])
        self.assertAlmostEqual(st["hold"], cs[-1][3] / cs[daily.HISTORY - 1][3] - 1, places=9)
        self.assertEqual(st["hi"], max(c[1] for c in cs[daily.HISTORY:]))
        self.assertEqual(st["lo"], min(c[2] for c in cs[daily.HISTORY:]))
        self.assertNotIn("dist", e.daily_view(join(e, "late"))["board"][0])          # (the board: names and returns only)

    def test_one_game_a_day_and_the_board(self):
        e = self.e
        players = [join(e, f"r{i}") for i in range(3)]
        cs = None
        for i, pl in enumerate(players):
            e.daily_start(pl)
            cs = e.daily_game["chart"]["candles"]
            if i:                                                                     # (one does nothing: 0%)
                e.daily_trade(pl, "buy", 1.0)
        self.assertIn("error", e.daily_start(players[0]))                            # once a day
        self.assertIn("error", e.daily_start(e.guest))
        e.now += daily.LIVE + 1
        board = e.daily_view(players[0])["board"]
        self.assertEqual(len(board), 3)
        self.assertEqual([x["ret"] for x in board], sorted((x["ret"] for x in board), reverse=True))
        self.assertTrue(any(x["name"] == "r0" and x["ret"] == 0 for x in board))
        self.assertEqual(e.daily_view(players[0])["status"], "done")
        self.assertIsNotNone(cs)

    def test_a_new_day_brings_a_new_chart_and_keeps_the_winners(self):
        e, p = self.e, self.p
        e.daily_start(p)
        e.daily_trade(p, "buy", 1.0)
        first = e.daily_game["chart"]
        e.now += daily.DAY_SECONDS
        v = e.daily_view(p)
        self.assertEqual(v["status"], "new")                                         # a new day: play again
        self.assertIsNot(e.daily_game["chart"], first)
        self.assertNotEqual(e.daily_game["chart"]["candles"], first["candles"])
        self.assertEqual(v["past"][0]["top"][0]["name"], "dasher")
        self.assertEqual(v["past"][0]["players"], 1)
        self.assertNotIn("error", e.daily_start(p))

    def test_numbered_days_streaks_and_stats(self):
        """Like the daily word games: each day a number, a streak of days in a row (a missed day ends it), and stats."""
        e, p = self.e, self.p
        first = e.daily_view(p)
        self.assertEqual(first["number"], first["day"] - daily.EPOCH_DAY + 1)
        self.assertEqual(first["stats"]["played"], 0)
        for day in range(3):                                               # three days in a row
            e.daily_start(p)
            if day == 1:
                e.daily_trade(p, "buy", 1.0)
            e.now += daily.LIVE + 1
            st = e.daily_view(p)["stats"]
            self.assertEqual((st["played"], st["streak"]), (day + 1, day + 1))
            e.now += daily.DAY_SECONDS
        self.assertEqual(e.daily_view(p)["stats"]["streak"], 3)           # (yesterday counts: today is still to play)
        self.assertEqual(e.daily_view(p)["number"], first["number"] + 3)
        e.now += daily.DAY_SECONDS                                          # a day missed: a member's freeze covers it (2026-11-18)
        st = e.daily_view(p)["stats"]
        self.assertEqual((st["streak"], st["max_streak"], st["played"], st["freezes"], st["needs_freeze"]), (3, 3, 3, 1, True))
        e.daily_start(p)
        e.now += daily.LIVE + 1
        st = e.daily_view(p)["stats"]
        self.assertEqual((st["streak"], st["max_streak"], st["played"], st["freezes"]), (4, 4, 4, 0))
        e.now += 2 * daily.DAY_SECONDS                                      # another missed day, no freeze left
        st = e.daily_view(p)["stats"]
        self.assertEqual((st["streak"], st["max_streak"]), (0, 4))
        e.daily_start(p)
        e.now += daily.LIVE + 1
        st = e.daily_view(p)["stats"]
        self.assertEqual((st["streak"], st["max_streak"], st["played"]), (1, 4, 5))
        self.assertIsNotNone(st["avg"])
        self.assertLessEqual(st["beat"], st["played"])

    def test_the_result_grid(self):
        """Eight squares, one per 15 seconds: flat while in cash, then up or down with the account's worth."""
        e, p = self.e, self.p
        e.daily_start(p)
        e.now += daily.LIVE // 2                                            # half way: buy everything
        e.daily_trade(p, "buy", 1.0)
        e.now += daily.LIVE
        g = e.daily_view(p)["game"]
        self.assertEqual(len(g["grid"]), daily.SQUARES)
        self.assertEqual(g["grid"][:daily.SQUARES // 2 - 1], [0] * (daily.SQUARES // 2 - 1))   # in cash: flat
        cs = e.daily_game["chart"]["candles"]
        step = daily.LIVE // daily.SQUARES
        for k in range(daily.SQUARES // 2, daily.SQUARES):                 # held the stock: its own move
            a, b = cs[daily.HISTORY - 1 + k * step][3], cs[daily.HISTORY - 1 + (k + 1) * step][3]
            want = 0 if abs(b - a) <= 0.0005 * a else (1 if b > a else -1)
            self.assertEqual(g["grid"][k], want, k)

    def test_the_levels_it_tested_are_shown_only_after_the_game(self):
        """The chart's level tests (support, resistance, fair value gaps; held, broke or a fake break) are kept with the
        chart and given to the player only once their game is over: during it they would tell the future."""
        e, p = self.e, self.p
        st = e.daily_start(p)
        self.assertNotIn("levels", st)
        e.now += 30
        self.assertNotIn("levels", e.daily_poll(p))
        e.now += daily.LIVE
        g = e.daily_view(p)["game"]
        self.assertTrue(g["done"])
        self.assertLessEqual(len(g["levels"]), daily.LEVELS_SHOWN)
        n = daily.HISTORY + daily.LIVE
        for lv in g["levels"]:
            self.assertIn(lv["kind"], ("support", "resistance", "fvg"))
            self.assertGreater(lv["price"], 0)
            self.assertTrue(all(0 <= k < n and o in ("held", "broke", "fake break") for k, o in lv["tests"]))
        tested = sum(len(daily.make_chart(s)["levels"]) > 0 for s in range(1, 11))
        self.assertGreaterEqual(tested, 8)                                   # (nearly every chart tests some level)

    def test_a_level_is_labelled_by_what_the_candles_did(self):
        """held: the next closes move away on the level's side; broke: they close through and stay; fake break: through,
        then back. Read from the candles, so the breakdown never contradicts the chart."""
        up = [100.0] * 3 + [100.5, 101.5, 103.0, 104.0] + [104.0] * 20
        down = [100.0] * 3 + [99.0, 97.5, 96.0, 95.0] + [95.0] * 20
        fake = [100.0] * 3 + [99.0, 97.5, 98.0, 100.5, 102.0] + [102.0] * 20
        self.assertEqual(daily._seen(up, 2, 99.5, +1, 0.02), "held")          # support below: bounced
        self.assertEqual(daily._seen(down, 2, 99.5, +1, 0.02), "broke")       # support below: gave way
        self.assertEqual(daily._seen(fake, 2, 99.5, +1, 0.01), "fake break")  # through, then back
        self.assertIsNone(daily._seen([100.0] * 30, 2, 99.5, +1, 0.02))       # (nothing happened: not shown)

    def test_the_game_survives_a_save(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            a = engine.Engine(state_file=os.path.join(tmp, "state.json"))
            a.tick(now=a.now)
            quiet(a)
            p = join(a, "saver")
            a.daily_start(p)
            a.now += 3
            a.daily_trade(p, "buy", 0.75)
            a.save()
            b = engine.Engine(state_file=os.path.join(tmp, "state.json"))
            self.assertEqual(b.daily_game["chart"], a.daily_game["chart"])
            self.assertEqual(b.daily_game["salt"], a.daily_game["salt"])
            q = b.by_token[p.token]
            b.now = a.now
            self.assertEqual(b.daily_poll(q, 0)["trades"], a.daily_poll(p, 0)["trades"])


class ResetTests(unittest.TestCase):
    def test_a_new_chart_for_today_starts_the_board_again_and_counts_nothing_twice(self):
        e = make_engine(5)
        p = join(e, "replayer")
        e.daily_start(p)
        e.now += daily.LIVE + 1
        e.daily_poll(p)
        old = e.daily_game["chart"]["candles"]
        ok, msg = e.daily_reset()
        self.assertTrue(ok)
        self.assertNotEqual(e.daily_game["chart"]["candles"], old)
        self.assertEqual(e.daily_view(p)["status"], "new")
        self.assertTrue(e.daily_admin()["days"][0]["replaced"])
        e.daily_start(p)
        e.now += daily.LIVE + 1
        e.daily_poll(p)
        self.assertEqual(e.daily_view(p)["stats"]["played"], 1)                   # the replay adds nothing
        self.assertEqual(e.daily_view(p)["players"], 1)

    def test_restart_numbers_the_new_chart_one_and_tomorrow_two(self):
        e = make_engine(5)
        p = join(e, "restarter")
        self.assertIn("#1 ", e.daily_reset(restart=True)[1])
        self.assertEqual(e.daily_view(p)["number"], 1)
        self.assertEqual(e.daily_view(p)["past"], [])
        e.now += daily.DAY_SECONDS
        self.assertEqual(e.daily_view(p)["number"], 2)


class FlatChartTests(unittest.TestCase):
    """Daily Chart #10 (2026-11-02) was a ruler-straight line: a steady chart pattern read as a run of surprise rises
    lowered the volatility until the noise was almost gone. These seeds were flat before the fix."""
    def test_a_pattern_no_longer_flattens_the_noise(self):
        import market_model as mm
        ms, step = [], mm.MarketModel.step
        def spy(self, t, dt, xs):
            r = step(self, t, dt, xs)
            ms.append(self.swing(xs[0], t).m)
            return r
        mm.MarketModel.step = spy
        try:
            daily.make_chart(269259)                                        # (its volatility fell to 0.066 of normal)
        finally:
            mm.MarketModel.step = step
        live = ms[3 * mm.DAY // daily.STEP:]
        self.assertGreater(sum(live) / len(live), 0.25)

    def test_a_cheap_stock_keeps_its_small_moves(self):
        cs = daily.make_chart(1773869)["candles"]                         # (5.87: in cents most candles did not move)
        moved = sum(1 for a, b in zip(cs, cs[1:]) if a[3] != b[3])
        self.assertGreater(moved, len(cs) * 0.8)


class VisitorTests(unittest.TestCase):
    """A logged-out visitor plays too (2026-11-01): off the board until they sign up, then the game is theirs."""
    def test_a_visitor_plays_off_the_board_and_signing_up_brings_the_game(self):
        from types import SimpleNamespace
        e = make_engine(5)
        v = SimpleNamespace(token="v:abcdefabcdef0123", name="You", visitor=True)
        self.assertTrue(e.daily_view(v)["visitor"])
        self.assertIn("candles", e.daily_start(v))
        e.daily_trade(v, "buy", 1)
        self.assertIn("error", e.daily_start(v))                                   # one go
        e.now += daily.LIVE + 1
        g = e.daily_poll(v)
        self.assertTrue(g["done"])
        self.assertEqual((g["rank"], g["of"]), (1, 1))                            # where it would be
        self.assertEqual(e.daily_view(v)["players"], 0)                          # but not on the board
        p = join(e, "latejoiner")
        self.assertTrue(e.daily_claim(p, "abcdefabcdef0123"))
        view = e.daily_view(p)
        self.assertEqual(view["status"], "done")
        self.assertEqual(view["board"][0]["name"], "latejoiner")
        self.assertEqual(view["stats"]["streak"], 1)
        self.assertFalse(e.daily_claim(p, "abcdefabcdef0123"))                    # only once

    def test_the_admin_numbers(self):
        from types import SimpleNamespace
        e = make_engine(5)
        v = SimpleNamespace(token="v:visitor0000000001", name="You", visitor=True)
        e.daily_start(v)
        e.daily_start(SimpleNamespace(token="v:visitor0000000002", name="You", visitor=True))
        a, b = join(e, "adminone"), join(e, "admintwo")
        e.daily_start(a)
        e.daily_trade(a, "buy", 1)
        e.now += daily.LIVE + 1
        e.daily_claim(b, "visitor0000000001")
        t = e.daily_admin()["today"]
        self.assertEqual((t["people"], t["visitors"], t["signed_up"], t["finished"]), (2, 2, 1, 2))
        self.assertEqual(t["visitors_finished"], 2)
        self.assertEqual(t["sat_out"], 1)
        self.assertIsNotNone(t["avg_all"])                                          # (the visitor who did not sign up counts there)
        e.now += daily.DAY_SECONDS                                                  # the next day: yesterday goes in the log
        out = e.daily_admin()
        self.assertEqual(out["days"][0]["people"], 2)
        self.assertEqual(out["today"]["people"], 0)
        self.assertEqual((out["all_time"]["players"], out["members"]["players"], out["visitors"]["players"]), (3, 2, 1))   # (visitors count since 2026-11-18)


class ServerTests(unittest.TestCase):
    def test_visitors_play_through_the_site_a_few_times_a_day(self):
        with IsolatedServer(settings={"daily_chart": True, "daily_visits_per_ip": 2}) as srv:
            h = {"X-Visitor": "a" * 20}
            status, text, _ = http(srv, "/api/daily", headers=h)
            self.assertEqual(status, 200, text)
            self.assertTrue(json.loads(text)["visitor"])
            self.assertIn("candles", json.loads(http(srv, "/api/daily/start", "POST", {}, headers=h)[1]))
            self.assertIn("candles", json.loads(http(srv, "/api/daily/start", "POST", {}, headers={"X-Visitor": "b" * 20})[1]))
            self.assertIn("account", json.loads(http(srv, "/api/daily/start", "POST", {}, headers={"X-Visitor": "c" * 20})[1])["error"])
            self.assertEqual(http(srv, "/api/daily", headers={"X-Visitor": "short"})[0], 401)
            self.assertEqual(http(srv, "/api/admin/daily")[0], 403)
            status, text, _ = http(srv, "/api/admin/daily", headers={"X-Admin-Key": "testkey"})
            self.assertEqual(status, 200, text)
            self.assertEqual(json.loads(text)["today"]["visitors"], 2)
            self.assertEqual(http(srv, "/api/admin/daily/reset", "POST", {"confirm": "NEW"})[0], 403)
            adm = {"X-Admin-Key": "testkey"}
            self.assertEqual(http(srv, "/api/admin/daily/reset", "POST", {"confirm": "no"}, headers=adm)[0], 400)
            status, text, _ = http(srv, "/api/admin/daily/reset", "POST", {"confirm": "NEW"}, headers=adm)
            self.assertTrue(json.loads(text)["ok"], text)
            time.sleep(0.25)                                                          # (a fast machine asks again within the 0.2 s limit)
            self.assertEqual(json.loads(http(srv, "/api/daily", headers=h)[1])["status"], "new")     # the visitor can play the new one

    def test_on_the_site_and_switchable_off(self):
        """Back on the site (2026-10-24): the page, the script and the header button; with `daily_chart` off the endpoints
        answer 404."""
        with IsolatedServer() as srv:
            self.assertEqual(http(srv, "/daily")[0], 200)
            self.assertEqual(http(srv, "/js/daily.js")[0], 200)
            self.assertIn('id="daily-btn"', http(srv, "/")[1])
        with IsolatedServer(settings={"daily_chart": False}) as srv:
            tok = json.loads(http(srv, "/api/join", "POST", {"name": "webarch"})[1])["token"]
            self.assertEqual(http(srv, "/api/daily", headers={"X-Token": tok})[0], 404)

    def test_the_endpoints(self):
        with IsolatedServer(settings={"daily_chart": True}) as srv:
            status, text, _ = http(srv, "/api/join", "POST", {"name": "webdash"})
            tok = json.loads(text)["token"]
            h = {"X-Token": tok}
            status, text, _ = http(srv, "/api/daily", headers=h)
            self.assertEqual(status, 200, text)
            self.assertEqual(json.loads(text)["status"], "new")
            status, text, _ = http(srv, "/api/daily/start", "POST", {}, headers=h)
            st = json.loads(text)
            self.assertEqual(len(st["candles"]), daily.HISTORY)
            status, text, _ = http(srv, "/api/daily/trade", "POST", {"side": "buy", "pct": 0.25}, headers=h)
            self.assertAlmostEqual(json.loads(text)["cash"], 0.75 * daily.START_CASH, places=6)
            status, text, _ = http(srv, f"/api/daily/state?since={daily.HISTORY}", headers=h)
            self.assertEqual(status, 200)
            self.assertLessEqual(len(json.loads(text)["candles"]), 5)
            self.assertEqual(http(srv, "/api/daily")[0], 401)


if __name__ == "__main__":
    unittest.main()
