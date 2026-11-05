# 004_AI_Stock_US repo plan

版本：2026-11-05；狀態：文件骨架已建立，研究入口與來源待驗收。工作目錄：`C:\Users\User\Desktop\OPEN_AI\AI 選股_US`。遠端：`WCDAI-0319/004_AI_Stock_US`，初期保持 private；不把私人持倉或帳號公開。

## 1. 承接 003 的職責，不複製它的身分

003 的 `CENTRAL/SPEC.md` 與 `ROADMAP.md` 定目標及次序；`WORKSPACE_POLICY.md` 定寫入、Git 和證據保存；`DISPATCH_CONTRACT.md` 將固定 INPUT、STATE、唯一 TASK、原 Writer 受理及完成分開；`MODEL/LATEST_MODEL.md` 管 Controller／Planner／共同帳務及版本；`DATA` 管來源、PIT 與 manifest；`RESULTS/<task-id>` 保存報告、驗收及負結果。004 沿這套單一權責分工，任務 ID、工作者、計算結果與授權全從零建立。003 和台股資料一律唯讀參考。

已建目錄與預定的下一個交付：

| 路徑 | 唯一職責 | 第一個可驗交付 |
|---|---|---|
| `CENTRAL/` | SPEC、CURRENT_STATUS、ROADMAP、OPEN_PROBLEMS、WORKSPACE_POLICY；正式派工啟用時才有固定 INPUT／STATE | 目標、資料邊界、2026 封存規則 |
| `MODEL/` | 核心＋衛星架構、候選規則、版本身份及最後 FREEZE | 可重現的規則版本，不覆寫舊版 |
| `DATA/` | 資料目錄、來源／授權／hash manifest、可得時間、交易日曆、公司行動與 FX 說明 | 2017–2025 與 2026 各自的不可混用清單 |
| `CODE/` | 資料驗收、訊號、Controller、Planner、共同帳務與回測入口 | 合成資料上逐日、盤前、無未來資料的完整帳戶 |
| `RESULTS/` | 每個任務唯一 TASK、REPORT、KPI、逐日帳、驗證和反例；RESEARCH_INDEX 只導航 | 第一輪基準報告 |
| `tests/` | 時序、現金、公司行動、版本身份、封存隔離與帳務核對 | 缺／錯資料時明確拒絕 |
| `HISTORY/` | 必要冷封存索引 | 只在實際需要時建立，不複製每輪報告 |
| `DATA/local/` | Git 忽略的原始資料、私人帳戶、快取、輸出及憑證指標 | 本機與 Git 邊界檢查 |

`SKILLS/`、`tools/` 已有目錄與說明；具體技能與工具尚未建立。004 的路由與執行環境設定檔已建立，但明示 `NOT_CONFIGURED`／`NOT_MEASURED`，不冒用 003 設定。現有 kickoff 的 [INPUT](CENTRAL/CODEX_INPUT.md) 與 [STATE](CENTRAL/CODEX_JOB_STATE.md) 已由另一工作流發布，目前 `PUBLISHED_NOT_ADMITTED`、無原生執行回執。受理、原生執行、檔案保存、測試、CI、研究驗收逐層記錄；回執或 `done` 不等於回測或策略驗收。

## 2. 美股必須重新定義的介面

- 美東交易日與決策時點；訊號只用前一已完成 session 及當時已公布資料。報告同時標美東時間與台灣時間。
- 基礎帳本以 USD 計價；若要用 TWD 比較，另加帶來源與時間戳的匯率及換匯成本，不混入 USD alpha。
- 研究成交、券商買力、T+1 交割、股息現金／預扣稅、分割、合併、ETF 配息、退市與 IPO 可投資日分帳；不把前一日賣款未確認入帳就花掉。
- 訊號用有來源的 corporate-action-adjusted series；實際成交、持倉與市值用 raw 價格及真實股數／現金事件，避免雙重計股利。
- 一套共同帳務與成本引擎跑所有候選與基準；明列佣金、價差、滑價、基金內費用、股息稅與 FX 情境，避免成本重複。
- 研究帳戶與目前券商持倉完全分離。截圖只供主題及部位辨識，不當成歷史資料或當日可交易價；不存帳號。

## 3. 研究資料身分與 2026 隔離

先建立不可變 `DATA/RESEARCH_MANIFEST`：來源、取得日、授權、日期範圍、代碼、欄位、調價語義、公告／可得時點、檔案 hash。交易日曆、成分股與退市資料都需 PIT。缺失維持 `UNKNOWN`；來源未達標就阻斷該指標或候選，不能零填或現值回填。

另建 `DATA/SEALED_2026_MANIFEST`，列出 2026 檔案 hash、截止與誰已看過什麼。研究程式在定版前不得載入、查詢、統計或可視化 2026 報酬；CI 也只跑合成資料及 2017–2025。策略身份鎖定後，一次性解封和評價，保留原封存檔、規則 SHA、輸出 hash、失敗結果及精確截止日。已有 2026 截圖／公開資訊接觸，報告必須揭露，不能稱盲測。

## 4. Repo 建置順序與完成條件

1. 將本 plan／roadmap、README、`.gitignore` 置於指定本地 repo 並核對遠端 private 與 HEAD。此步不代表策略已完成。
2. 實作資料 manifest、PIT 校驗與 2026 封存 guard；用合成的洩漏案例證明 guard 會拒絕。
3. 實作共同帳務、交易成本、基準與獨立逐日核帳，再接任何選股規則。
4. 建立長線核心＋衛星基線與波動時短線機制，逐項做消融；以歷史淨複利、成本及逐年損益判讀。
5. 完成穩健性與反過擬合檢查後鎖定 `MODEL/FREEZE`，再啟動 2026 單次驗證；未達也保存原結果，不回頭改規則冒充首次驗證。

每一階段只在原 TASK 記工作範圍、輸入 hash、候選、實際帳戶、核對與採否；新版策略另存版本，負結果不刪。若來源／授權缺口阻止特定工作，記精確阻塞，其餘獨立部分可續。
