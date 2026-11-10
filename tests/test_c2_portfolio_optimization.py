from decimal import Decimal as D
import unittest

from tools.replay_c2_portfolio_optimization import deferred_symbols, fill_vacancies, assign_rank_slots


class ExitConfirmationTest(unittest.TestCase):
    def test_confirmation_needs_held_name_first_breach_and_no_hard_exit(self):
        previous = ("GOOD", "HARD", "SECOND", "FLAT", "M", "STAYS")
        holdings = dict.fromkeys(("GOOD", "HARD", "SECOND", "M", "STAYS"), 3)
        rejected = dict.fromkeys(("GOOD", "HARD", "SECOND", "FLAT"), "BELOW_TREND")
        rejected["M"] = "M_INELIGIBLE_OR_UNKNOWN"
        trailing = {"GOOD": D("-.10"), "HARD": D("-.16"), "SECOND": D("-.1"), "FLAT": D("-.1")}
        self.assertEqual(deferred_symbols(previous, holdings, rejected, trailing, {"SECOND"}, False), ("GOOD",))
        self.assertEqual(deferred_symbols(previous, holdings, rejected, trailing, {"SECOND"}, True), ())

    def test_vacancies_preserve_incumbents_and_use_existing_eligibility(self):
        rank = {s:D(v) for s,v in {"HELD":"0.1","SECTOR":"0.9","ETF":"0.6",
                                  "HARD":"0.5","OTHER":"0.3","NEG":"-0.1"}.items()}
        trail = dict.fromkeys(rank, D("-.10"))
        trail["HARD"] = D("-.16")
        groups = {"HELD":"ONE","SECTOR":"ONE","OTHER":"TWO"}
        self.assertEqual(fill_vacancies(("HELD",), rank, trail, groups), ("HELD","ETF","OTHER"))

    def test_rank_slots_do_not_reweight_incumbents_during_weekly_refill(self):
        rank = {s:D(v) for s,v in zip("ABCDE",[".8",".9",".7",".3",".4"])}
        initial = assign_rank_slots({}, tuple("ABCDE"), rank, True)
        self.assertEqual(initial, {"A":D(".25"),"B":D(".25"),"C":D(".20"),"D":D(".15"),"E":D(".15")})
        remaining = assign_rank_slots(initial, tuple("BCDE"), {}, False)
        filled = assign_rank_slots(remaining, tuple("BCDEF"), {}, False)
        self.assertEqual(filled, {**remaining,"F":D(".25")})
        self.assertEqual(assign_rank_slots(filled, tuple("BCD"), rank, True),
                         dict.fromkeys("BCD",D(".20")))


if __name__ == "__main__":
    unittest.main()
