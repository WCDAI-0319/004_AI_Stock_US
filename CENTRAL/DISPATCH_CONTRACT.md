## 2026-11-12 新任務驗收引用更新

新任務按[Roadmap v3.4](../RESEARCH_ROADMAP.md)及[SPEC](SPEC.md)驗收，包含絕對報酬與同風險核心配置兩路。下文涉及SMH唯一升階門檻的歷史口徑不再適用新任務，舊已發布INPUT／受理快照保持當時範圍；發布／原生受理／停止及單Writer規則不變。

# 004 任務發布與執行規範

## 發布

任務發布前定唯一 `task_id`、可讀／可寫範圍、目標、驗收、資料限制、主要 Writer 與輸出位置。發布物為 `CODEX_INPUT.md`、初始 `CODEX_JOB_STATE.md` 和 `RESULTS/<task-id>/TASK.md`；三者使用同一身份。已發布 INPUT 保持固定，後來的要求先核原任務狀態，不能原地把新目標寫成原授權。只有前任務真實停止或明確取消，才能發布相衝突的新任務。

發布前以現行 [STATE](CODEX_JOB_STATE.md) 和同一任務的 TASK 核對任務身分與真實狀態。已發布、已受理及已完成的工單沿用各自的發布與受理紀錄。沒有宿主回執便不能把 `PUBLISHED_NOT_ADMITTED` 升為 RUNNING。

### Roadmap Alignment Gate

發布者在提交或推送新派工前，讀取現行 [Roadmap](ROADMAP.md)、[詳細 Roadmap](../RESEARCH_ROADMAP.md)、[Spec](SPEC.md) 與[目前狀態](CURRENT_STATUS.md)，確認當前階段、具體驗收項目及已確認的阻塞。新 `RESULTS/<task-id>/TASK.md` 沿用原工單格式，加入下列兩個必填欄位，並讓固定 INPUT 與 TASK 的交付範圍一致：

```markdown
- **預計交付**：本單交付的可驗收成果或結論、驗收證據。
- **Roadmap 對應**：現行 Roadmap 階段及具體驗收項目。本單直接完成的部分，或直接驗證／解除的已確認阻塞及其既有證據。
```

- **PASS**：本單預計交付直接完成當前階段的一部分，或直接驗證／解除該階段已確認的阻塞。負結果只要能以可驗收的證據回答該阻塞，也符合 PASS。
- **FAIL**：欄位缺漏或無法核對、局部測試與當前階段無直接關聯、只有資料完整度／測試數／CI 改善而缺階段交付、要靠下一張工單才推進、援引未確認的阻塞，或為讓工單過關而臨時改寫 Roadmap 階段。

發布前以 `python tools/governance.py --dispatch-draft <草稿 TASK.md>` 核對兩欄是否各出現一次、非空且位於首個二級標題前。若從 GitHub 手工發布且無法執行工具，發布者須在提交前逐項核對相同格式條件。程式輸出 `PUBLISHER_SEMANTIC_REVIEW_REQUIRED` 表示欄位格式通過，內容仍待發布者核對。

兩種發布路徑都由既有發布者在同一份草稿 TASK 記下判定依據，指出現行階段及具體驗收項目。若以驗證或解除阻塞為交付，須引用證實阻塞的前案，並說明本單如何直接驗證或解除它。內容 PASS 才可發布。FAIL 時停止發布原稿，先調整研究方向或補足本單交付，再按同一條件重查。本節只適用於後續新工單，沿用原 GitHub／Codex 生命週期。

