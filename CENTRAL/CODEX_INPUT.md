# us-native-routing62-quarterly-mixed-selection-20261119｜6.2 原生路由先行與季度 ETF／個股選股

task_id: us-native-routing62-quarterly-mixed-selection-20261119
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 9317f24f0a45b7709ddb3f8035dff814dd885554
predecessor_task_id: us-routing-fundamental-leadership-screen-20261118
predecessor_state_blob_sha: 8934ed02149c2f416a09024c3f42616c0af2c453
predecessor_task_blob_sha: 31505b12975c9bd04868cd7bb079fd767778c4c9
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 35f089f7ec32e80a22a53f7145b9eb0d39216091
publication_guard_central_state_blob_sha: 8934ed02149c2f416a09024c3f42616c0af2c453
roadmap_reference_sha: 00b959c873464b96b386782c355e023d7a5d9f47
research_roadmap_reference_sha: c076fdfa41d5c037dd7e56de0d582120a47c59d1
spec_reference_sha: 7060e494191f76ca6f55e71a640c37a8c5f35d91
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: 001d2ed27df21d8e2ca403ed06fce54818d01dd8
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_62_HIGH
requested_main_model: gpt-6.2-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：先實裝並驗證 6.2 路由，再實算八季 ETF＋個股 Top20→研究 Top10、各新增路徑的費後貢獻與三基準對照；交完整帳或逐欄可核缺口及 2026 驗收前置。
- **Roadmap 對應**：承接 11/18 年度選股目標及 C2 季度選股；以 2017–2025 資料讓股票型 ETF、新股及業務／產品證據都能進入當季選股，保留原 benchmark 與使用者最終選擇。

## 第一階段｜實裝 6.2 並做同入口原生驗收

1. 原執行緒接球，核既有回合已停止寫入、固定 INPUT 及最新 main，先保存受理回執。主回合明確請求 `gpt-6.2-sol`／`high`。本階段可以做路由修補與唯讀小測，研究等下列開跑條件。
2. 從 11/18 的 routing 回執找出缺失的宿主生效證據，沿正式發布／接單／路由入口修實作。重用已登記的 6.2 profile，讓本單會用到的 L3 透過正式解析入口取得 6.2 Sol high；同驗 L4 xhigh／L5 max 的 6.2 對應及舊快照相容，只有逐級有生效證據才把該級啟用。本單 L3 生效是研究前置；未使用的 L4／L5 分項交現況。L1／L2 原用途與 L6 封印依原授權。全域自動派工旗標依既有宿主驗收。
3. 先用同一正式入口做短測，保存路由 commit、profile、實際原生 call、thread／turn 或 run ID、宿主來源、requested model／effort、observed model／effort 及時點。主執行器和實際承接研究的子 Agent 各自核對；原生 requested 參數、設定、角色自述、測試 PASS 或上一輪回執不能代替本輪實際生效證據。先有正式入口的路由修補及本單實際使用 6.2 Sol high 的同回合宿主證據，再開跑研究。只顯示模型而未顯示 effort 時逐欄記錄並續查；如不能滿足、宿主拒絕或不可用，保留確切失敗／UNKNOWN，研究階段停在待啟動。
4. 研究完成時用真實完成事件及最終回執再核研究 run 生效的模型／effort；逐一列本單主執行器及參與研究的子 Agent，交是否實際用了 6.2，並將 routing 測試、研究本身、來源 CI 與策略裁決各自標明。

## 第二階段｜研究工作包

復用 11/18 財報覆蓋、歷史母體及原純個股排序。先做「原股票母體／可競選股票型 ETF＋個股 × 原排序／用當時可得的同類比較與產品、分部證據排序」，固定持有時鐘與成本，只有已證實有材料性的情況才加交互。ETF 走同類曝險、流動性、相對強弱與重疊診斷，QQQ、SMH 可競選並保留獨立基準比較。新股路徑以 2017–2025 同類上市事件驗證一般暖機／流動性／當時文件規則；SPCX 只作 2026 未來驗收案例，同名代號須核發行人與上市日。LLY／ETN 及同業以當時公司／產品／業務證據取樣，列 AI、半導體、電力、減重藥、抗癌藥候選及覆蓋，區分營收、獲利、訂單、臨床及尚未商業化；以一致規則計分和列漏選關卡。

實交 2024–2025 八季 ETF＋個股合計 Top20、研究 Top10、入選理由和使用者選擇留白；必要時以 2017–2025 可追溯資料延伸驗證。比較原排序、加入 ETF、新股、營運證據增量與 SPY／QQQ／SMH，費後報酬、回撤、換手、權益及可交易性同口徑。沿原 $100,000 連續帳與歷史交割，從已入選部位和三基準優先補可核的價格及權益；資料限制只影響整股帳可證部分，其餘選股研究繼續。完整帳若仍缺，交可重播代理和確切逐欄缺口，CAGR 留 UNKNOWN。交 2026 五檔及五主題的年度驗收方案與可達性；等既有封存政策前置達成才做一次具名 2026 驗收，本工單歷史研究不得為追求五檔而讀 2026 或白名單加分。紙上帳、排程、正式 FREEZE／Champion、LIVE、券商不在本單授權。

## 接球與結案

原 Writer 單線承接本 repo；既有快照與前案維持原身分。階段檢查留在同一 TASK。本次發布僅固定工單。
