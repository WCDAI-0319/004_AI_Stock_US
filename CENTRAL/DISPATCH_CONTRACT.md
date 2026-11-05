# 004 任務發布與執行規範

## 發布

任務發布前定唯一 `task_id`、可讀／可寫範圍、目標、驗收、資料限制、主要 Writer 與輸出位置。發布物為 `CODEX_INPUT.md`、初始 `CODEX_JOB_STATE.md` 和 `RESULTS/<task-id>/TASK.md`；三者使用同一身份。已發布 INPUT 保持固定，後來的要求先核原任務狀態，不能原地把新目標寫成原授權。只有前任務真實停止或明確取消，才能發布相衝突的新任務。

目前 `us-strategy-kickoff-20261105` 的真實狀態以現行 STATE 和同 TASK 為準；本文件修訂不改其發布、受理或完成欄位。沒有宿主回執便不能把 `PUBLISHED_NOT_ADMITTED` 升為 RUNNING。

## 接手與共享工作

首次受理者核本 repo HEAD、INPUT blob、STATE 與 TASK，再保存接受時的 INPUT SHA、實際執行緒、Writer 身份與時間。發布者的建議模型／effort、工具準備輸出或訊息送達都不是有效模型或原生工作證據。同一寫入範圍一位主要 Writer；共享回測面板和連續帳戶一位計算者。額外唯讀檢查需有清楚的交付範圍與回收驗證，不能改原任務權限。

實際開始後，在同 TASK 保存來源身份、假說、必要帳戶、完成條件、計算與核帳結果。普通 checkpoint 留同 TASK，無需為每個步驟新建任務。外部報告是待核輸入；主 Writer 須重查檔案、計算與來源，才能採納。

## 證據與停止

明確區分：發布、原生受理、實質計算、成果檔、測試、CI、研究結論與正式策略定版。任何一層 UNKNOWN 不能被後一層敘述填補。CI 若未跑記 `NOT_RUN`；資料查詢受阻記來源、時間、錯誤和受影響欄位，不把缺失填零。任務完成或中止時，STATE 和原 TASK 一起記最終狀態、Writer 是否停止及可核對的成果 SHA；未達目標保留負結果，不改名成成功。

004 的 kickoff 建議配置見 [AI_RUNTIME_LEVELS](AI_RUNTIME_LEVELS.json)；工作程序的人工選擇見 [SKILL_ROUTING_POLICY](SKILL_ROUTING_POLICY.json)。兩者都不自動派工。任務文件中的建議配置不能取代宿主實際觀測；不得從其他專案的配置或 receipt 推導本案授權。
