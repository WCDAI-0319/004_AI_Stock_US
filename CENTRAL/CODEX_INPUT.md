# 004 GIM｜跨產業事件／偽警報與品質資料延續實證｜前案DECISION_READY後新工單

task_id: us-gim-cross-sector-blind-audit-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
status: BLOCKED_NATIVE
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
writer_stopped: true
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-gim-cross-sector-blind-audit-20261108/TASK.md
report_path: RESULTS/us-gim-cross-sector-blind-audit-20261108/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_model: gpt-6.1-sol
requested_reasoning: high
success_gate: GIM_CROSS_SECTOR_INCREMENTAL_VALUE_DECISION_READY
predecessor_task_id: us-gim-70130-decision-checkpoint-20261108
predecessor_status: DECISION_READY
predecessor_completion_sha: 8ee23f9e9141ca7f099a30fdb3fa3588b9ceea02
predecessor_report_blob_sha: 67453af1147b2add28f3ec5e45149d746da3d80b
predecessor_writer_stopped: true

使用者 2026-11-08「Go next」，承接已達真實DECISION_READY的原GIM第一輪。**本任務有權在004 Repo內沿原 C_AIStock_11研究到下一個具有真實證據的決策點**：免費窄池、跨非醫藥產業至少2類、至少4個事先抽樣而非事後選贏家的事件/負對照、事件首次可得/解除與ETF間接持股PIT，對照 G/G+I/G+M/G+I+M 並在同一帳本實算，補必要OHLCV/公司行動/M基本面估值及事件增量更新/過期處理。普通缺檔、某一候選失敗或中途checkpoint，不是交還使用者重問GO的理由。

**GIM唯一三個投資決策模組**：G控制市場整體可投入曝險/防禦/恢復；I控制個股/產業事件與新聞、來源證據/影響機制/已確認程度及覆核；M控制逐股基本面品質、成長/FCF/估值。Allocation與Trading只有下游數學約束、配置、成交委託/買力/交割核帳，不是第四/第五決策層。常態核心ETF70%、成長衛星30%，危機可縮曝險。禁止使用今日知名贏家自動回填2017並聲稱當時可選；研究用受限股票池標RETROSPECTIVE_CONDITIONAL。**G原SPY 126D+VIX25防禦已顯著輸長抱，勿微調重啟**；已驗LLY/XLV/SVB原件與結果不做重複出差。

原 `RESULTS/us-gim-70130-decision-checkpoint-20261108/REPORT.md` 結論 `DECISION_FLOW_VERIFIED_ALPHA_NOT_ESTABLISHED`，不得把短窗模擬盈利視為正式可重複Alpha。本輪新增事件需先定樣本/來源選取規則，包含落空、未實現、誤判案例；明示資料可得的時間點，政策提案≠法規生效。所有模組和無I組別同一目標資產池、交易成本、假設及可成交代理，對照短窗和可行的連續帳戶；不可把短窗獨立重置湊CAGR。資料不足就量化受限/失敗及最小下一路線，不得虛構股價/SEC/ETF穿透/意圖/成交。真實2026仍 SEALED，使用者已曝光的2026新聞只作非績效流程示範，絕不用來挑參；2016暖機、2017–2025研究，USD100000，富邦25bps/side公開情境及滑價敏感度，不能依個人費率未知宣稱正式淨績效。CAGR>50%仍研究志向非已達成。無實盤/付款/槓桿/放空/自動Champion、Freeze、LIVE，僅改004。

**先讀`AGENTS.md`、`CENTRAL/DISPATCH_CONTRACT.md`、`CENTRAL/AI_RUNTIME_LEVELS.json`與前案REPORT，再讀新`TASK.md`。** 必交新 `REPORT.md`、事件原件與時間戳、代碼+測試+hash、G×I×M含反例的數字帳務、資料可維護性及下一個單一使用者決策。達門檻可標 `DECISION_READY` 並writer_stopped；不可交無證據的設計備忘錄替代研究。此發布端無原生followup/spawn工具，automatic_routing_enabled=false，**GitHub內容保存不是原生受理**。受理需由宿主重用既有thread時附native receipt/配置/實際時間，才更改 STATE，勿偽裝已在執行。

可拆唯讀包2個（①I跨產業來源與抽樣；②M/ETF/PIT/OHLCV），真正配置及宿主可用時才派；總整合、G研究、唯一Repo Writer與帳務仍是C_AIStock_11。無host工具就單線在宿主做，不盲spawn。舊任務資料與狀態保持原歷史。
