# 004 C1｜M品質選股整批材料性解決：SEC財報×退出權益×跨池績效決策

task_id: us-c1-m-materiality-resolve-matched-batch-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_substantive_materiality_batch_research
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_path: RESULTS/us-c1-m-materiality-resolve-matched-batch-20261109/TASK.md
report_path: RESULTS/us-c1-m-materiality-resolve-matched-batch-20261109/REPORT.md
predecessor_task_id: us-c1-second-pit-satellite-pool-m-crosscohort-20261109
predecessor_status: DECISION_READY_SOURCE_LIMITED
predecessor_writer_stopped: true
continuation_authorization: COORDINATOR_CONTROLLED_ACTIVE_RESEARCH
no_automatic_followup_dispatch_by_C11: true

- **預計交付**：本張工單以 2020/01/30 PIT 母體 111 檔、2020/01/31–2025/12/31 六年同窗，完成「M 基本面品質 × SEC 季報缺值 × 歷史退出/權益」的整批材料性分析及至少一組新的匹配帳戶重算；交年度 NAV／CAGR／MDD／成本／交易／現金、M 對同池等權／流動性／產業 ETF／QQQ 的差額、財報與退市缺口對差額的可計算影響及最終 C1 保留／淘汰／不可識別關閉決策。若已知免費資料無法提供完整 111 檔權益或合法可交易價格，仍須以增量、可重播的組合級反事實／資金曝險壓力及有界可觀測部分直接作出 C1 是否繼續發展這套 M 的決策；不得只產 coverage、單檔核對或重複上輪 NO-GO。
- **Roadmap 對應**：Roadmap v3.0 現行 C1「跨年度同帳戶策略候選實證」：上輪已有 30 組各 1,488 日配對，2020 子池 101/111，M 終值 USD250,405，對流動性優勢 USD26,179；但財報缺失保守回退使 M 終值減少 USD28,563（足以翻轉優勢），另有 10 檔缺連續歷史價格與退出權益、GE／EXC 分拆翻轉跨池比較。這些是已確認且可能改變 C1 M 保留／淘汰判斷的實質阻塞。本單必須以整批財報PIT/權益材料性和新的匹配帳本直接縮小或封閉該不確定性，交付 C1 候選決定；未來可能另派的資料補洞不構成當前工單 PASS。

## 必須先確認
- 使用者正式授權：「Read 最新 C11 成果（918cd48），Go next，請派工」且要求004依已知缺口材料性進行**完整批次**，不再逐股補洞；前案 C11 已 completed／idle。延續既有004研究總授權，以 C11 作唯一 Repo Writer 和唯一同帳本計算者。原生 `do job` 前確認最新 GitHub HEAD/INPUT SHA/STATE/TASK、前 Writer 停止與現行 Roadmap v3.0／Spec／派工契約。GitHub發布不等於原生執行；開始時依既有流程同步真實 RUNNING，結案保留來源/測試/CI/完成SHA。
- **不再每張工單結案後宣稱「004 整體研究暫停」**：本張完成後 C11 只結束自己的 Writer／TASK，將最新 `CENTRAL/CURRENT_STATUS.md` 記錄為 `C1_ACTIVE_COORDINATOR_CONTINUATION`（研究可由總管讀回接續），下一個新工單仍須由總管 fresh-read 後過兩欄 Alignment Gate、遵守唯一 Writer；C11 不能自動修改新 INPUT 或自行無條件開下一張工單。只有真越界／無可決策、未經授權金錢/實單才升級。
- 004的 **M=基本面品質**（營收成長、FCF、財務結構及估值）；不准將002或003的 Momentum/資金流因子當成004 M，也不把 G 價格/避險或 I 事件任意混入 M 的成效評價。對照維持 SPY 核心70%及三袖套各10%，G/I 關閉，以便單獨識別 M 的貢獻。

## 本單研究範圍與唯一重要結論
**主問題：原 2020 PIT 成分母體 M 品質排序，在全部111檔歷史可能候選（包括退市/分拆）之下，是否對同風險與同費用等權/流動性/ETF基準有可信的持續淨增量？如果不能，是否已有充分理由在 C1 淘汰目前這套 M 或作特定明確適用條件限制，轉研究其他更可靠的G/I/M進攻候選？**

