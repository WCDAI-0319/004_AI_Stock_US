from decimal import Decimal as D
from datetime import date
import unittest

from tools.replay_quality_chip_budget import inverse_budget, reconcile_close_marks
from tools.evaluate_watchlist_timing import Bar


class FixedBudgetTest(unittest.TestCase):
    def test_inverse_budget_uses_only_2016_closes(self):
        sessions = [date(2016, 1, d) for d in range(4, 8)] + [date(2017, 1, 3)]
        def bars(values):
            return [Bar(D(1), D(x), D(1)) for x in values]
        panel = {"L": bars((100, 102, 101, 104, 10000)),
                 "H": bars((100, 106, 99, 110, 1))}
        sigmas, weights = inverse_budget(sessions, panel, ("L", "H"))
        self.assertEqual(sum(weights.values()), D(".30"))
        self.assertLess(sigmas["L"], sigmas["H"])
        self.assertGreater(weights["L"], weights["H"])
        panel["L"][-1] = Bar(D(1), D(".0001"), D(1))
        self.assertEqual((sigmas, weights), inverse_budget(sessions, panel, ("L", "H")))

    def test_close_only_never_admits_an_open(self):
        archive = {k: Bar(D(24), D(v), D(1))
                   for k,v in (("20250520", "25"),("20250521", "26"),("20250530", "24"))}
        verified = {"20250520":D(100),"20250521":D(104),"20250522":D(101),"20250530":D(96)}
        patch, audit = reconcile_close_marks(archive, verified, ("20250522",))
        self.assertEqual(patch["20250522"].close, D("25.25"))
        self.assertIsNone(patch["20250522"].opening)
        self.assertEqual(audit["basis"], D(".25"))

    def test_inconsistent_mark_basis_is_not_admitted(self):
        archive = {k: Bar(D(24), D(v), D(1))
                   for k,v in (("20250520", "25"),("20250521", "26"),("20250530", "24"))}
        verified = {"20250520":D(100),"20250521":D(104),"20250522":D(101),"20250530":D(95)}
        with self.assertRaisesRegex(ValueError, "close basis"):
            reconcile_close_marks(archive, verified, ("20250522",))


if __name__ == "__main__":
    unittest.main()
