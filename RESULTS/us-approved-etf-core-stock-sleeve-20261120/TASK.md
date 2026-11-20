# us-approved-etf-core-stock-sleeve-20261120

task_id: us-approved-etf-core-stock-sleeve-20261120
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 8de0036b75d3a0d57787773a9d36327054f60892
predecessor_task_id: us-approved-core-etf-risk-parity-20261120
predecessor_state_blob_sha: 43489c1246eddb978468bb8a20187b4fa4424527
predecessor_task_blob_sha: 16d28eb998b007923ead79ecc909d8a8d02203b5
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 5f465a2222fb9c4021295391f07d46612f36a991
publication_guard_central_state_blob_sha: 082fe3352cfd9af618dfc06db84343d240baa399
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
spec_reference_sha: f45a2e7dbfc0c6cbad1c9590ba0ae4c66e798757
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: 188a16eee8976e93b9408e96dff4bb3d81c5f348
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_62_HIGH
requested_main_model: gpt-6.2-sol
requested_main_effort: high
observed_main_model: gpt-6.2-sol
observed_main_effort: high
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：交 ETF 核心、固定／有條件小額個股部位的連續費後帳，含等曝險、雙成本、LLY 在場／排除、三基準及分期，裁定是否保留個股部位。
- **Roadmap 對應**：C2 核准名單的部位管理，以及 v3.4 絕對報酬／同風險雙路。前次全名單配置在分期及排除 LLY 後反轉，本單直接測個股對固定 ETF 核心的淨貢獻。

publication_status: NATIVE_ACCEPTED
status: RUNNING
native_codex_started: true
native_host_status: ACTIVE_ORIGINAL_THREAD
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: false
accepted_input_blob_sha: ee5ef8c269ba8a7896e88ee2323e8cf0c7c5daaa
research_executed: true
ci: LOCAL_VERIFIED_PENDING_SOURCE_CI
input_path: RESULTS/us-approved-etf-core-stock-sleeve-20261120/INPUT.md
task_path: RESULTS/us-approved-etf-core-stock-sleeve-20261120/TASK.md
report_path: RESULTS/us-approved-etf-core-stock-sleeve-20261120/REPORT.md

## 發布與接手

使用者於 2026-11-20 台北時間授權派工。Roadmap Alignment PASS，依上列驗收與[前案工單](../us-approved-core-etf-risk-parity-20261120/TASK.md)。復用唯一原 C_AIStock_11。遠端已證前案停止；原生查詢未回傳，等待本單實際接手。原執行緒先核 main、固定 INPUT blob、同名 TASK 與 STATE，再同步真實受理、記回合和實際模型。研究單發布與接手回執分開。

## 研究與驗收

前案 [三 ETF 同風險完整帳](../us-approved-core-etf-risk-parity-20261120/REPORT.md) 已結案，保留 LLY 的整池配置優勢無法通過分期與排除壓力。本次把 QQQ／SMH 各半固定為核心，只回答小額個股部位的進出是否值得。既有核准清單為 QQQ、SMH、SPCX、LLY、ETN、VRT、BNTX、AMGN，沿用各檔當時的歷史資格、暖機和來源；SPCX 仍不能把同碼不同發行人拼接。無自動擴充名單。

在同一美元連續帳、同目標總曝險與買力下比較 ETF-only、固定小額等權個股、同上限但有條件進出個股。個股部位上限預設組合 15%，事前凍結精簡進出規則，未用的個股額度依同一核心權重回 ETF，原現金規則各臂一致。記實現曝險與事前風險匹配誤差。用相同規則交叉 LLY 在場／排除；排除只在研究帳，部位未使用金額回 ETF 並保留上限。復用合法歷史 2017–2025 與前案可比較窗口，分開披露共同窗、2022 重啟、分期與來源限制。沿用整股、歷史交割、盤前買力、企業行動、單邊 25／50 bps 加 10 bps 滑價，無新增付費資料或 FX 前置。

交全期及分期費後 CAGR、MDD、終值、回復時間、集中度、曝險、換手、成本和逐年／12、36 月滾動結果。保留同定義可復用的 SPY／QQQ／SMH 原始與事前同風險比較，依 v3.4 分兩路驗收。判斷個股是否有不靠 LLY 且結果跨期與雙成本可維持的增量；負結果用量化差距結案。可寫範圍為本工單目錄和必要隔離研究程式／測試、中央研究入口，原 C11 同單完成回執、實際模型、來源 SHA、測試、對應 CI 與停寫。2026 封存、正式策略與帳戶不動，普通 checkpoint 及可復原錯誤繼續。

## 原生受理

input_blob_sha: ee5ef8c269ba8a7896e88ee2323e8cf0c7c5daaa
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f7fb-f1d0-7ea0-b8d1-b33f8b9a8011
accepted_at_utc: 2026-11-20T08:05:24.786313+00:00
completion_sha: null

Codex Desktop 同名原執行緒本回合 inProgress，前回合 01a1f7aa-f471-76e2-8398-17abb30a9b9a completed。宿主 2026-11-20T08:04:06.245Z 啟動，08:04:06.635Z 讀回 gpt-6.2-sol／high。原 C11 單線接手本工單。

## 研究與本機驗收

三窗口兩成本完成 96 組比較帳。24 組原始 ETF 帳雜湊復用，72 組新帳。147,360 筆逐日 NAV、110,520 筆新增帳務、20,122 筆模擬成交及 41,072 筆滾動觀察完成核對。固定個股主成本全期費後年化 26.49%，排除 LLY 為 26.05%，ETF 各半對照為 25.60%。原始長帳 2024–2025 分期反轉，四臂兩條 v3.4 路徑均未通過。固定留作研究對照，條件式停止推進。2026 未讀。258 項本機測試已通過，等待本次研究提交的 GitHub CI。
