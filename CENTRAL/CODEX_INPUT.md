# 004 C1｜用 2017–2018 建立單股報酬預測

task_id: us-c1-single-stock-return-signal-2017-2018-20261110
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
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_type: bounded_c1_single_stock_forward_return
task_path: RESULTS/us-c1-single-stock-return-signal-2017-2018-20261110/TASK.md
report_path: RESULTS/us-c1-single-stock-return-signal-2017-2018-20261110/REPORT.md
predecessor_task_id: us-c1-pool-forward-return-ranking-20261110
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: 583c4307c5f59ec4a5ac0982ec4238056d207580
predecessor_task_blob_sha: 8e3bbd9b088ccab205beef64db1ba6bc7e8b769c
predecessor_research_sha: e82006a844b492d6008a4371d6172ab7468fd565
predecessor_completion_sha: 1ff9937fc8e15c4de3c609e849d2288f6b883388
predecessor_ci_run_id: 42654207828
continuation_authorization: USER_REQUESTED_BOUNDED_C1_OPTIMIZATION
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C1_PIT_STOCK_SIGNAL_ABLATION
roadmap_alignment_reference_sha: 165b845c080df7bcaeaa791baabed127d85d8b9f
roadmap_alignment_contract_sha: c26a05a6a32f12cc89aa5ad755c9a517ca8bace7
reuse_decision: ORIGINAL_C11_PREFERRED_PENDING_NATIVE_RECEIPT

- **預計交付**：用 2017–2018 年當時可得的單股資訊，建立 5／10／20 個美股交易日的報酬與期末倍數預測。配對比較動能、基本面、合併模型與簡單基準，交 2019–2025 按時間驗證、扣成本帳戶與可重現判定。
- **Roadmap 對應**：v3.0 C1 候選實證。前案的四格趨勢與相對動能排序未通過 5 日主測，10 日 ETF 毛排序訊號未通過同帳本驗收。本單固定資料邊界與交易口徑，直接驗基本面有無增量、合併後是否改善單股預測及扣費結果。

依 [同一 TASK](../RESULTS/us-c1-single-stock-return-signal-2017-2018-20261110/TASK.md) 執行。單股預測僅用決策時已知的自身價量及財報；2017–2018 用於建立及校準規律，2019–2025 只驗證已固定的規格。5／10／20 個交易日均輸出報酬及倍數。原 C11 先保存原生受理回執，再一次完成研究、驗收、推送與結案。
