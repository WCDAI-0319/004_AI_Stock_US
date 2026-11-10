# 004 C1｜先建可交易策略雛形，再做快速優化

task_id: us-c1-portfolio-prototype-20261110
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_routing_status: BLOCKED_NATIVE
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_type: bounded_c1_portfolio_prototype
task_path: RESULTS/us-c1-portfolio-prototype-20261110/TASK.md
report_path: RESULTS/us-c1-portfolio-prototype-20261110/REPORT.md
predecessor_task_id: us-c1-autonomous-portfolio-discovery-20261110
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: c453c445e603677a4f2c1e66e9b65a2d01ec2e3c
predecessor_task_blob_sha: b53abf5f56efa69c9cd1a015efb81925a12b4f34
predecessor_research_sha: a41badcdd30d75b0da5f7c8ed1e1a0e398e08826
predecessor_completion_sha: cfc7895b63c150895f7e077ccd8b32ad1f741aef
predecessor_ci_run_id: 42752150147
continuation_authorization: USER_REQUESTED_C1_PROTOTYPE_PREOPEN15_REAL_COST_AND_ROADMAP_UPDATE
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C1_PORTFOLIO_PROTOTYPE_MATCHED_LEDGER
roadmap_alignment_predecessor_reference_sha: ebc4a846d31378696540ce952e593edf8e2a3899
roadmap_alignment_reference_sha: dd30ccb69c1900afd3bb86f5c800035a14d5a2de
roadmap_alignment_contract_sha: 59a5668cf6ab9230fb651d2b219b4e01e6047a3c
reuse_decision: ORIGINAL_C11_ONLY_PENDING_NATIVE_RECEIPT

- **預計交付**：一套可重播的個股＋ETF 策略雛形、2017–2025 連續帳戶與同口徑基準，含逐日委託／成交／未成／持倉／買力／交割／NAV、逐筆費用證據及敏感度、績效差距和一項有帳本證據的下一輪優化重點。
- **Roadmap 對應**：Roadmap v3.2 C1 策略雛形與同帳戶實證。直接交付完整策略、共用交易引擎與扣費基準比較，承接 v3.1 C1 已有完整帳戶驗收。

依 [同一 TASK](../RESULTS/us-c1-portfolio-prototype-20261110/TASK.md) 與 [Roadmap v3.2](../RESEARCH_ROADMAP.md) 執行。先按 002 的研究順序接好選股、持有退出、風控與資金競爭；第一版即採盤前一批、全日買賣最多 15 票及逐筆摩擦。完成完整帳本比較後才進 003 式優化。原 C11 先讀回本單並登記原生受理，再完成研究、驗收、推送、讀回與同單結案。
