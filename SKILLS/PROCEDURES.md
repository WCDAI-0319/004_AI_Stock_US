# 004 工作程序

這些程序由 Writer 按 `CENTRAL/SKILL_ROUTING_POLICY.json` 的工作類別選用；尚非宿主已註冊的自動技能，程序本身不啟動 agent。新工單的復用／原生證據規則由 `CENTRAL/DISPATCH_CONTRACT.md` 管轄。

## 任務與規劃
讀固定 INPUT／STATE／同 TASK，核 task ID、blob、Writer 與範圍；記假說、來源、交付、依賴及預期驗證。遇既有未受理或 UNKNOWN 時保留原身份，不另派新單。先將可獨立驗收的工作合包、列讀寫範圍與依賴，避免重複讀檔及多 Writer。

## AI Routing 與執行

1. 任務按 L1–L6 明示分類；資料搜集／會計整合通常依實際責任選 L2／L3，複雜除錯或新設計選 L4／L5 並寫原因，L6 另需使用者明確授權。主 Agent 已接受配置不因子工作熱切換。
2. 先讀現有 Agent 的身份與宿主狀態。只在 idle/completed、前成果已保存、上下文／權限與完整 profile/model/reasoning 相容時復用；可用者 `followup_task`，無合適者才 `spawn_agent`。跨專案 Agent 不共享 Writer 權限。
3. 先以 `python tools/routing_guard.py <agent_inventory.json>` 做唯讀 preflight（此檔留本機 ignored DATA/local，不提交敏感上下文）；只有 `FOLLOWUP` 可指向合格既有 Agent；`SPAWN_ELIGIBLE_NOT_EXECUTED` 還需真實宿主工具與回執，`BLOCKED_NATIVE` 不得新建。該 preflight 是執行檢查，不會自行啟動 Agent。
4. 在同 TASK 記 `reuse_decision`、`spawn_reason`（新建才需）、`requested_configuration`、`agent_id`、`native_receipt`、`observed_configuration`（無證據 UNKNOWN），有原生完成事件後才回收採納。
5. 宿主工具不可用或狀態未知時記 `BLOCKED_NATIVE`；不能以文件、packet 或推薦等級聲稱已外派。004 沒有通過自動派工宿主驗證，`automatic_routing_enabled=false` 不得改成 true 冒充已部署。

## 資料
記供應者、授權、取得時間、可得日期、上市資格、退市、價格語義與 hash。原始資料留 `DATA/local`；2017–2025 研究 manifest 與 2026 封存資料分離。缺失維持 UNKNOWN；不以現時成分或調整後資料回填不可知的過去。

## 研究
探索研究先依 [PROJECT_DATA_TRUST_POLICY](../DATA/PROJECT_DATA_TRUST_POLICY.md) 標記 proxy／UNKNOWN／成本情境，先完成合法可解的比較；對研究候選計算曝險及缺口材料性，只有正式 Freeze／淨績效才要求相應完整驗收。對無關缺口不得全域停止，禁止用 003 台股資料或 002 GIM 代替美股來源。
先固定對照、資料、成本、單一機制與判斷方式；策略及基準用共同連續帳戶。報告全期與逐年、回撤、換手、容量、現金和失敗候選。不得用 2026 結果選參。

## 驗證與交付
先執行 `python -m unittest discover -s tests -v` 及 `python tools/governance.py`；再依工作內容核資料、帳務、來源與結果。保存檢查指令、日期、exit code、版本和成果 SHA；CI 未執行明記 NOT_RUN。計算成功不代表實盤可成交或投資績效可重現。

## 保存
每任務只維護一份 TASK 和原 REPORT；版本與結果不可覆寫。清理先確認來源、所有權與可復原性；Git 追蹤內容保留歷史，唯一原始資料或密鑰不依賴 Git。2026 原始檔封存前後依封存政策留存身分和訪問紀錄。
