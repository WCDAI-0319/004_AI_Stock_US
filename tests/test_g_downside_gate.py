from datetime import date, timedelta
from decimal import Decimal as D
import unittest

from tools.replay_g_downside_gate import gate_path, rms_signals


class DownsideGateTest(unittest.TestCase):
    def test_nearest_rank_is_72nd_of_120_distinct_observations(self):
        days = [date(2016, 1, 1) + timedelta(days=i) for i in range(141)]
        returns = [D(i) / 10000 for i in range(1, 141)]
        closes = [D(100)]
        for r in returns:
            closes.append(closes[-1] * (1 + r))
        expected = sum(r * r for r in returns[71:91]) / 20
        actual = rms_signals(days, closes)[days[140]]["V"]["threshold_squared"]
        self.assertAlmostEqual(actual, expected, places=22)

    def test_nearest_rank_excludes_signal_day_and_execution_bar(self):
        days = [date(2016, 1, 1) + timedelta(days=i) for i in range(145)]
        alternating = [D(1 + i % 2) for i in range(145)]
        values = rms_signals(days, alternating)
        self.assertIsNone(values[days[139]]["V"]["threshold_squared"])
        self.assertEqual(values[days[140]]["V"]["threshold_squared"], D(".625"))
        self.assertEqual(values[days[140]]["D"]["value_squared"], D(".125"))
        modified = alternating.copy()
        modified[140] = D(4)
        changed = rms_signals(days, modified)
        self.assertEqual(changed[days[140]]["V"]["threshold_squared"], D(".625"))
        self.assertEqual(changed[days[140]]["D"]["threshold_squared"], D(".125"))
        self.assertLess(changed[days[140]]["D"]["value_squared"], D(".125"))
        self.assertEqual(rms_signals(days, alternating[:141]+[D(5)]*4)[days[140]], values[days[140]])

    def test_missing_day_is_not_skipped_and_delay_does_not_gate_recovery(self):
        days = [date(2016, 1, 1) + timedelta(days=i) for i in range(145)]
        closes = [D(100)] * len(days)
        closes[10] = None
        signals = rms_signals(days, closes)
        self.assertIsNone(signals[days[140]]["V"]["threshold_squared"])
        small = days[140:144]
        signal = {d: {"V": {"value_squared": v, "threshold_squared": t}}
                  for d, (v,t) in zip(small, ((D(1),D(1)),(None,None),(D(2),D(1)),(None,None)))}
        original = {d:(cap,False) for d,cap in zip(small, map(D, (".875",".75",".75","1")))}
        path, events = gate_path(original, signal, "V")
        self.assertEqual([x[0] for x in path.values()], [D(1),D(1),D(".75"),D(1)])
        self.assertEqual([x["action"] for x in events.values()],
                         ["SUPPRESSED_AT_OR_BELOW", "SUPPRESSED_UNKNOWN", "CONFIRMED_REDUCTION", "RESTORE"])


if __name__ == "__main__":
    unittest.main()
