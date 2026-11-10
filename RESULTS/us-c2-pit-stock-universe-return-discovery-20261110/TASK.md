# us-c2-pit-stock-universe-return-discovery-20261110

task_id: us-c2-pit-stock-universe-return-discovery-20261110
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
task_type: c2_pit_stock_universe_return_discovery
task_path: RESULTS/us-c2-pit-stock-universe-return-discovery-20261110/TASK.md
report_path: RESULTS/us-c2-pit-stock-universe-return-discovery-20261110/REPORT.md
predecessor_task_id: us-c3-weekly-refill-equal-weight-robustness-20261110
predecessor_status: DECISION_READY_LIMITED
predecessor_writer_stopped: true
predecessor_state_blob_sha: 316a9f09ada04d3c946a01bd8d4afab4a44a3554
predecessor_task_blob_sha: 921a733e54d9bd9c6f8d7a7d27b2d50210f565c4
predecessor_research_sha: 8eac04dd9f00f5904648ce09b57a4fac960c23fa
predecessor_completion_sha: 6d94ce063d0a3564cd62dfa39240bb97ad468546
predecessor_ci_run_id: 42784652361
continuation_authorization: USER_DIRECTED_C2_RETURN_DISCOVERY_SMH_ONLY_2026_SEALED
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C2_FULL_ACCOUNTS_AND_SMH_RETURN_GATE
roadmap_alignment_predecessor_reference_sha: 4c995d913c0ee77d58d8a2c6d9c844f1f7ac66fb
roadmap_alignment_reference_sha: 3b7525ba9cea112a0aefc2e3df02dbbe0ad5e8d5
roadmap_alignment_contract_sha: 59a5668cf6ab9230fb651d2b219b4e01e6047a3c
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED

writer: C_AIStock_11

accepted_input_blob_sha: dca05c0cbbf96bb9bf52817d40f3aaaf27601037

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a

native_turn_id: 01a1c4b4-a9b5-7b61-9be3-658b52a68ba6

native_receipt_item_id: msg_01a1c4b4-aba1-7613-a774-028af6c88f1d

native_started_utc: 2026-11-10T09:05:36.736Z

writer_stopped: true

status: DECISION_READY_NEGATIVE

decision_gate: C2_NO_TESTED_CANDIDATE_EXCEEDS_MATCHED_SMH
evidence_scope: RETROSPECTIVE_CONDITIONAL_EXPLORATORY_PROXY
research_executed: true
ci: SUCCESS
completion_sha: dc0422cc5e6dfd5d31b43325f9f3b8c3539b1ccc
ci_head_sha: dc0422cc5e6dfd5d31b43325f9f3b8c3539b1ccc
ci_run_id: 42789072463
matrix_accounts: 30
followup_accounts: 20
account_days: 113100
local_tests: 158_PASS
report_blob_sha: d80d6aee320a4d0cde9d18f10d5f5db25c18f31a
metrics_blob_sha: f761700d64a6607b8f36a78292de617403070e62
followup_metrics_blob_sha: 8ae4e0789277e8d5fc08799e8a18f0369bbcb11b
sources_blob_sha: 0a1f9965689792e70b5cb203a861eaece8b528ed
audit_blob_sha: cd473182b235f10ea46d4dd264739b857cb8c586
metrics_sha256: dbfc7b4701683d5e7284581f6e85022faeef1963f5df080d8fc4022e5610537c
local_ledgers_sha256: 7954767d8596bfe99c09faea540c18e6931638888208b573e0de22d9580bb599
followup_ledgers_sha256: 83e759920a554ecb939944ebd86e2641943772c2a3656bdd60d9f21b797a9721

- **預計交付**：2017–2025 四組同引擎完整帳戶、擴池與財務各自增益及交互、最強可信候選與同口徑 SMH 長抱的逐年與全期差距、風險與資料歸因、可重播驗收及升階判定。
- **Roadmap 對應**：v3.3 C2 報酬探索。直接檢驗擴大歷史時點個股池與加入財務能否提高扣成本後的複利，並用全期淨 CAGR 嚴格超過 SMH 長抱判定能否進 C3。

發布者判定 PASS。v3.2 C2 已要求用同帳戶檢驗高影響機制及必要交互。C3 配對結案的每週補位與同池等權季調淨 CAGR 為 16.38%／20.34%，同引擎 SMH 長抱為 30.18%，已確認報酬差距。使用者核准回到 C2，v3.3 明訂先查報酬來源，再依 SMH 升階。本單交四組完整帳戶及最強候選，直接驗證擴池與財務增量能否縮小或超越差距。[前案](../us-c3-weekly-refill-equal-weight-robustness-20261110/REPORT.md) · [現行 Roadmap](../../RESEARCH_ROADMAP.md)

