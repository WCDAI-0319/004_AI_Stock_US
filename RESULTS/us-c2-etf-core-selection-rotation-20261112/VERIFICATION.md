# Local verification

| Check | Actual evidence |
|---|---|
| New ETF regressions | 7 PASS; initial missing module and both fixed bugs observed RED |
| Full unittest suite | 183 PASS |
| Governance | PASS; INPUT blob3a8f5f9d3e291005916223c78d3846ece7b12541 unchanged |
| Final saved ledgers | 176 accounts /398112 account-days PASS; max15 tickets |
| Causal selection/holding reconstruction | 101790 primary candidate-days PASS |
| Causal volatility decisions | 33576 PASS; no future data or leverage |
| Past-only annual meta-selection | 35 decisions PASS |
| Quote and account conservation | Prior/current holdings, executions, NAV/cash/pending, position continuity and ticket limits PASS |
| Review correction isolation | 136 unrelated account fingerprints unchanged |
| USD export | 398112 rows; every account terminal NAV, fee totals, date ordering, currency and SHA256 PASS |
| Diagnostics | Actual first-fill event windows, unfilled/end censoring, regime and breakeven artifacts saved with hashes |
| Research acceptance | All9 primary designs and walkforward fail both qualification paths; negative result retained |
| Cash experiment trigger | P_Q chosen using2017–21 at25c10s; full-period vacancy/NAV amount-days0.6807% <5%; no extra cash experiment |
| Exact commit CI / remote readback | SUCCESS exact e6732c8455d4d260a65a0c41d6421d177a4555e4; run43188565831/job131081820711, unittest/governance SUCCESS; remote artifact hashes PASS |

Replay commands in order are `python -m tools.replay_etf_selection_rotation`, `python -m tools.replay_etf_selection_rotation --diagnostics`, `python -m tools.replay_etf_selection_rotation --audit`, `python -m tools.report_etf_selection_rotation`, `python -m unittest discover -s tests -q`, and `python tools/governance.py`. Rebuilding diagnostics never alters account ledgers or metric values. Local prices, daily ledgers and exports remain ignored; public JSON hashes use LF consistently across Windows/Linux.

CI proves the requested code/governance checks, not licensed raw-price completeness, a formal personal net performance record or LIVE readiness.2026 remains sealed. No paid source, original stock satellite research, next task or formal adoption was launched.
