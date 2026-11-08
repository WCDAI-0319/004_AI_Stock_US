# 004 C1｜G風險同燈號的核心ETF保護與減碼優先順序：預登錄＋多年公平帳戶研究

task_id: us-c1-g-core-etf-sleeve-priority-matched-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_etf_core_g_exposure_allocation_research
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
task_path: RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/TASK.md
design_path: RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/DESIGN.md
report_path: RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/REPORT.md
predecessor_task_id: us-c1-m-materiality-resolve-matched-batch-20261109
predecessor_status: DECISION_READY_SOURCE_LIMITED
predecessor_writer_stopped: true
continuation_authorization: COORDINATOR_CONTROLLED_ACTIVE_RESEARCH

- **預計交付**：預先封存一個新的 G 市場風險假說「同一風險燈號、相同總曝險下，先縮衛星而保留長線核心，比等比例減碼或先縮核心更能維持淨複利且不惡化風險」；使用已存合法核心／產業 ETF 歷史代理，實際完成 2017–2025 USD100000 連續帳戶逐年同窗配對：70% QQQ 核心＋3×10% XLK/XLI/XLU 研究衛星ETF、G關閉的70/30長抱、G同燈號下衛星優先／等比例／核心優先三版本，並以QQQ、SPY長抱及70% SPY核心敏感度對照。交逐年NAV/報酬、CAGR、MDD、終值、成本/換手、平均曝險、反彈錯失、帳戶交割及同曝險配對差額，明確C1保留/淘汰/資料受限決策，且不可只完成文件或重算舊G。
- **Roadmap 對應**：RESEARCH_ROADMAP.md v3.0 當前 C1「跨年度同帳戶策略候選實證」：已核舊核心ETF研究中，QQQ長抱約20.79%CAGR、曾驗的核心ETF週減碼與全帳戶G防禦改善MDD但犧牲CAGR；原完整111股票M分支於前案a996ced關閉。當前未解C1問題是「相同G總曝險上限時，降低哪個既定70/30袖套的曝險，是否可改善反彈錯失/淨複利而不偷偷提高風險」；本單藉預先登錄的固定G燈號及三個同總曝險ETF帳戶直接交新增的多年配對績效與保留/淘汰結論，完成C1候選比較的一部分。不能用下一單承諾、改Roadmap、coverage/CI或重作已否定的B高頻輪動替本張過關。

## 固定發布前事實與本單定位
使用者核 a996ced 已完成且原C11 idle，要求 C1 繼續而原M完整111檔分支關閉。當期Roadmap v3.0／Spec／派工契約均已讀。主研究是**G（市場總曝險與對應風險狀態下的減碼結構）**，不是 M（基本面品質）、I（事件）或舊 ETF B高頻輪動。明確認定「優先縮哪個袖套」在本假說中**屬 G 風險控制政策的投資判斷**；Allocation只是把G核准的總上限與逐袖套上限轉成數學權重，Trading/Settlement只能執行、核帳，兩者不能自創技術/進出場判斷。原G路徑凍結，藉同燈號同上限配對隔離風險資金先減哪一層的效果。

已在GitHub派工時事前登錄 `RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/DESIGN.md`（在新績效產生之前）。C11開始前先驗證同TASK/INPUT/DESIGN/STATE的hash與提交先後；所有新增結果以原設計固定 A/B/C/D 交付，不可看到績效後改G參數、回測期、比較基準或研究定義。對已見2017–2025歷史樣本只稱已曝光研究，不得稱 blind OOS。

