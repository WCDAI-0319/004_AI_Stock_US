import unittest
from datetime import date, timedelta
from decimal import Decimal as D

from tools.replay_idle_cash_carry import cash_bases, daily_interest, overlay, rate_for_day


class IdleCashTests(unittest.TestCase):
    def test_opening_holds_convert_into_buy_commitments(self):
        gross, net, opened = cash_bases(D(1000), D(200), D(350), D(250))
        self.assertEqual((gross, net, opened), (D(750), D(450), D(800)))

    def test_reserves_release_on_non_session_days(self):
        last = date(2025, 12, 31)
        first = last - timedelta(days=3)
        items = []
        rows = [{"day": day, "nav": D(1000), "gross_base": D(750), "conservative_base": D(450),
                 "stock_order_reserve": D(350), "unposted_sales": D(25)}
                for day in (first, last)]
        overlay(rows, {first: D(".04")}, items.append)
        accrued = [r for r in items if r["kind"] == "accrual_day"]
        self.assertEqual([r["conservative_base"] for r in accrued], [D(450), D(750), D(750)])
        self.assertEqual([r["effective_reserve"] for r in accrued], [D(350), D(0), D(0)])
        self.assertEqual([r["unposted_sales"] for r in accrued], [D(25)] * 3)

    def test_next_day_publication_and_calendar_interest(self):
        first = date(2025, 1, 17)
        second = first + timedelta(days=3)
        curve = {first: D(".04"), second: D(".05")}
        self.assertEqual(rate_for_day(curve, second - timedelta(days=1)), (first, D(".04")))
        self.assertEqual(rate_for_day(curve, second), (second, D(".05")))
        gross, net = daily_interest(D(36500), D(36500), D(".04"))
        self.assertEqual(gross, D(4))
        self.assertEqual(net, D("2.45"))
        self.assertEqual(daily_interest(D(36500), D(36500), D(".003"))[1], D(0))
