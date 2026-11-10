# us-c1-autonomous-portfolio-discovery-20261110

task_id: us-c1-autonomous-portfolio-discovery-20261110
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: NATIVE_ACCEPTED
native_codex_started: true
native_routing_status: NATIVE_ACCEPTED
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_type: bounded_c1_goal_driven_portfolio_discovery
task_path: RESULTS/us-c1-autonomous-portfolio-discovery-20261110/TASK.md
report_path: RESULTS/us-c1-autonomous-portfolio-discovery-20261110/REPORT.md
predecessor_task_id: us-c1-single-stock-return-signal-2017-2018-20261110
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: b11b9e819ef26f37de46fa367ba0ecdf121e8b1a
predecessor_task_blob_sha: 24f8d91b33a6c7e097acaf6dff4dbebe46c95baf
predecessor_research_sha: 5026a6f53a38940f57c0d0eb468854aed9db05f0
predecessor_completion_sha: 5b292af0819e4b76e051c1e413b0220c48ec63b4
predecessor_ci_run_id: 42658761050
deferred_research_option: us-c1-stock-event-increment-2017-2018-20261110
continuation_authorization: USER_REQUESTED_GOAL_DRIVEN_C1_AND_RELAXED_RESEARCH
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C1_COMPLETE_PORTFOLIO_SEARCH
roadmap_alignment_reference_sha: ebc4a846d31378696540ce952e593edf8e2a3899
roadmap_alignment_contract_sha: 59a5668cf6ab9230fb651d2b219b4e01e6047a3c
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED
status: DECISION_READY_NEGATIVE
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 7654e5a2572ca5ae488eabee145baf9f6a61c18a
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1c38c-e192-7780-8838-0a199a577362
native_started_utc: 2026-11-10T03:42:32Z
native_receipt_item_id: 01a1c38c-e2fc-7c93-9a1a-37c6992e8c8d

research_executed: true
ci: SUCCESS
completion_sha: a41badcdd30d75b0da5f7c8ed1e1a0e398e08826
decision_gate: C1_PORTFOLIO_TARGET_NOT_MET
evidence_scope: EXPLORATORY_PROXY
report_blob_sha: a5431ffbe6b6c1fa5b4e35fb921ad119a3dd9a6e
metrics_blob_sha: d5819aeba5c4a7d8ff2e2cf18d8c3bebc9ab6a8b
attribution_blob_sha: 01ca79a60ddca42442599f4284e72981f39e4e5a
sources_blob_sha: ff11a64338695c42fa27e753eaec483533df5f50
rules_blob_sha: 911b4f3fd473a0ab3a1f10ff856eb253d2270471
metrics_sha256: 6023e05d65e73291ce8ee74ed58e124d6a44f04558192d3eb95c655eb2c776bb
local_ledgers_sha256: df0602d42c58c8b056a8bcb95d1bdcc6c2a97281d9a5bf942c0d3a888e0dbe81
ci_head_sha: a41badcdd30d75b0da5f7c8ed1e1a0e398e08826
ci_run_id: 42752150147
local_tests: 148_PASS
full_accounts: 148

- **預計交付**：主動搜尋美股／ETF 基準與完整策略，交 2017–2025 同帳戶淨績效、最強可信候選、逐年和風險比較、報酬來源、淘汰原因與未達標差距。若有效資料有界，交可驗部分與具體阻塞。
- **Roadmap 對應**：v3.1 C1 同帳戶策略搜尋。本單直接用完整策略帳戶評估可實現淨複利，將單項訊號回測作候選證據，交可重現的保留或淘汰判定。

## 接手

發布者核對 Roadmap v3.1、現行規格和完整帳戶交付，Alignment Gate 通過。前案原 C11 Writer 已停止，成果及 [CI 42658761050](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42658761050) 已核。原 C11 是本單唯一預定 Writer。接手先核遠端 HEAD、固定 INPUT、STATE 及同一 TASK，登記真實原生回執。讀取限 004 合法資料與既有成果。寫入限本工單、直接需要的 004 研究程式、資料 manifest、測試及本單狀態。原始資料及大宗輸出留本機。