主線策略工單另依 [Roadmap 主線派工與結案](../RESEARCH_ROADMAP.md#主線派工與結案) 核對。發布者須確認績效目標直接對應完整帳戶交付，並區分使用者授權的護欄與 C11 可自行變更的研究變數。單項機制屬主線中間證據，結案須交完整帳戶比較或可核的資料阻塞。既有終態工單保留當時口徑。

#### C1 歷史工單驗收

- **A · PASS**　G 減碼順序直接交付同帳戶、同總曝險的 2017–2025 候選比較與保留／淘汰判定。[工單](../RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/TASK.md)
- **B · PASS**　M 材料性直接驗證前案已確認的缺值與退出權益阻塞，並以匹配帳戶和壓力測試判定完整母體的 M 增量仍不可辨識。[工單](../RESULTS/us-c1-m-materiality-resolve-matched-batch-20261109/TASK.md)
- **C · FAIL**　以單筆 ODFL 補核為例，若 C1 新草稿只交覆蓋率從 75/79 升到 76/79，並將候選比較留給下一單，原稿不得發布。[工單](../RESULTS/us-2025-xli-odfl-sec-comparable-20261109/TASK.md)

## 接手與共享工作

首次受理者核本 repo HEAD、INPUT blob、STATE 與 TASK，再保存接受時的 INPUT SHA、實際執行緒、Writer 身份與時間。發布者的建議模型／effort、工具準備輸出或訊息送達都不是有效模型或原生工作證據。同一寫入範圍一位主要 Writer；共享回測面板和連續帳戶一位計算者。額外唯讀檢查需有清楚的交付範圍與回收驗證，不能改原任務權限。

實際開始後，在同 TASK 保存來源身份、假說、必要帳戶、完成條件、計算與核帳結果。普通 checkpoint 留同 TASK，無需為每個步驟新建任務。外部報告是待核輸入；主 Writer 須重查檔案、計算與來源，才能採納。

## 證據與停止

明確區分：發布、原生受理、實質計算、成果檔、測試、CI、研究結論與正式策略定版。任何一層 UNKNOWN 不能被後一層敘述填補。CI 若未跑記 `NOT_RUN`；資料查詢受阻記來源、時間、錯誤和受影響欄位，不把缺失填零。任務完成或中止時，STATE 和原 TASK 一起記最終狀態、Writer 是否停止及可核對的成果 SHA；未達目標保留負結果，不改名成成功。

## AI Routing、Agent 重用與原生回執（新工單必行）

[AI_RUNTIME_LEVELS](AI_RUNTIME_LEVELS.json) 是唯一工作等級／模型請求配置來源，L1–L5 按明示 `work_class` 分級、L4/L5 需具體理由，L6 Astra/xhigh 封印，必須逐 task/subtask/scope 由使用者明確批准；[SKILL_ROUTING_POLICY](SKILL_ROUTING_POLICY.json) 只選程序，不得改模型等級。主 Agent 的已接受配置不因子任務升級。無 work_class 或衝突時先補分類／FAIL CLOSED。已受理工單沿當時配置快照續行，不由新 JSON 熱切換。

1. 先讀當前 TASK、已完成證據及手上可用 Agent（主 Agent、既有子 Agent／原 Codex thread），用一份小表決定哪些可複用，無須為單步工作建立新任務或 Agent。切工先查依賴、共享讀檔及相同寫入範圍，同 scope 只允許一名 Writer／帳務計算者；同級小工作合包。
2. **重用優先**：查 Agent 的真實 ID、宿主 idle/completed、前工作已保存、上下文與 repo read/write scope、原接受的完整 requested_configuration（profile/model/reasoning）及 mapping snapshot。全部相容者先用宿主 `followup_task` 重用；只有真無適任者、配置不能調整、並行工作或隔離必要時才允許 `spawn_agent`。單憑「同 L 等級」或 profile 名稱，不視為相容。跨 003/004 不自動共享 Writer／權限。
3. 新 spawn 前同 TASK 記 `reuse_decision`（列已核 Agent、狀態與相容結果）、`spawn_reason`、task/subtask、工作範圍、完整 requested 配置及成本／重讀考量。宿主 Agent 清單不可查、狀態 UNKNOWN 或配置無法證明時標 `BLOCKED_NATIVE` 或交人工查證，**不得盲目 spawn**。不強制單等級只有一個 Agent；真正獨立工作可以並行。
4. `followup_task`／`spawn_agent` 必須是宿主真實可用工具，由主 Agent 提供原生 tool、完整 arguments、實際 ID、receipt、thread／時間及完成事件的證據。文件發布、packet、Git commit、CI PASS、建議模型、同名 Agent 均不代表已受理、執行或觀測到模型。沒有原生工具則記 `BLOCKED_NATIVE`，不可假稱工作已下派。
5. 原生完成事件與內容驗證分開：回收者核 sender、task/subtask、完成內容、保存位置、測試及採納／拒絕理由。重複事件不得當作新工作成果；失敗及 UNKNOWN 不改 ID 繞過重試限制。request／observed model 和 tokens 只依實際回執填寫，否則 UNKNOWN。
6. 004 目前 **routing 政策已定義，automatic_routing_enabled 仍為 false**，因宿主 adapter 尚未完成原生驗收。此旗標不免除新工單的分類、重用決策與回執責任，也不能宣稱自動派工已部署。舊工單已接受的配置和真實狀態保持不變。

**職責／討論集中**：004 主 Agent/Codex 負責執行與證據；跨專案的重大取捨與新權限由 AI 選股本主對話集中討論及派工。無付款、帳號、密鑰、權限、服務或 LIVE 的隱含授權，不沿用 003 的原生 receipt 或任務身分。

## 故障與最小恢復

原生接受／回執未確定時，先用相同 task／thread 唯讀核對，不能重派一個同級 Agent 來「修」不確定性。真正停止後新工單須另立身份，保存前案 BLOCKED／STOPPED 歷史；已跑中的原生工單不因治理文件修改被重置。先修能獨立交付的差異；有實質權限／合法來源阻擋則帶證據回主對話，不能無限輪詢或重送。

## 研究資料 Gate 與 003 經驗的落地

證據強度由 [PROJECT_DATA_TRUST_POLICY](../DATA/PROJECT_DATA_TRUST_POLICY.md) 定義：探索可用合法且具明確缺口的代理資料、Freeze 才驗受影響的正式來源／成本與帳務，實盤另驗券商。若 2017–2025 全市場名單、退市、股息或 QQQ/SPY 收盤口徑仍有缺口，**只阻擋依賴該缺口的正式淨績效／定版宣稱**；合法的來源搜尋、可重現代理基準與獨立研究繼續。不能用 UNKNOWN=0、今天成分回填、無授權數據或誤標正式口徑。

採用 003 的工作方法而非其數據：先證材料性（曝險、NAV、回撤／選優是否翻轉），再決定補哪一筆原件；先做少量單機制，必要時才做交互；現金／買力／成交及成本交叉歸因。CI 沒跑記 NOT_RUN，與科學證據分開；正式採納及 LIVE 仍依真正證據驗收。004 不讀 003 或 002 的原策略、行情、公司行動、交易成本、資料 manifest、已跑績效作正式研究輸入。

此節不建立新 task、額外批准人、全域資料准入鎖或新 Agent；已受理工單按原 TASK/INPUT、原生回執與配置繼續。只有重大新權限／金錢／正式採納才交本主對話。
