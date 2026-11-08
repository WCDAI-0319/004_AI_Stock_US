# 004 M｜歷史可投資母體 × 固定品質評分遷移驗證

task_id: us-m-historical-universe-quality-migration-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_research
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
task_path: RESULTS/us-m-historical-universe-quality-migration-20261108/TASK.md
report_path: RESULTS/us-m-historical-universe-quality-migration-20261108/REPORT.md
predecessor_task_id: us-m-satellite-pool-bias-scale-audit-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者 2026-11-08 已明示「請派工 004」，承接已讀的 `us-m-satellite-pool-bias-scale-audit-20261108` 的唯一優先方向：**先重建 2020/01/30 與 2025/11/28 兩個固定歷史截面的 XLK/XLI/XLU 可投資母體，使用完全相同的原 M 評分，比較原九檔固定池、同期適格動態候選的排名/選入/退出差異，判斷母體品質遷移是否值得展開全期策略研究。** 此輪只是一個有界線的科學驗證，不改當期正式投資名單、G/I訊號或70/30目標，不擅自跑新完整版2017–2025優化回測。

## 必須繼承前案實證、嚴禁重跑
- 前案 `us-m-satellite-pool-bias-scale-audit-20261108` 於GitHub已 DECISION_READY 且 writer_stopped:true，324個原發行人季度檢查、73本機測試與CI；過去 M 品質年化17.43%、同池等權16.70%、固定流動性首名19.87%、QQQ長抱20.76%，均為已知固定九檔的2017–2025受限代理結果。剔除GE/EXC後M相對等權差由+0.73pp翻轉為−0.38pp。這些結果及其相關檔案原位保存不重算。
- 原CFTC 522週/86配對帳戶負結果、G退場/再入50組、富邦買力81組與既有43組也不能重跑或更改；2017–2025研究、2016暖機、2026封存。只精確消費舊M評分與既有來源，例如 `RESULTS/us-m-satellite-pool-bias-scale-audit-20261108/REPORT.md`、`AUDIT.json`、`SOURCES.json`、`DESIGN.md`、`tools/audit_m_satellite_pool.py` 及前案SEC SIC/ETF holdings/交易價來源。
- 一開始就分開：母體可用性/選入分布（可審）、連續美元帳戶總回報或alpha（本任務**尚未獲授權證明**）。不能把九檔或兩個截面之選股強度當成正式可交易全期CAGR。

## 本工單有限工作
1. **鎖定日期、母體與原 M。** 在讀任何新截面績效以前，先把兩個決策截面2020-01-30及2025-11-28、XLK/XLI/XLU當時最晚已公開的ETF成分與SEC filing-time SIC/ticker↔CIK/股別/上市可交易性、20個完整交易日價量、原模型對應的季度「同accession同期間」營收年增、累計CFO-CAPEX、估值代理和原本不可選判準寫入新 `DESIGN.md`、待比較清單和來源hash。**M評分公式、正FCF門檻、權重、缺值規則保持原值**。2020/2025只能用各自決策前實際已公布資料，不可拿ETF報告期日期充當披露時間；確認2019/12/05 N-CSR可用於2020/1，而2025/12/05 N-CSR不可用於2025/11/28。前日收盤後才發布的資訊依交易時鐘處理。
2. **真實可投資分母與資格漏損。** 沿前案報告的三類候選分母2020為半導體70/航太15/電力46，2025為70/19/43（均為歷史SIC代理，不是已核全市場ETF成分）重建當時有證據的「可投資」「可觀測」「可排名」三層。釐清ETF成分及其申報日期與上述SIC子母體是否不同，不能偷把航太SIC樣本稱完整XLI。按前案審查閾值：ETF披露持股→歷史CIK/證券身分映射至少90%、20日價量+可比財報覆蓋至少80%，並逐產業列實際分子/分母。退市/收購公司 ACIA/AJRD/AGR 必須以當時已在池身份保留、缺價保持缺價；不以未有完整Stooq連續行情而移除，對是否會影響排名做材料性界定。若樣本日期ETF成分/來源不符，分別標可評和不能聲稱處，不為湊覆蓋率回填事後成分。
3. **同規則對比「原固定九檔」與「歷史動態合格母體」。** 在每個截面產出可審核排名表：選入者、未入原因、缺值、當時 first-seen、原 M 分數、原九檔與動態池重疊/替換、產業及集中度。用相同M、同資料截止日比同池等權與固定流動性首名的**截面選擇差異**；可做固定資料上的小型排序穩健性/局部成本容量測試，**不允許**用其後漲幅去挑選候選或直接算成正式alpha。不補不真實的單一M財報缺口，不自創新M因子。NEE的公用事業合併CAPEX與GE/EXC權益保持具名不確定，不按0補。
4. **研究門檻及下一個科學決策。** 判斷上述兩個截面是否在身分90%／可用價量+財報80%、能理解退市/分拆風險、合法免費來源和無嚴重PIT前視的條件下構成可重複候選形成；量化候選數、股別/身份/價格缺漏、每個排名翻轉的材料性，列出哪個最小額外來源解鎖全2017–2025季度無前視調整。若通過：提出**下一份需另派工才可做的**2017–2025連續帳戶 M品質遷移配對研究設計，與原固定9/同池等權/流動性首名/SPY/QQQ、成本和退市權益用相同口徑；若不通過：準確回報哪個分母、PIT、退市行情或公司行動阻擋 alpha認證，以及最小有價值的差額，不假裝通過。
5. **交付/終止**：新 `RESULTS/us-m-historical-universe-quality-migration-20261108/REPORT.md`、`DESIGN.md`、具日期來源manifest、兩截面逐檔候選/排名證據、測試/CI/commit/readback的可審核摘要。完整比較 `ORIGINAL_STATIC_NINE` vs `HISTORIC_ELIGIBLE_COHORT` 的資格、M排名及覆蓋，至少說清是否可計算以及差距。成功門檻 `M_HISTORICAL_UNIVERSE_MIGRATION_DECISION_READY`：兩截面審查達可下結論，產生資料通過/受限的科學決策與唯一下一研究提案；不需要為避免留UNKNOWN而假造假設。局部來源被擋只阻擋受影響正式結論，其餘已可核項仍執行至有價值決策點，不無限重跑搜尋。

## 組織與不可跨越護欄
原C_AIStock_11唯一004 Repo Writer/共享帳本計算者；由使用者在**原Codex對話 do job**後才有原生受理。開始先 fresh 核GitHub HEAD/INPUT blob/STATE/TASK與前案 writer_stopped，保存真 native receipt/accepted_input_sha並一次同步 RUNNING；本發布不能代替原生接手。若原生宿主真可查有配置相容唯讀helper，可分①ETF/CIK身份+退市資料及②SEC財報/20日價量PIT兩包，主C11統整和唯一寫入；不能盲spawn或把文件當已派出。主work_class L3 SOL_HIGH是requested而非observed，L4/5需具體理由、L6封印。
只改004本task/必要局部來源與測試；002/003不修改；沒有實盤/券商帳戶/憑證/付款/付費資料/高頻交易/槓桿/放空/實際持倉改動；2026 holdout全封存。70%核心ETF＋30%衛星、USD100000單一現金帳、富邦牌告佣金25bps/side及滑價成本口徑、GIM唯一三決策模組保持研究基準；不自動Champion、Freeze、LIVE、不變更正式投資核准清單。完成後停止Writer並回報結果/下一步/接球人。
