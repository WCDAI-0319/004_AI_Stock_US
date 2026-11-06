# 工具

`python tools/governance.py` 檢查研究 manifest 宣告的日期範圍、現行 TASK 與 STATE 的身份、已發布 INPUT 的 Git blob。

`python tools/check_etf_slice.py <normalized-bars.csv> <verified-sessions.txt>` 核對 QQQ／SPY 兩檔日線的日期、欄位、唯一性、OHLCV 範圍及 session 覆蓋，回傳正規化檔 SHA-256。session 檔每行一個已獨立核對的美東日期。來源權利、原始檔 SHA、價量語義和公司行動須另外核對，通過結構檢查後才能完成資料准入。

`python tools/routing_guard.py <agent_inventory.json>` 會依 004 的 L1–L6 設定與可核對的既有 Agent 清單輸出 FOLLOWUP／SPAWN_ELIGIBLE_NOT_EXECUTED／BLOCKED_NATIVE，回傳碼 2 表示保守拒絕。輸入需含 `work_class`、`inventory_verified`、`existing_agents`（agent_id/project/status/previous_result_saved/context_compatible/scope_compatible/requested_configuration）及新建時的 `spawn_reason`；不接受只有等級標籤的 Agent。這只是一個唯讀前置判斷，沒有宿主原生 agent 執行能力。測試：`python -m unittest discover -s tests -v`。
