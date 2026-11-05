# 004 治理地圖

本檔列 004 的治理責任與實際入口。003 只用來核對是否漏了職責；004 的內容、任務身份及執行權限均由本 repo 決定，不保存 003 原文副本。

| 責任 | 004 入口 | 目前狀態 |
|---|---|---|
| Agent 讀檔與寫入界線 | [AGENTS](../AGENTS.md) | 已生效於本 repo |
| 目標、範圍、決策點 | [SPEC](SPEC.md)、[ROADMAP](ROADMAP.md)、[OPEN_PROBLEMS](OPEN_PROBLEMS.md) | 規劃已定；階段 0 口徑仍待核 |
| 現況與證據層級 | [CURRENT_STATUS](CURRENT_STATUS.md)、[RESULTS](../RESULTS/RESEARCH_INDEX.md) | 004 kickoff 已發布，未原生受理；無研究績效 |
| 寫入、Git、敏感資料與保存 | [WORKSPACE_POLICY](WORKSPACE_POLICY.md) | 004 專屬規則 |
| 發布、受理、單一 Writer、回收 | [DISPATCH_CONTRACT](DISPATCH_CONTRACT.md)、[INPUT](CODEX_INPUT.md)、[STATE](CODEX_JOB_STATE.md)、同 task 的 TASK | 現有 kickoff 身份固定，未原生受理 |
| 模型與工作類別 | [AI_RUNTIME_LEVELS](AI_RUNTIME_LEVELS.json) | kickoff 建議配置已記錄；不自動派工，實際模型仍待宿主觀測 |
| 程序選擇 | [SKILL_ROUTING_POLICY](SKILL_ROUTING_POLICY.json)、[SKILLS](../SKILLS/PROCEDURES.md) | 004 人工工作程序已建立；非宿主註冊技能 |
| 執行環境版本 | [RUNTIME_VERSIONS](RUNTIME_VERSIONS.json) | 2026-11-05 本地已觀測，非依賴鎖或 CI 結果 |
| 資料授權、PIT、來源身份 | [DATA_CATALOG](../DATA/DATA_CATALOG.md)、[PROJECT_DATA_TRUST_POLICY](../DATA/PROJECT_DATA_TRUST_POLICY.md)、[SOURCE_MANIFEST](../DATA/SOURCE_MANIFEST.json) | 研究來源未驗收 |
| 2026 封存與解封 | [2026_SEAL_POLICY](../DATA/2026_SEAL_POLICY.md) | 政策已定；資料封存尚未完成 |
| 模型版本與研究結果 | [LATEST_MODEL](../MODEL/LATEST_MODEL.md)、[RESEARCH_INDEX](../RESULTS/RESEARCH_INDEX.md) | 無定版模型或回測 |
| 工具、檢查、CI | [tools](../tools/README.md)、[tests](../tests/README.md)、[.github](../.github/README.md) | 基本治理檢查與合成測試已建立；CI 執行狀態另核 |

這是文件與權責架構，不代表所有執行能力已建好。尤其 004 kickoff 的 `PUBLISHED_NOT_ADMITTED` 不可因本治理檔案更新而升格為 RUNNING。
