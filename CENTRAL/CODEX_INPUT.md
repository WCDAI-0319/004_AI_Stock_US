# 004 C1｜池內 5／10 日預期報酬排名

task_id: us-c1-pool-forward-return-ranking-20261110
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
task_type: bounded_c1_walk_forward_pool_ranking
task_path: RESULTS/us-c1-pool-forward-return-ranking-20261110/TASK.md
report_path: RESULTS/us-c1-pool-forward-return-ranking-20261110/REPORT.md
predecessor_task_id: us-c1-sector-rotation-gate-audit-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: 30f9b52e87ada76360b4d9013a2fd02b449c2d9b
predecessor_task_blob_sha: e9e33d56a897d200d308afdcf3c31496f23c7356
predecessor_input_blob_sha: 0debe40bd50d19545b60604bf3873fb08764e095
predecessor_research_sha: 9df92ff009e23e7987688fcd4e7c52aa60d185ba
predecessor_completion_sha: 630f2839adf397da03ac731dcbe9b75e754dbb4a
predecessor_ci_run_id: 42652116002
queued_revision_sha: b2b1d50fdf9acb71e931bb8e8cc559a59a701203
queued_task_blob_sha: 820bbb3d3e5d9f91d80cc9b141ff6050d8c20ea6
continuation_authorization: USER_APPROVED_BOUNDED_C1
research_budget_twd: 0
research_window: 2017-2025
warmup: 2016
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C1_WALK_FORWARD_POOL_RANKING
roadmap_alignment_reference_sha: 165b845c080df7bcaeaa791baabed127d85d8b9f
roadmap_alignment_contract_sha: c26a05a6a32f12cc89aa5ad755c9a517ca8bace7
reuse_decision: ORIGINAL_C11_USER_CONFIRMED_WAITING_READBACK

- **預計交付**：每天為合格池內 ETF 與個股產出同口徑 5 與 10 個美股交易日預期含息報酬、預測誤差與排名，以同帳本回測 Top 3／Top 5，核實扣費換倉增益、整體複利與回撤。
- **Roadmap 對應**：v3.0 C1 同帳戶候選實證。原輪動按類股槽位與風險條件接手，個股試驗限固定小池。本單直接驗證跨 ETF／個股的事前預期報酬排序與換倉門檻，交可重現的保留、淘汰或資料受限判定。

依 [同一 TASK](../RESULTS/us-c1-pool-forward-return-ranking-20261110/TASK.md) 執行。5 個美股交易日為主測，10 個交易日為對照，兩個週期各自訓練、校準與排名。原 C11 在原使用者回合核對此固定 INPUT、STATE 與 TASK，保存受理回執後一次完成回測、驗收、推送與結案。