## 目標與研究自由度

- 以已交割 USD 100,000、2017–2025 連續帳戶最大化可實現的扣成本複利。CAGR >50% 為研究目標。可另列資料足夠的不同期間、本金與成本情境，和共同主比較分開。
- C11 自主建立有歷史身分與可成交證據的美股／ETF 池，從有效資料主動找廣泛基準，納入 SMH、QQQ、SPY、原 70／30、同池等權及新找到的強基準。列出母體、納入規則、資料覆蓋、上市與退出、成本和來源。把全期事後最強標的與按當時規則可選的基準分報，避免用今天的贏家回填。
- 自行決定 ETF／個股、資金與部位配置、集中度、持有或換倉週期、選股、退場和再入場。70／30、15% 衛星、固定小池、固定訊號與 5／10／20 日可用作對照或候選。G／I／M 按數據決定用法與增量測試。用可追溯的模型輸入與帳務保留完整決策證據。
- 允許有可核歷史價格、當時可交易產品和交易條件的純模擬槓桿情境。槓桿 ETF、融資或放空各按可驗適用條件處理，納入利息、借券、保證金、強制平倉、產品持有和成交限制。分報現金多頭與槓桿／放空結果及貢獻。缺融資或借券證據的情境標資料限制，現金多頭的可做比較先行。
- 比較帳戶使用同一歷史時點資料與可成交口徑，保留富邦公開費率情境、明示滑價、交割、買力與權益，分開呈現成本敏感度及無法核的個人實收。2026 保留封存。零新增費用，研究與模擬；正式採納、券商交易與 LIVE 另依授權。

## 執行與結案

1. 先產出基準比較與資料覆蓋，確認歷史強基準的可比口徑。再登錄至少兩個實質不同且有資料可回放的完整策略假說，建立共同帳戶。C11 依證據在同單調整搜尋或轉向，留存候選、嘗試範圍、淘汰原因和版本。單項模型負結果或個別資料缺漏列作中間證據，尚有可做完整帳戶時繼續。
2. 用走時序或固定分段驗證，同一測試段不回填訊號或選參。列出 2017–2025 已曝光、嘗試次數、樣本敏感度及結果對少數標的和年度的依賴。區分不同曝險造成的報酬差及選股／擇時、配置、現金、成本的增量。已知資料不齊時，報可核範圍、缺口與替代路徑。
3. 交主比較和成本壓力下的逐年 NAV、淨 CAGR、終值、最大回撤、恢復期、曝險、現金、集中、容量、換手、交易成本及持倉貢獻。與共同長抱、同池等權及自主發現的可比基準對照。指出最強可信候選，以及相對 >50% 目標與各基準的具體差距、風險與可驗程度。若可做的完整帳戶都不足以支持晉級，交已驗帳戶、負結果及可核阻塞，供決定是否續研。
4. 原 C11 在同單交 REPORT、METRICS、SOURCES、事前比較規則、研究記錄、重跑指令、資料與帳戶指紋、測試及精確研究 SHA 的 CI 狀態。持續到完整帳戶比較與結案，依同一 Writer 流程推送和讀回。原 [I 事件設計](../us-c1-stock-event-increment-2017-2018-20261110/TASK.md) 保留為選項，按前案有無可驗增量自主採用。

## 結案

148 個完整帳戶完成，均未達 50% 年化。無槓桿歷史對照首名 SMH 長抱年化 30.17%。槓桿探索首名 SOXL 趨勢年化 42.85%，回撤 −73.25%，早段優勢在成本壓力反轉。原 C11 停止本單寫入，2026 封存。 [報告](REPORT.md) · [CI 42752150147](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42752150147)
