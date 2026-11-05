# 004_AI_Stock_US

美股核心＋衛星策略研究專案。現已建立與 003 同職責的目錄與工作文件骨架；尚無研究程式、定版策略、回測績效、2026 效益驗證或券商下單功能。

研究主目標：在因果資料、相同帳務與明示成本下，最大化 2017–2025 單一連續帳戶的淨複利。策略定版並鎖定程式、參數、資料與評價規則後，才對 2026 進行一次獨立效益驗證。2026 已有持倉資訊與公開市場資訊，驗證須標示「已部分曝光」，不可宣稱完全未見樣本。

參考 [003_AI_Stock](https://github.com/WCDAI-0319/003_AI_Stock) 的文件職責與研究紀律；本專案的任務、Writer、資料、帳務、狀態與版本獨立建立，不沿用台股結果或回執。任何持倉截圖、券商帳號、原始帳戶、API 金鑰與未授權資料均不入 Git。

## 專案入口

| 目錄 | 責任 |
|---|---|
| [CENTRAL](CENTRAL/CURRENT_STATUS.md) | 現況、目標、路線、工作政策、派工狀態 |
| [MODEL](MODEL/LATEST_MODEL.md) | 策略架構、介面與版本身份 |
| [DATA](DATA/DATA_CATALOG.md) | 來源、PIT、manifest 和本機資料邊界 |
| [CODE](CODE/README.md) | 日後的唯一研究執行入口與工作副本 |
| [RESULTS](RESULTS/RESEARCH_INDEX.md) | 每個研究任務的報告與證據索引 |
| [SKILLS](SKILLS/README.md) | 人工工作程序；尚未註冊自動技能 |
| [tests](tests/README.md) | 合成治理測試；帳務檢查尚未建立 |
| [tools](tools/README.md) | 治理檢查工具；不派工 |
| [HISTORY](HISTORY/README.md) | 必要冷封存；目前沒有歷史成果 |
| [.github](.github/README.md) | 合成治理 CI workflow；結果須另查 |

先讀 `AGENTS.md` → `CENTRAL/CURRENT_STATUS.md` → `CENTRAL/SPEC.md` → `CENTRAL/ROADMAP.md`。具體建置順序見 [repo plan](REPO_PLAN.md)，研究順序見 [roadmap](RESEARCH_ROADMAP.md)。

004 的完整治理入口與目前缺口見 [治理地圖](CENTRAL/GOVERNANCE_MAP.md)。