## 四組研究帳戶

| 股票池 | 價格動能 | 價格動能加當時可得財務 |
| --- | --- | --- |
| C1 原型小股票池 | A | B |
| 依當時可核身分及客觀資格擴大的股票池 | C | D |

- C11 先登錄股票池生成、股票類型與流動性、同分處理、動能窗口、財務權重、持有／退出、配置、G／I 及成本。動能按盤前當時可得的價格跨股排序，財務增量放在 M，使用首次發布／可用時間。使用歷史名錄、公告及有證據的上市、退市、換碼與權益，依已知時點建池。固定小池的存活／事後名單限制須揭露。共用 ETF 資格若納入四臂須一致。C1 原始規則另作歷史對照，A 不冒稱原策略重播。
- 四組共用配置、持有／退出、G／I、票數、成本和帳務。比較 C−A、D−B 的擴池效應，B−A、D−C 的財務效應，及 (D−C)−(B−A) 的交互。財務缺值保持 UNKNOWN，另外以同日同財務覆蓋母體配對價格臂與財務臂，量化資料篩選效應。依當年、產業、流動性及入選曝險記錄覆蓋。只有各臂口徑可比時，才歸因單一機制。
- 先復用 004 已核的歷史身分、價量代理及 SEC 財務證據，依資料政策保存來源、使用權、實際可得時間與 manifest。不得用現在的名單回填、用後來修訂值交易、用未證實權益當零，或把台股資料、費率和參數帶入。若全期覆蓋不足，先跑有時點證據的較窄或分段配對及其他合法可重播帳戶，量化缺口和影響。分段或代理帳戶須明列比較範圍與證據等級，資料缺口不得冒報完整四臂。
- 主矩陣完成後，依帳本材料性在同單做有證據的比較，可檢驗續抱時間、部位集中、強勢股再配置、退出／再入與市場防禦，分開揭露個股、產業曝險、換手和成本。舊固定小池、70/30、固定目標權重和 5／10／20 日是候選設計，C11 自行決定必要比較。保留事前設定與試過的變體及負結果，對調參使用按時序的訓練與後段檢驗，揭露重疊及任何已見樣本。

## 完整帳戶與驗收

- 2016 暖機，2017–2025 各臂與 SMH 同一起始日、已交割 USD 100,000、連續現金多頭、無外部入金／提款。盤前一次鎖票，每日買賣合計最多 15 張實際送單，未成／部分成交計原票。以相同引擎處理買力、限價、未成、容量、費用、權息與適用交割。復用 C3 可重播主成本 25 bps 佣金／10 bps 滑價與已證分項規費，另列敏感度、股息扣繳與個人實收證據；代理與未知分列。SMH 同窗買入持有，揭露實際模擬入場與估值方式。兩個 C3 策略按同口徑沿用或重播作對照。
- 報四臂和最強候選逐年／全期淨報酬、CAGR、終值、最大回撤、回到前高時間、集中度、現金與換手、成交容量、成本、各主要持股／產業與少數年份的貢獻。交按時序的後段與滾動結果、成本壓力及逐日／逐筆核帳。用同一淨口徑以 CAGR 嚴格高於 SMH 判定 C3 準備資格，另列相對 50% 研究目標差距。已知重大缺口可能翻轉時，保留受限結果，交所需證據與材料性。未勝出就交最強可信完整帳戶、差距及負結果，保留在 C2。
- 原 C11 為唯一 Writer 與計算者。先讀回遠端固定 INPUT、STATE、TASK，以原執行緒和實際回執登記受理。可讀 004 研究、政策和依法可用的免費來源。寫入限 004 必要研究實作／測試、可公開來源身分、同單成果、研究索引及受理／結案狀態。原始資料與大帳本依政策留本機。研究零新增費用，不讀取 2026 資料或績效。
- 例行 checkpoint 直接續跑。完成同單報告、可重播入口、核帳、相關測試、CI、推送及遠端讀回。記錄研究版本、來源、適用範圍、報告與帳本指紋及驗收狀態。正式採納、LIVE 與解封依原授權。

## 結案

四臂矩陣、同覆蓋與後續共 50 組帳戶驗收。最強同資格候選小池純動能季度更新年化 20.93%，同引擎 SMH 30.18%。所有已測情境未過升階門檻，留在 C2。擴池與財務加權未增益，無調價 USD 5 診斷仍未勝。原 C11 停止本單寫入，2026 封存。 [報告](REPORT.md) · [主核帳](AUDIT.json) · [後續核帳](FOLLOWUP_AUDIT.json) · [CI 42789072463](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42789072463)
