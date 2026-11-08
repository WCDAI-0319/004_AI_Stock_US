# GIM 首輪研究回收審查｜同一工單續行依據

日期：2026-11-08｜作者：AI選股對話 Coordinator｜身份：**唯讀實證審查與下一輪研究建議**，非原生Codex派工、非原TASK/INPUT修訂、非完成/執行回執。

## 確認事實

- 現行工單：`us-gim-70130-decision-checkpoint-20261108`。既有原生主Writer `C_AIStock_11`；`native_turn_started_at=2026-11-08T04:02:22Z`；首次成果Commit `28d42251e46838b2cd7b51ab2b5c4a0758bd7a4b` GitHub created_at `2026-11-08T04:04:02Z`；間隔 **1分40秒**。這只代表啟動到推送間隔，不等同可取得完整運行時長/模型耗時。
- STATE 寫 `RESEARCH_CHECKPOINT`, `writer_stopped:true`, `gim_decision_checkpoint_ready:false`, `gim_event_decision_replay_executed:false`, `ci:NOT_RUN`。報告自承 `PARTIAL_EVIDENCE`：補兩個事件摘要＋合成Allocation原型，未有真實持股、ETF穿透、完整帳務互動及G/G+I/G+M/GIM可比數據。
- `CODE/gim_scenario_probe.py` 只有`decision(market_cap,event_state,quality,event_cap)`基礎約束，`tests/test_gim_scenario_probe.py` 5項新測試；原「42測試通過」包含37項既有測試，**並非42組獨立投資回測**。
- 使用者授權目標是**實際完成下一個決策點**，不是「做到一個短的部分研究就停」。時間快本身不是失敗門檻；**交付物不足且停止**才是這次真正問題。不可把此短回合的報告稱完成或另起工單重發指令。

## 原型經濟假說缺口（Coordinator 可獨立審查）

現有演算法：
```py
core = min(0.70, market_cap)
satellite = min(0.30, market_cap - core)
# confirmed事件：satellite = min(satellite, event_cap)
```

同樣 `market_cap = 0.50` 時現有結果為 `core=0.50, satellite=0.00`，**其實偷藏了「危機時核心先用盡額度，衛星歸零」的配置政策**；70/30只是常態預算，危機時的分配應交叉比較而不是由程式碼偶然決定：
- Pro-rata：總曝險50%→核心35%＋衛星15%。
- Core-first：總曝險50%→核心50%＋衛星0%（現有程式）。
- Risk-priority：對弱基本面/高事件風險標的優先減碼（必須G/I/M共同判定），仍受總額/單票約束。

**不能直接宣稱Pro-rata優於Core-first**，因為防禦時衛星風險可能更高；要看逐年CAGR、回撤、重入與機會成本、成本與樣本外才選。

第二個重大問題：`event_cap`施於**整個 satellite sleeve**，但I應能施於**受影響的特定issuer/ETF持股**，不能只因某公司負面事件就把30%所有衛星都砍至5%。需要持倉持股身份與ETF穿透（資訊不足標未知），每檔可採個股限制且總額受G限制。M只有high/weak/unknown，尚未建立歷史財報品質與排序；I尚無持續事件版本簿/退場與清除條件；Trading尚未接真正股數/現金/富邦成本/交割與未成。

## 可由Coordinator直接完成，毋須每輪派Codex

- 事件首次可得時間/來源與確認層級、新聞及公司基本面是否真的有關；製作正/負事件對照與經濟材料性分析。
- G最小資料來源、可維護性審查與缺漏/更新策略；M的基本面判斷框架與先驗假說。
- 從回測成果評估是否有真正的市場風險/事件/基本面交互價值，以及以CAGR>50%雄心對照的可信度，不接受只靠過擬合或新聞敘述的Alpha。

## 原 Codex Writer 必須實做的整合工作（同task繼續，不另建新task）

1. 實際可驗`G×I×M→issuer-level權重→下單建議→現金/交割`，包括ETF重複曝險（若缺數據要列材料性）。
2. A/B比較pro-rata vs core-first vs GIM風險優先減碼；對I個別issuer限額，含 G Red/恢復但I未清除/M品質未變；不能只把衛星當一個合成桶。
3. 追加真事件資料、負例、可重播事件生效/結案簿；做G only、G+I、G+M與完整GIM的相同樣本**經濟證據**，若PIT不足交可重播小事件窗的數值/不可比原因，不造全期alpha。
4. 原任務明確成功門檻是`GIM_EVENT_TO_ALLOCATION_DECISION_READY`：交完整差異表、交易/不交易及買賣原因、已驗來源/年份/時點、CAGR/MDD（只有相同可信資料可報）、費用/反彈代價、真實材料性缺口及需使用者作的**一個下一決策**。若不可行，交`EVIDENCE_BLOCKED_WITH_CONCRETE_OPTIONS`（必須是確定無法在授權/免費來源內繼續的具體阻擋與可選路徑），不能以`PARTIAL_EVIDENCE`當可停的終態。

## 後續執行護欄

- **驗收是證據/決策門檻，不是強制執行10分鐘或更久**；但「運行短、測試過、推送一筆報告」不等於完工。研究過程可短checkpoint/push，原主Writer應繼續下個合理步驟，直到真決策點或實質不可跨越阻擋。
- 原Codex task accepted INPUT、STATE、TASK 誰可改/何時改依`CENTRAL/DISPATCH_CONTRACT.md`，本Coordinator檔**不變更原生accepted scope、task identity、Repo Writer身份、模型設定**，不宣稱本檔已送達宿主或重啟Codex。若要續跑需沿同一主Agent既有thread及相同task，不分派第二名寫入Agent。
- 2026仍封存，當年選舉/資料中心只能作已曝光流程審計，不得用2026調參或當獨立OOS；不新增付費資料/付款、實單、槓桿/放空、Freeze、Champion、LIVE。