1. **凍結證據與重用**：讀原 `RESULTS/us-c1-second-pit-satellite-pool-m-crosscohort-20261109/{REPORT.md,DESIGN.md,METRICS.json,SOURCES.json}`、既有 `tools/replay_second_pit.py`、2020 `RANKINGS.json`、六份 SEC可比校對、CTA HLCV/NYSE場地 OHLCV/十檔歷史公司權益來源。前案已證 2020母體 111、同窗可回放 101、2025最後一季可比財報87/101、2020子池M終值 USD250,405、流動性 USD224,225、等權 USD220,091、產業ETF USD223,997、M相對流動性差USD26,179；缺財報保守回退終值 USD221,841、相差 USD28,563；除 GE/EXC 原九檔排名翻轉。**不可重跑舊 CFTC、舊 G、已有失敗source路徑或重新做單股J/ODFL/URI跟進；舊結果只用哈希作對照。**
2. **先做金額／時間材料性矩陣，不以coverage當成果**：以每次季度決策為分母，對財報缺值、10檔沒有連續歷史行情（MXIM/XLNX/ARNC/FBHS/INFO/舊IR/KSU/NLSN/RTN/UTX）、分拆/併購現金及可核入帳假設，逐組計算「何時可能改變 M首名或1個10%袖套」「實際/最大風險預算」「能否翻轉USD26,179優勢」「對重入、現金、FCF排序及期限影響」。分類為 `MATERIAL_DECISION_FLIP` / `NON_MATERIAL` / `UNKNOWN_MATERIAL`。缺失可能非隨機；不得以當前存活者補滿舊池、以 UNKNOWN=0、以假定ETF回退作真實權益，或把10%袖套當歷史已賺到的報酬。
3. **一批解決可合法解的材料性缺口**：按對排名／期末差額敏感度選一組**多股票×多季度** SEC 同期可比 CFO−CAPEX/營收（核申報受理時點、財務範圍）及已核併購/分拆原件之確定數字，復用合法免費來源及現成快取/解析器；只在能改變全組帳戶決策時補資料，不能為了件數增長逐股開新TASK。退出價量如只有既有CTA綜合HLCV而沒有合併Open，必須維持代理身份；Fubon實際權益到帳/原始SIP缺口不得自行造值或突破來源授權。預先凍結補數範圍與採用標準，不能事後因結果挑補的股票。
4. **真正新帳戶配對**：使用既有USD100,000、2020/01/31–2025/12/31相同1,488交易日、富邦單邊25bps公開佣金＋Section31＋10bps滑價主情境及0/25bps敏感度、交割買力相同。至少完成一組**前案沒有計算過**的M處理方案（如只對金額有材料性的季度缺值做同一財報截止窗的可比修補、缺財報可靠性懲罰但不事後填0、或事前定義的品質准入與ETF回退），與**同時鐘同股票池** M原規則、等權/流動性/產業ETF及SPY/QQQ對照；逐年NAV／報酬、全期CAGR/MDD、終值/成本/換手/現金/集中度/流動性/前後分段。對未補十檔權益，用固定情境與資本曝險限額反事實壓測，明確區分 `EXECUTABLE_PROXY` / `RETROSPECTIVE_CONDITIONAL` / `UNIDENTIFIABLE`；不可把任意上/下界、調整後價格或假設補現金充作正式報酬。
5. **本張即作 C1 結論，不能遞延成下一單補洞**：用材料性矩陣、新同帳本配對、分拆敏感度和成本/相同beta歸因，三選一：
  - `C1_M_KEEP_CONDITIONAL`：在可核樣本下增量穩健、無足以翻轉的未解材料性缺口；明示適用母體與不能聲稱完整111檔alpha。
  - `C1_M_REJECT_THIS_RULE`：同池對照及缺值壓力顯示無穩健增量／明顯落後，以可核證據淘汰目前的M因子規則，不是否定全部基本面方法。
  - `C1_M_UNIDENTIFIABLE_CLOSE_FOR_CURRENT_FREE_DATA`：重大缺口仍不可合法界定，量化已盡力路徑及不可識別之經濟後果，**C1關閉目前這條M分支而非重發更多單股/coverage工單**；由總管日後決定其他有證據的C1候選方向。此決策不冒稱真有完整111檔淨績效。
- 必交 `RESULTS/us-c1-m-materiality-resolve-matched-batch-20261109/REPORT.md`（結論先行，年度 matched 6年表＋短的缺口材料性/上下界/淘汰決策）、`DESIGN.md`（前置範圍與比較前鎖定）、`SOURCES.json`（來源/原SHA/缺口）、`METRICS.json`（只公開聚合、不提交受限raw）、必要新研究程式/回歸測試，以及原TASK/STATE真實終態和 CI。新增局部測試/coverage也不能替代上述組合績效與決策。所有負結果保存，不宣稱50%達標。

## 財務／權限固定
2016 暖機；2017–2025研究主範圍，2020–2025同窗比較是既有合法子研究，不能把其CAGR直接當2017–2025整體表現。2026完全SEALED，不用2026 news/return挑參。USD100,000無入出金、無槓桿、借款或放空；70%核心ETF+30%衛星為常態研究基準；不修改002/003、任何真實券商資金/交易或現有股票名單、Champion/FREEZE/LIVE、付費服務或憑證。正式SIP OHLCV及Fubon個人實收成本/公司權益仍未通過，研究最高標 `EXPLORATORY_PROXY` / `RETROSPECTIVE_CONDITIONAL`，不能說正式券商可成交淨績效。若多個獨立唯讀子包有真實原生工具支援且無重讀/同scope衝突，C11可派最多2位唯讀helper；否則 C11單線，唯一Repo Writer/唯一帳本計算者。結束後回主討論：結果／下一研究方向／接球總管；不要自行把004恢復授權縮為只限本張或再次改為整體暫停。