## 一張本質不同的實質C1研究工作
1. **讀/凍結已知來源**：讀 `RESULTS/us-cb-dual-sleeve-factorial-20261108/REPORT.md`、`RESULTS/us-v3-goal-driven-batch-research-20261109/{REPORT.md,DESIGN.md,SOURCES.json}`、`tools/replay_v3_batch.py` 既有 G淺防禦路徑與合法 ETF 2016–2025 代理、現有富邦美元帳本。先校驗過往來源及核心基準指紋，毋須重跑所有59組舊ETF B動能輪動、CFTC、單股M補洞或舊G閾值搜尋。尤其**不得改寫或重新啟動已結案111股完整M研究**。
2. **依已發布DESIGN執行新帳本**：2016暖機、2017–2025連續 USD100,000，核心 QQQ70%，衛星ETF XLK/XLI/XLU各10% 研究代理。用相同G cap路徑及同樣的2017–2025成交/買力，並行比較 A無G 70/30長抱、B G下先縮衛星、C等比例、D先縮核心，另SPY/QQQ單獨長抱。固定風險cap警戒87.5%、嚴重75%、復原全組一致；完整持有/訊號調整規則在DESIGN預先確定。不要換成事後精挑的正式核心ETF，不主張今日持倉回填2017；歷史ETF成立、重疊穿透、股息及價量口徑標示代理。SPY作核心的70/30同實驗為預先登錄次級敏感度，不作事後最佳。
3. **對照紀律**：先固定G週期、每個決策使用上一完成交易日資料，下一日開盤代理執行；G決定曝險上限，不讓Trading獨立發出進出場訊號。比較 B/C/D 必須每個日期目標總曝險一致並揭露實現總曝險差、實際交易票數/交割/成交價/費用。對顯著不匹配的實際曝險先用等曝險帳本/完整暴露分解再評增量，不得把超額風險或空倉差當alpha。研究最多固定滑價0/10/25bps，成本富邦公開25bps單邊佣金+各期Section31分項，嚴禁以低佣金替達標。
4. **多年度量化交付**：對所有主組交2017–2025每年末NAV和年報酬、全期CAGR/MDD/修復期、重大風險窗避損與反彈錯失、票數/換手/總成本/平均現金/總與產業曝險、QQQ／XLK重疊的透明風險限制、G生效與停止/恢復的決策時點。0/10/25bps +前後段（已曝光、不是新OOS）固定敏感度；SOURCES.json保留資料SHA及原始/調整價格語意；METRICS.json只公開可合法聚合，受限原價/逐日交易帳留本地。
5. **本張收束決策**：`KEEP_C1_G_SLEEVE_PRIORITY_CONDITIONAL` 或 `REJECT_C1_G_SLEEVE_PRIORITY` 或 `C1_G_ETF_SOURCE_LIMITED`。必須用新增同資金同曝險配對數字支持保留/淘汰；**只說「高波動該退場」、只給文檔/CI/coverage、重複已知 G core de-risk 劣勢，都不是本張有效研究交付**。若新機制失敗，仍應交真差額與未來 C1 適合研究哪個 G/I/M 假說的證據；但不能自動發布下一單。
6. **重現**：必要新 `RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/REPORT.md`、`METRICS.json`、`SOURCES.json` + 新研究程式與相關回歸/CI（兩種Python hash seed如可行），同單中核 SPY/QQQ已知基準、B/C/D相同 G訊號日期及同費用/settlement。CI真實狀態與原生完成收據分開，不能以CI PASS冒充alpha。

## 單Writer與原研究續航
沿用原 `C_AIStock_11` 原生 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`。本GitHub發布不代表原生受理；C11接收`do job`後fresh檢HEAD、INPUT/STATE/TASK/DESIGN hash、前案Writer停止，真native同步RUNNING再研究。原 C11 唯一Repo Writer及唯一同資金帳本計算者；如果宿主有經驗證的並行 agent 可最多兩個**唯讀**包（ETF資料/重疊與獨立結果核對），主Writer負責整合，不開新TASK、不假稱spawn。結案只停該工單 Writer，004仍 `ACTIVE_C1_COORDINATOR_CONTROLLED`；總管讀回後沿既有授權選擇後續C1研究，不把整體再次暫停、不擅自由C11改寫下一個INPUT。

## 固定紅線
2016暖機、2017–2025研究、2026 SEALED；USD100000無入出金、無槓桿/借款/放空，常態70/30，風險可降總曝險；公開富邦25bps/side只是情境不是個人實際費率、零付費預算、不購新金融資料、不登入付費、無實單、LIVE/Champion/FREEZE/正式名單不可自動採用、不得修改002/003；原ETF調整行情及未核歷史實際交割等皆須標 `EXPLORATORY_PROXY`／`RETROSPECTIVE_CONDITIONAL`。
