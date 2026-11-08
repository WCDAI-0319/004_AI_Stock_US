# us-c1-second-pit-satellite-pool-m-crosscohort-20261109

task_id: us-c1-second-pit-satellite-pool-m-crosscohort-20261109
status: DECISION_READY_SOURCE_LIMITED
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: 0e300bdcfef0a52b799a3dd67e88546552ef5f9e
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-c1-second-pit-satellite-pool-m-crosscohort-20261109/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-v3-goal-driven-batch-research-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_task_blob_sha: c65254f642dbf88f519a9108040412b16495ac8a
predecessor_completion_sha: 73afeef30f10ba63fac2bc2666d20041f680b997
completion_sha: f9813b24bd97d8a7e9791f387bf872eb0fe001a3
success_gate: US_C1_SECOND_PIT_COHORT_M_MATCHED_PERFORMANCE_DECISION_READY

- **預計交付**：同一工單完成 2020/01/30 當時已披露 XLK 半導體／XLI 工業／XLU 公用事業「第二歷史衛星母體」與原 2016 固定九檔，在共同合法可比較的多年度區間（優先 2020/01/31–2025/12/31；不足部分必須標示起訖及覆蓋）的 M 選股跨池配對績效。以同一 USD100,000、核心70%/衛星30%、同費率/交易/日曆及可知公司行動計算，交出原 M 與第二池 M、同池等權、同池流動性/產業ETF 對照的逐年 NAV/報酬、CAGR、MDD、成本/換手、現金/集中度與相對差；另列跨池選股、ETF替代、存活者/權息缺口敏感度，以及「M增量能否跨母體成立」可核PASS/FAIL/資料受限決策。禁止只交單股排名/coverage/財報補洞；若完整跨池報酬被已證缺口阻擋，必須用可用的足夠長合法配對樣本給出量化結果，逐項量化缺口影響是否足以翻轉跨池結論，未達推論資格則明確NO-GO。
- **Roadmap 對應**：Roadmap v3.0 當前 C1「跨年度同帳戶策略候選實證」：前案19組 2017–2025固定九檔品質/淺防禦已證實選股優勢不穩（GE/EXC移除會翻轉）；本單直接交付 **第二個有PIT來源的歷史候選母體×相同市場期間的M選股配對帳戶績效**，解除 C1 中「固定九檔來源/分拆偏差使M跨樣本是否有效無法判斷」的已證研究阻塞，決定 M 是否繼續進 C2/需淘汰。2020/01/30歷史XLK/XLI/XLU申報持股與2016固定九檔來源已存；對照組同一實際可比較區間，不能拿2017–2019績效冒充2020才能上市/納入的標的。即使結果為負或資料受限，須提交足以支持C1保留/淘汰/NO-GO的量化跨池結論；下一張可能做什麼不能替本單通過。

## Publisher Roadmap Alignment Gate: PASS / direct C1 deliverable
Original authoritative Roadmap v3.0 blob: `165b845c080df7bcaeaa791baabed127d85d8b9f`, current phase C1. Evidence: previous fixed-nine 19-account cohort and GE/EXC flip, 2020 01/30 XLK/XLI/XLU PIT snapshot plus 2020 SEC comparables. The user's request explicitly demands cross-cohort matched **performance**, not a series of data completeness tasks. Publication PASS depends on actual matched M performance (or a quantified previously confirmed data blocker with available matched subsample and genuine C1 no-go decision), NOT on speculative future work. 2025 snapshot never used to preselect 2020. Field format checked before publishing (exact two nonempty fields above first H2), semantic decision recorded here by publisher.

## Research deliverables (same task, C11 sole writer)
1. Preserve existing original M, cash ledgers, source identity; pre-register 2020 as-of second cohort and matched 2016-fixed-nine comparison dates, baseline controls and ex-ante selection. Distinguish frozen-cohort 2020 strategy from hypothetical rolling historical membership.
2. Compute in one same-cost same-window multi-year account(s) M cross-cohort outcome, matched ETF/quality/equal/liquidity controls, year NAV/returns, CAGR/MDD, net proxy costs, exposure, turnover and 2020 exit/corporate action materiality (if accessible).
3. Give clear sample-dependence causal sensitivity and negative cases. If material missing data excludes full wallet, quantify impact and complete the longest legal matched comparison; if impossible label `C1_CROSSPOOL_UNIDENTIFIABLE_NO_GO` not PASS as alpha. Do not stop at annual ranking and do not patch J/ODFL/URI one by one.
4. Output `REPORT.md`, `DESIGN.md`, `SOURCES.json`, `METRICS.json` (aggregate; no restricted raw prices) and necessary scripts/tests; C11 stop at evidence-based retain/drop/no-go decision. Restore post-task pause, no automatic followup job.

## Constraints and native handoff
零預算；2016暖機、2017–2025研究邊界、2026_SEALED；同一USD100000已交割本金、無入出金/借貸/放空/槓桿；常態70%核心ETF＋30%成長衛星；富邦公開25bps/side情境、滑價另列及分項SEC賣出費與交割；無實單/無LIVE/無付費新帳號/無權限更動/無Champion/Freeze或跨002/003寫入。

Predecessor v3 batch report, TASK/STATE, native completion and stopped Writer have been freshly read. C11 original thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`; published input remains immutable. This GitHub publication is **not** native execution. User starts `do job` in original C11; C11 must record real native acceptance and update STATE/TASK before material write. No paid services, credentials, broker activity, 2026 research, formal strategy adoption or cross-repo modifications.

accepted_input_blob_sha: 0e300bdcfef0a52b799a3dd67e88546552ef5f9e

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bcee-5016-7ec2-8a42-3fcf96926fe2
native_turn_started_at: 2026-11-08T20:51:37.000Z
native_source_thread_id: 01a1bce5-2192-7321-b900-5186a7d9d01f

原 C_AIStock_11 本機回合 inProgress，收到指定本工單的 Do job。已核對發布 HEAD e71c7d2、INPUT／STATE／TASK、Roadmap v3.0 C1 及前案 Writer 已停止。實際模型與 effort 為 UNKNOWN。

ci: SUCCESS
ci_run_id: 42523071430
research_executed: true
decision_gate: US_C1_SECOND_PIT_COHORT_M_MATCHED_PERFORMANCE_DECISION_READY
validation_result: RETROSPECTIVE_CONDITIONAL
full_cohort_decision: C1_CROSSPOOL_UNIDENTIFIABLE_NO_GO
M_advance_to_C2: NO
research_checkpoint_report_blob_sha: 865455fd5741d08795854cc3c8d934bee853ecf5
research_checkpoint_metrics_blob_sha: f842ef9780c18917a9862bf011e35e409f9b6b54
metrics_sha256: f030d2d6b2d49ac1089d17e7770a123885375563e00c6fbd44a0f318681c999b
local_ledger_sha256: 171e581468f1e96f62444e8a114ae78880f02bed15b59501a604b9d0d5e10c8a
matched_accounts: 30
sessions_per_account: 1488
proxy_2020_cohort: 101_OF_111
local_tests: 110_PASS

2020 子池 M 年化 16.78%，高於同池等權與流動性。原九檔 M 同窗 17.70%，排除 GE／EXC 後降至 15.94%，跨池差翻轉。完整 111 檔未能驗收益與退出權益，保留 C1 NO-GO。原 C_AIStock_11 結束本工單，限定恢復授權用畢，後續研究及派工暫停。若再獲授權，優先驗可核權益及成交證據的完整歷史衛星母體。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42523071430)
