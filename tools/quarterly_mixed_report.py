"""Validate and summarize the completed quarterly research artifacts."""
from collections import Counter, defaultdict
from decimal import Decimal
import json

from tools.database_selection import load_csv
from tools.quarterly_mixed_delivery import ALT, FOCUS, REPAIR
from tools.quarterly_mixed_research import BENCHMARKS, METHODS, OUT, PERIODS, PRIMARY, WORK, digest


def table(header, rows):
    output = ["|" + "|".join(header) + "|", "|" + "|".join("---" for _ in header) + "|"]
    output.extend("|" + "|".join(str(v) for v in row) + "|" for row in rows)
    return "\n".join(output) + "\n\n"


def pct(value, unit="%"):
    return f"{100 * Decimal(value):+.2f}{unit}" if value not in ("", None) else "UNKNOWN"


def validate(audit, effects, coverage, top):
    expected = {(p, m, label, cost) for p in PERIODS for m in (*METHODS, *BENCHMARKS)
                for label in ("MARK_CLOSE", "NEXT_OPEN_EXIT") for cost in ("25", "50")}
    assert len(expected) == len(effects)
    assert {(r["period"], r["method"], r["label"], r["commission_bps"]) for r in effects} == expected
    for row in effects:
        if row["net_proxy"]:
            assert row["calculated"] == row["n"]
        if row["period"] == "2025Q4" and row["label"] == "NEXT_OPEN_EXIT":
            assert not row["net_proxy"] and row["calculated"] == "0"
    assert len(top) == 80 and len(coverage) == 8 and len(load_csv(OUT / "TOP20.csv")) == 160
    assert len(load_csv(OUT / "CLASS_NORMALIZED_TOP20.csv")) == 160
    assert len(load_csv(OUT / "COST_REPAIR_TOP20.csv")) == 160
    for p in PERIODS:
        assert [int(r["rank"]) for r in top if r["period"] == p] == list(range(1, 11))
    assert len(load_csv(OUT / "USER_CHOICES.csv")) == 8
    assert all(not r["final_choices"] for r in load_csv(OUT / "USER_CHOICES.csv"))
    assert audit["max_price_day"] == "20251231" and audit["stock_original_and_benchmark_parity"] == 128
    before, after = (audit[f"native_research_{stage}"] for stage in ("before", "after"))
    assert before["observed"] == after["observed"] and after["observed"]["model"] == "gpt-6.2-sol"
    assert after["observed"]["effort"] == "high" and not audit["research_agents"]
    assert all(r["account_cagr"] == "UNKNOWN" for r in load_csv(OUT / "ACCOUNT_PREREQUISITES.csv"))
    assert len(load_csv(OUT / "FOCUS_DIAGNOSTICS.csv")) == 40
    assert len(load_csv(OUT / "THEME_COVERAGE.csv")) == 40
    assert digest(WORK / "FULL_FUNNEL.csv") == json.loads((OUT / "SOURCES.json").read_bytes())["full_funnel_sha256"]


