# 004 M｜2025 XLI ODFL 同期 SEC 財報原文補核及初步排名

task_id: us-2025-xli-odfl-sec-comparable-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_fundamental_source_reconciliation
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_path: RESULTS/us-2025-xli-odfl-sec-comparable-20261109/TASK.md
report_path: RESULTS/us-2025-xli-odfl-sec-comparable-20261109/REPORT.md
predecessor_task_id: us-2025-j-continuing-ops-fcf-scope-20261109
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者2026-11-09「請派工004」，承接原 C11 前案唯一建議：核查 2025/11/28 美股盤前 XLI 母體內 ODFL（Old Dominion Freight Line）的同期財報，判定2025年截至9/30的營收/營運現金流/CAPEX可否用當時已公開 SEC 同申報資料建立原 M 正FCF及可比FCF margin。限定局部原文驗證、原M初步選入與單列排名變化、測試及有證據下一決策，不重跑完整2025母體或2017–2025收益帳。

## 固定來源與身份
- 必先讀 Roadmap v2.2、CENTRAL/SPEC.md、STATE/原TASK、前案 J 報告與既存 XLI 排名/稽核，不更動G/I/M三模組配置及正式策略。前案 `us-2025-j-continuing-ops-fcf-scope-20261109` 已 DECISION_READY、C11 writer_stopped=true，CI success，J FY2025持續營運精確CFO/margin UNKNOWN；不因本案補ODFL而順便重新尋找J、QuantConnect、Alpaca或舊失敗來源。
- ODFL 的歷史普通股身分以原 `RESULTS/us-m-historical-universe-quality-migration-20261108/RANKINGS.json` 核：XLI 2025/11/28、當時 `ODFL`、CIK `0000878927`、venue Q，historical identity `UNIQUE_NAME`。當時待核的原財報 accession `0001193125-25-268415`，原診斷 period 2025-09-30、start 2025-01-01、filed 2025-11-06、status `MISSING_COMPARABLE`；這些只是原索引的候選，不保證原10-Q所需CAPEX/財報tag可配。舊price proxy已在原XLI清單有20個完整sessions，截止 2025/11/26，`raw_20_day_verified:false`，不能把它當官方SIP原始OHLCV。
- 原 2025/11/28 XLI 當期已報普通股79檔、混合 proxy價量+財報75/79、M首名PAYX、前五PAYX/UBER/TDG/GE/ROL。另三筆DAY/J/URI等仍缺者不在本案；ODFL若首次從缺財報取得完全同口徑可觀測，**僅可能**將混合診斷75/79補至76/79，實際結果必須由真原文/資格確認，不提前宣稱。
- 2025/11/28 XLI來源為當時11/26已受理的XLI N-PORT，決策截止2025/11/28 09:30 ET（14:30 UTC）；任何當時未公開的後續10-K/10-Q、2026行情、2025/12/05 N-CSR都不准用。前案已暴露這個歷史截面，**不得稱為新 blind OOS**。

## 四個有限工作包／完整驗收
1. **先核原SEC申報與first-seen**：以 ODFL CIK 0000878927、2025/11/06 10-Q候選 accession原件核收錄/受理ET/UTC、表/附註/同一 accession、營收同期間本期與前同期、CFO現金流量表、CAPEX支付/購建資產欄、幣別/單位、同財年年初累計、期間start/end、原US-GAAP或公司自訂tag及其真正語義。確認在2025/11/28盤前已公開；禁止跨不同 accession拼數、把季度與YTD混合、把資產出售收現、投資/融資現金當CFO、把null補零、把未核標籤當合格數字。遇直接取得SEC HTML/XML 403，使用已授權的SEC公開瀏覽原文或既有已雜湊CompanyFacts及合法替代同份原申報，記入read evidence，不重複被拒原URL無界搜尋。
2. **小範圍會計可比性確認**：比營收同比期間、合併範圍、FCF=CFO−CAPEX、收現正負號、任何終止營運或口徑/標籤分類差異。只有同期間可配且具可靠實數時才使 ODFL 進入原M正FCF/排名；若CFO/CAPEX或同範圍營收不可核，標具體 `MISSING_COMPARABLE` / `SCOPE_MISMATCH` 及最小補證，不為凑coverage虛構FCF。公司可能有資本支出與財務季度差異，優先主表及原文披露。
3. **只做原M單筆patch及回歸**：保留2025 XLI已知79檔身份、先前歷史價量proxy/CTA（不重下載）、原 M 營收同比+FCF margin各名次等權、正FCF及價量門檻、ticker tie-break。只在新 `RESULTS/us-2025-xli-odfl-sec-comparable-20261109` /局部原研究抽取器改 ODFL 的財報狀態；對原75/79、新覆盖、原PAYX/前五/ODFL名次做有數據比較；其他78檔原輸入不得變、既有2020 XLI 69/69及J負FCF −USD502.413m、2025 J同範圍FCF UNKNOWN不得變。禁止報新CAGR、正式alpha或策略採納。
4. **交付及關卡**：先凍結設計 `DESIGN.md`，交 `RESULTS/us-2025-xli-odfl-sec-comparable-20261109/REPORT.md`、來源/日期/期間/tag/數值/來源hash manifest、必要局部抽取測試與負例（未披露前使用、同季度/YTD、正負FCF、合併/出售口徑、historical CIK/ticker、2025 price SHA及原2020/J 2025/J parity），列測試與CI真結果，兩種hash seed回歸可重播。決策門檻 `ODFL_2025_SEC_COMPARABLES_DECISION_READY`：可以因缺源以 `DECISION_READY_LIMITED` 結案，但必須報原文精確查核結果、影響的0/1檔coverage、PAYX是否變、剩下真正缺口與一個有據下一方向。C11停止Writer並讀回commit，不自動派下一單。

## 護欄
- 不付費、不新增資料權限或帳戶、不接觸私人券商帳密、不交易、不借款放空；固定2016暖機、2017–2025研究，2026 holdout封存；USD100000研究帳、70% ETF核心/30%衛星、富邦公開25bps/side成本研究情境、G/I/M架構不變，002/003完全不寫。
- 本工單只做初步 M 財報/排序的 `PRELIMINARY_M_RANKING_ONLY`；**FORMAL_SIP_GATE_NOT_PASSED** 固定，不因只取收盤而改正式SIP原始OHLCV結論。不重跑CFTC、G/富邦買力、原J精確CFO找不到的被拒XML、舊CTA敏感度或2020/2025全池績效，不做Champion/Freeze/LIVE。
- C_AIStock_11是唯一Writer/coordinator；需要原 native Codex thread `do job` 後才算受理。受理前fresh核HEAD/INPUT blob SHA/STATE/TASK與前案writer_stopped，保存真native receipt並在同TASK/STATE同步RUNNING後才寫實質研究。主 L3 SOL_HIGH requested不等於 observed，真模型/effort若不可取即UNKNOWN。此單範圍小，預設單線，不盲 spawn任何helper。
