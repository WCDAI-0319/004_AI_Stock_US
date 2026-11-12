# Verification before research commit

2026-11-12, original C_AIStock_11.

| Check | Actual result |
|---|---|
| New causal/cash/parking/entry regressions | 13 PASS; RED observed before each corresponding fix |
| `python -m unittest discover -s tests -q` | 176 PASS |
| `python tools/governance.py` | PASS; fixed INPUT identity preserved |
| `python -m tools.replay_dynamic_pool_cash --audit` | 140 accounts,316680 account-days PASS; max8 tickets |
| Main causal reconstruction | 113100 candidate-days,226200 cash-partition days,40082 risk decisions PASS |
| Main USD export | 316680 rows, account fee totals and currency/date clocks PASS |
| `python -m tools.replay_dynamic_pool_cash --parking --audit` | 20 accounts,45240 account-days PASS; max9 tickets |
| Parking USD export | 45240 rows;20 account fee totals, USD date order and file SHA256 PASS |
| Public summary identity | Main/parking metric hashes and matched-entry artifact hash PASS |
| Review fix isolation | All120 unrelated noncore control/matrix account fingerprints unchanged |
| ETF/stock net contribution | Every account reconciles to ending NAV minus USD100000 |
| `git diff --check` | PASS |
| CI and remote completion | SUCCESS for23f2875dcd5d32f88c56e08199ca9fa0f0f78604; run43170244982; unittest/governance steps SUCCESS; fetched remote hashes PASS |

Checks use retained legal 2016–2025 sources and synthetic regression inputs. CI provides code/governance evidence, not historical data certification or formal net performance. Source limitations remain in REPORT. Rejected pre-review outputs are preserved locally and excluded from the final candidate results.