def report():
    audit = json.loads((OUT / "AUDIT.json").read_bytes())
    rights = json.loads((OUT / "RIGHTS_AUDIT.json").read_bytes())
    proc = json.loads((OUT / "ROUTING_RECEIPT.json").read_bytes())
    coverage = load_csv(OUT / "COVERAGE.csv")
    effects = load_csv(OUT / "EFFECTS.csv")
    top = load_csv(OUT / "TOP10.csv")
    validate(audit, effects, coverage, top)
    outcomes = {(r["period"], r["method"], r["label"], r["commission_bps"]): r["net_proxy"] for r in effects}
    pairs = {(r["left"], r["right"], r["label"], r["commission_bps"]): r for r in load_csv(OUT / "CONTRASTS.csv")}
    risk = {(r["period"], r["method"]): r for r in load_csv(OUT / "RISK.csv")}
    selections = defaultdict(list)
    for row in load_csv(OUT / "SELECTIONS.csv"):
        selections[row["period"], row["method"]].append(row)
    focus = load_csv(OUT / "FOCUS_DIAGNOSTICS.csv")
    repair = load_csv(OUT / "MARGIN_REPAIR.csv")
    case = audit["ipo_check"]
    cost = audit["cost_repair"]
    method_rank = [("MIXED_ORIGINAL", "STOCK_ORIGINAL"), ("STOCK_EVIDENCE", "STOCK_ORIGINAL"),
                   (PRIMARY, "STOCK_ORIGINAL"), (PRIMARY, "STOCK_EVIDENCE"), (PRIMARY, "MIXED_COMPANY_ONLY"),
                   (PRIMARY, "MIXED_CAP3"), (ALT, PRIMARY), (REPAIR, PRIMARY)]
    for method in (PRIMARY, ALT, REPAIR):
        method_rank.extend((method, b) for b in BENCHMARKS)
    primary_wins = [pairs[PRIMARY, b, "NEXT_OPEN_EXIT", "25"]["wins"] for b in BENCHMARKS]
    alt_wins = [pairs[ALT, b, "NEXT_OPEN_EXIT", "25"]["wins"] for b in BENCHMARKS]
    alt_funds = [r for p in PERIODS for r in selections[p, ALT] if r["kind"] == "ETF"]
    plain_funds = [r for p in PERIODS for r in selections[p, PRIMARY] if r["kind"] == "ETF"]
    comparable = pairs[PRIMARY, "STOCK_ORIGINAL", "NEXT_OPEN_EXIT", "25"]
    side_by_side = pairs[REPAIR, PRIMARY, "NEXT_OPEN_EXIT", "25"]
    text = f"""# 八季 ETF 與個股混合選股驗收

原 C11 通過本單 6.2 Sol high 原生入口驗收，完成 2024–2025 八季 160 筆 Top20 及 80 筆研究 Top10。主要方法在次季首開盤的七個可比季度中，對 SPY／QQQ／SMH 各勝 {'／'.join(primary_wins)} 季，對原個股排序勝 {comparable['wins']}／{comparable['paired_quarters']} 季。主表有 {len(plain_funds)} 個 ETF 席次。類別內百分位對照有 {len(alt_funds)} 個 ETF 席次，對三基準各勝 {'／'.join(alt_wins)} 季。歷史結果尚無定版依據。

## 原生路由與研究身分

固定 INPUT `{proc['input_blob']}`，發布映射 `{proc['mapping_blob']}`。原 C11 Desktop 回合 `{proc['observed']['turn_id']}` 的 `task_started` 和 `turn_context` 回報請求與實際設定相符，都是 gpt-6.2-sol／high。同入口 resolver 提交 `{proc['resolver_commit'][:7]}`，短測以 728 筆既有費後標籤重現八季三基準各勝 3 季，跨 2026 退出維持 UNKNOWN。研究入口開算與結束均重新讀回同回合設定。實際研究 Writer 只有 C_AIStock_11，無研究子 Agent。L4 xhigh、L5 max 只驗到映射；原生生效未知。L6 封印，全域自動派工尚未部署。 [正式路由與短測回執](ROUTING_RECEIPT.json) · [研究前後回執](AUDIT.json)

## 逐季候選、名單與費後效果

原股資格及持有口徑沿 11/18 八季研究。ETF 走同歷史主檔、127 個有效日、調整價 USD 5、20 日平均調整成交額 USD 1,000 萬，以及股票型範圍。各研選比較原股／混合與原排序／證據排序。新排序以 60% 動能百分位加 40% 各類可比證據。公司信號用同業、同報告期、同利潤欄位；可比分部以發行人已核同比銷售與利潤改善比例計入。ETF 使用同類風險代理與相對強弱，歷史成分個股及權重未知。同類分數屬相對排名映射，兩類分數經濟意義不同。

"""
    text += table(["季", "價量股票", "原合格股", "合格 ETF", "合格股可比分部", "主表 ETF", "類內尺度 ETF"],
                  [[r["period"], r["price_qualified_stocks"], r["stock_candidates"], r["etf_candidates"],
                    r["stock_candidates_with_segment_revenue_and_margin"], r["top10_etfs"],
                    sum(x["kind"] == "ETF" for x in selections[r["period"], ALT])] for r in coverage])
    text += """每名等額 USD 10,000 的固定調整價比較，模擬當季首開盤至當季末或下季首開盤。手續費情境為每邊 25／50bps，加每邊 10bps 滑價及 Section 31。以下表列 25bps 季末取樣，次季開盤成對差額另列。2025Q4 的次季首開盤跨 2026，因此該項無效益數值。關係與風險為同分類的名義檔數及季內收盤代理回撤。ETF 實際持股重疊未核。\n\n"""
    text += table(["季", "主研究 Top10", "主費後", "類內尺度", "SPY", "QQQ", "SMH", "主季內 MDD", "主換手"],
                  [[p, "、".join(r["ticker"] for r in selections[p, PRIMARY]),
                    *[pct(outcomes[p, m, "MARK_CLOSE", "25"]) for m in (PRIMARY, ALT, *BENCHMARKS)],
                    pct(risk[p, PRIMARY]["quarter_close_proxy_mdd"]), pct(risk[p, PRIMARY]["target_equal_weight_turnover"])]
                   for p in PERIODS])
    text += """[主表 Top20](TOP20.csv) · [研究 Top10](TOP10.csv) · [類別尺度 Top20／Top10](CLASS_NORMALIZED_TOP20.csv) · [財報修補 Top20／Top10](COST_REPAIR_TOP20.csv) · [使用者選擇留白](USER_CHOICES.csv) · [選股方法](PROTOCOL.md) · [費後效果](EFFECTS.csv) · [回撤、換手、曝險重疊](RISK.csv)。\n\n"""
    text += table(["方法", "對照", "主口徑勝／可比季", "同值季", "次季開盤中位差"],
                  [[left, right, f"{r['wins']}/{r['paired_quarters']}", r["ties"], pct(r["median_difference"], " pp")]
                   for left, right in method_rank for r in [pairs[left, right, "NEXT_OPEN_EXIT", "25"]]])
    original_etf_ties = pairs["MIXED_ORIGINAL", "STOCK_ORIGINAL", "NEXT_OPEN_EXIT", "25"]["ties"]
    text += f"""原排序加入 ETF 後在次季開盤的七個比較中有 {original_etf_ties} 季費後結果相同。主方法仍無 ETF，與只用個股新排序的差異可能來自共同動能百分位的參考池，而非實際 ETF 持有。類內尺度臂在發現此情況後先登記、再計算，只更換期間動能尺度，沒有保留名額。實際選出的 ETF 席次為 {'、'.join(r['period']+' '+r['ticker'] for r in alt_funds)}。分部證據主要集中在 2025Q2、Q3，須把主方法與公司資料臂的配對視為有限覆蓋下的增量。 [全部配對及費用](CONTRASTS.csv)

## 路徑修補與五個目標的歷史診斷

系統性財報修補用同一 accession／期間／幣別的營收減銷貨成本取得毛利，沿原財報及市場門檻。從 {cost['tested_rows']:,} 筆缺欄列中重建 {cost['statuses']['DERIVED_GROSS']:,} 筆可比值，{cost['new_both_gate_rows']} 筆新通過雙門檻。額外修補臂對主方法在次季開盤有 {side_by_side['ties']}／{side_by_side['paired_quarters']} 季費後結果相同。方法按全體缺值條件處理，沒有給指定公司額外分數。 [財報修補逐列](MARGIN_REPAIR.csv)

"""
    objective_rows = []
    for ticker in FOCUS:
        rows = [r for r in focus if r["ticker"] == ticker]
        name_repairs = [r for r in repair if r["ticker"] == ticker]
        primary_ranks = [int(r["rank"]) for r in rows if r["rank"]]
        alt_ranks = [int(r["class_normalized_rank"]) for r in rows if r["class_normalized_rank"]]
        repair_ranks = [int(r["cost_repair_rank"]) for r in rows if r["cost_repair_rank"]]
        stages = "、".join(f"{stage} {n}" for stage, n in Counter(r["stage"] for r in rows).most_common())
        objective_rows.append([ticker, stages, min(primary_ranks, default="UNKNOWN"), min(alt_ranks, default="UNKNOWN"),
                               sum(r["passed_operating_and_market"] == "True" for r in name_repairs),
                               min(repair_ranks, default="UNKNOWN")])
    text += table(["目標", "主方法歷史關卡／季", "主最好排名", "類內最好排名", "毛利修補後新通過季", "修補最好排名"], objective_rows)
    text += f"""QQQ 和 SMH 的 ETF 格式允許進池，仍依排名競爭。SPCX 屬歷史範圍外上市個案，只作未來驗收身分核對。LLY 的 Zepbound／Verzenio 與 ETN 的 Electrical Americas 可見當時公開資料，和 NVO、MRK、AMGN、VRT 等已核案例分列。司級利潤證據沒有自動推為產品獲利，積壓訂單沒有直接變成營收，AMGN 的 MariTide 臨床案例另記未商業化。主題覆蓋採歷史曝險分類及已核第一手案例，五個主題的全市場真實分母仍 UNKNOWN。 [逐季目標漏斗](FOCUS_DIAGNOSTICS.csv) · [五主題個案與候選](THEME_CANDIDATES.csv) · [逐季覆蓋](THEME_COVERAGE.csv) · [發行人與監管來源](ISSUER_EVIDENCE.csv)

新股獨立查 {case['identity_examples']} 個 2017–2025 發行人案例，{case['raw_listing_date_matched']} 個取得與公告一致的首交易日行情。相同價量、營運與相對市場門檻，63 日報酬須有 64 個有效收盤；原 127 日路徑與短路徑分列。樣本沒有新增可入主八季的公司季，兩臂的 63 日同口徑配對因此沒有改變名單或收益，無法據此估計新增上市股票的可交易收益。這是有來源可追的樣本，較早年度及母體廣度有限。 [新股身份](IPO_IDENTITIES.csv) · [暖機與資料關卡](IPO_FUNNEL.csv) · [同口徑 IPO 配對](IPO_CONTRAST.csv)

## 連續帳與 2026 年度驗收

主表和基準共 {rights['main_and_benchmark_distinct_names']} 代號，其中 {rights['main_and_benchmark_raw_available']} 檔取得未調整日線測試樣本。加兩個敏感度名單合計 {rights['combined_distinct_names']} 檔，新增 {rights['new_valid_raw']} 檔合法免費樣本，已核 {rights['checked_security_quarters']} 筆公司季原價類別、覆蓋日與交割時鐘。Kibot guest 日線屬評估，完整企業權益、原價執行口徑、買力到帳與股數尚缺。原 USD 100,000 連續整股帳因前置缺口保留 CAGR UNKNOWN。公開發行人股息和事件只填已核抽樣，缺事件狀態維持 UNKNOWN。 [原價與權益逐欄稽核](ACCOUNT_PREREQUISITES.csv) · [行情取樣回執](RIGHTS_AUDIT.json) · [Kibot 評估權限](https://www.kibot.com/api/api-access.html)

原程式最大讀價日期 `{audit['max_price_day']}`。本輪寫的是未來五檔與五主題的事前年度測試，實體封存清冊和策略 FREEZE 完成後才可做一次具名驗收，預先列每檔當季漏選關卡。當前不具以歷史證據採納任何本輪排名的結論。 [2026 年度驗收前置與可達性](HOLDOUT_ACCEPTANCE.md)

費後結果共獨立重核 {audit['independently_reconciled_effects']} 筆可算主比較，保留 {audit['unknown_effects']} 筆 UNKNOWN，原個股對照與三基準有 {audit['stock_original_and_benchmark_parity']} 筆與前案完全一致。新股配對另有 [64 筆標籤](IPO_EFFECTS.csv)。本地完整漏斗位於 `DATA/local/us-native-routing62-quarterly-mixed-selection-20261119/FULL_FUNNEL.csv`，資料雜湊及原點時文件見來源清冊。 [來源](SOURCES.json) · [驗收](AUDIT.json)

重播需同一正式工單受理回合先通過 `tools.native_research_routing`，再由 `tools.quarterly_mixed_research` 使用可信的當前 turn ID。完成態不重送舊工單。可獨立用 `python -m tools.quarterly_mixed_report` 驗算已存報告的覆蓋與矩陣。\n"""
    (OUT / "REPORT.md").write_text(text, encoding="utf-8")
    print("PASS", len(effects), "main effects,", len(top), "Top10 rows; rights and holdout audit present")


if __name__ == "__main__":
    report()
