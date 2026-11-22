# us-gim-november-event-completion-20261122

004｜補齊 11 月美股早警與回補事件

task_id: us-gim-november-event-completion-20261122
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 3e9f593377e6b62d2bd34d2568b185001d36828d
predecessor_task_id: us-gim-early-warning-and-staged-reentry-20261122
predecessor_state_blob_sha: 1b2e67dc3f3c40fab7c8a927641311c32e566aad
predecessor_task_blob_sha: 8c8a83991bba795ff598027e9c9d4cfac4991e2a
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: f7741f68d08e2742396e99023a6409bbc560685a
publication_guard_central_state_blob_sha: 1b2e67dc3f3c40fab7c8a927641311c32e566aad
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
detailed_roadmap_reference_sha: 300ae092fd5e674a7e552540c5c341d885dc1b19
spec_reference_sha: f45a2e7dbfc0c6cbad1c9590ba0ae4c66e798757
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: 188a16eee8976e93b9408e96dff4bb3d81c5f348
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_62_HIGH
requested_main_model: gpt-6.2-sol
requested_main_effort: high
observed_main_model: UNKNOWN
research_window: 2017-2025 rules frozen; no historical rerun
diagnostic_only: 2026-11-02..2026-11-20, after existing rule freeze
research_budget_twd: 0
input_path: RESULTS/us-gim-november-event-completion-20261122/INPUT.md
task_path: RESULTS/us-gim-november-event-completion-20261122/TASK.md
state_path: RESULTS/us-gim-november-event-completion-20261122/STATE.md
report_path: RESULTS/us-gim-november-event-completion-20261122/REPORT.md
user_authority: direct-user-20261122-dispatch-00234

- **預計交付**：沿凍結的原規則與候選補完 11/09–11/20 的有效價格、逐日預警、首可成交日、回補狀態和費後淨差。無法核實的欄位有明確日期與原因，並給出本案採納或止於歷史結果的建議。
- **Roadmap 對應**：004 C2 核准池部位管理、v3.4 同風險比較。前案歷史增量未達採納門檻，11 月診斷只驗到初跌。本單直接釐清後半段能否在可執行時點避開後續回撤。

## Roadmap Alignment PASS

[原診斷](../us-gim-early-warning-and-staged-reentry-20261122/NOVEMBER_DIAGNOSTIC.md) 已證實初跌未避開，欠 11/09–11/20 同口徑價格和期末 NAV。沿同配置、同成本和同時序把未結診斷驗完。

## 工作與驗收

1. 原 C_AIStock_11 以原執行緒接手。歷史規則固定在 `3da76336ede3a4209efedb61b9f2edfe9b672a21`，既有成果沿 `1ad7f65f23f31d75383046be7a92009ca723dc9a`。沿 11/02–11/06 已核資料，補 11/09–11/20 及所需暖機的正常盤開收盤、信用 HYG／IEF、SPY、九產業 ETF、VIX 與兩個既有配置的交易／持倉價格。優先既有合規快照及免費公源，來源不完整時可驗先前用過的 Kibot guest 原始日線，先證明重疊期及日線調整口徑和原決策相符，再接用；未可證時列為代理，不替原線補值。原始行情留在許可範圍及本機。
2. 沿 `tools/diagnose_gim_november.py` 重現同一警報時鐘。僅在有效價格足夠時以 LLY 限幅月等權、QQQ30／SMH70＋現金的原帳口徑與原固定配置、原 200 日線風控、候選個別建事件帳。沿 25／50 bps＋10 bps 滑價及原規費，常規開盤模擬。列原可知時間、最早可執行開盤、主跌及後續回撤避開多少、回補何時發生及錯失反彈、費後期末差。11/20 收盤後才可執行或尚未回補的狀態留未結。
3. 先交已可核實的日期，再標精確缺資料或未驗證的項目。以事件事實回答能否降低回撤及代價，無須重跑 2017–2025 或改規則。正式 2026 樣本外封存、不改核准清單、排程與帳本、不付費、不下單、不升版。附固定 INPUT、原 Writer 受理及實際模型回執、來源指紋、適用測試與 CI。
