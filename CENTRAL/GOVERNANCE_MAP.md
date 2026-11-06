# 004 治理地圖

本檔列 004 的治理責任與實際入口。003 用來對照必要治理能力；004 本 repo 自行持有對應規則，絕不沿用 003 任務身份、Writer 或權限。2026-11-07 補足 L1–L6 分類、reuse-first 與回執契約，但宿主自動派工仍未驗證。

| 責任 | 004 入口 | 目前狀態 |
|---|---|---|
| Agent 讀檔與寫入界線 | [AGENTS](../AGENTS.md) | 已生效於本 repo |
| 目標、範圍、決策點 | [SPEC](SPEC.md)、[ROADMAP](ROADMAP.md)、[OPEN_PROBLEMS](OPEN_PROBLEMS.md) | 規劃已定；階段 0 口徑仍待核 |
| 現況與證據層級 | [CURRENT_STATUS](CURRENT_STATUS.md)、[RESULTS](../RESULTS/RESEARCH_INDEX.md) | 以現行 STATE 為準；資料取得工單已原生受理，研究績效仍未知 |
| 寫入、Git、敏感資料與保存 | [WORKSPACE_POLICY](WORKSPACE_POLICY.md) | 004 專屬規則 |
| 發布、受理、單一 Writer、回收 | [DISPATCH_CONTRACT](DISPATCH_CONTRACT.md)、[INPUT](CODEX_INPUT.md)、[STATE](CODEX_JOB_STATE.md)、同 task 的 TASK | 新工單執行前核原生受理與同範圍 Writer，reuse/spawn 決策須留證 |
| 模型與工作類別 | [AI_RUNTIME_LEVELS](AI_RUNTIME_LEVELS.json) | L1–L6 規則已補；既有接受快照不熱切換；宿主自動 routing 仍未驗 |
| 程序選擇／重用 | [SKILL_ROUTING_POLICY](SKILL_ROUTING_POLICY.json)、[SKILLS](../SKILLS/PROCEDURES.md) | 明示類別、重用優先、spawn 留證；仍非自動註冊技能 |
| 執行環境版本 | [RUNTIME_VERSIONS](RUNTIME_VERSIONS.json) | 2026-11-05 本地已觀測，非依賴鎖或 CI 結果 |
| 資料授權、PIT、來源身份及三級驗收 | [DATA_CATALOG](../DATA/DATA_CATALOG.md)、[PROJECT_DATA_TRUST_POLICY](../DATA/PROJECT_DATA_TRUST_POLICY.md)、[SOURCE_MANIFEST](../DATA/SOURCE_MANIFEST.json) | 探索允許具名代理與缺口；定版檢驗材料性；LIVE 獨立驗，來源正式准入依證據 |
| 2026 封存與解封 | [2026_SEAL_POLICY](../DATA/2026_SEAL_POLICY.md) | 政策已定；資料封存尚未完成 |
| 模型版本與研究結果 | [LATEST_MODEL](../MODEL/LATEST_MODEL.md)、[RESEARCH_INDEX](../RESULTS/RESEARCH_INDEX.md) | 無定版模型或回測 |
| 工具、檢查、CI | [tools](../tools/README.md)、[routing_guard](../tools/routing_guard.py)、[tests](../tests/README.md)、[.github](../.github/README.md) | 新增唯讀 reuse/spawn 前置判斷及合成回歸；原生宿主自動啟動尚未接線；CI 另核 |

這是責任與規則映射，不是宿主的執行證據。沒有 native agent 清單、followup/spawn 與 completion 回執前，不能宣稱 Agent 重用效果已通過驗收。現行 INPUT/STATE/TASK 的原生受理與進度不因本次治理修訂更動。
