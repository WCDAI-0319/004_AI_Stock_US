# 免費美股全市場資料與回測研究

task_id: us-free-universe-research-20261106
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
task_path: RESULTS/us-free-universe-research-20261106/TASK.md
report_path: RESULTS/us-free-universe-research-20261106/REPORT.md
recommended_main_work_class: L3
native_codex_started: false

使用者要求「全美股及 ETF、免費、2017–2026；派工後驗證通過直接下一步」。本任務由 C_AIStock_11 單一 Writer 執行，先核 HEAD、現行 INPUT、STATE 與 TASK，記實際受理回執，原任務 us-etf-data-admission-20261106 已 BLOCKED 且 Writer 已停止，不重寫其已受理 INPUT 和結果。

## 目標及執行
1. 讀 [已核來源線索](../RESULTS/us-etf-data-admission-20261106/FREE_DATA_RECON_20261106.md)、原任務報告、004 SPEC、研究路線及資料政策。這些線索不是准入。先使用免費正常可取資料，評估 Finnhub 月檔、Syncster 及其他合法免費源。以 NYSE、Nasdaq、NYSE American 等美國交易所歷史上市股票與 ETF 為目標，包含已下市資產；說清排除、ADR、基金等標的類型，不能聲稱未驗證的 all 覆蓋。2016 暖機、2017–2025 研究，2026 到最新已完成交易日只封存，策略及評價凍結後才評價。
2. 價量先驗 2025-09-18、19、22、23 QQQ/SPY 與獨立可核日線：開高低收、成交量與美東時區，調查分鐘線與官方收盤／拍賣差異，勿將分鐘末價假定官方收盤；列具體可複現差異、原始/拆股/配息調整語義。分析來源使用與儲存條款；權利不明標明並找可用替代，不憑猜測認證。
3. 分年核對上市、下市、代碼變更、歷史交易日與覆蓋率；補獨立股利／拆股及可得時間，釐清 QQQ 2020-09-21 漏息與 SPY 2021-12-17 差異，來源分級。逐筆/逐類量化缺漏及影響；區分官方行情和研究代理，完整財務 PIT 與資料不可得不得虛構。
4. 在權限與事實允許的已驗範圍，資料寫入本機 Git 忽略區，記來源、時間、hash、欄位、覆蓋、使用權及限制，不將供應商原始資料入 Git。驗通先取得 QQQ/SPY 基準，按富邦公開牌告成本與 100,000 美元運算，清楚標出適用費率、滑價、稅與配息入帳未知；再接全市場策略研究。2017–2025 連續帳戶，2026 按封存政策處理。
5. 能獨立驗證的部分先完成；資料不足不能產可信正式績效時，報告可用區間、缺什麼、影響、可操作替代並停在真正阻礙，不把費用未知設為零、不把初步比較標記為驗收。基本工程選擇自行決定，不要就普通選項等 GO；通過即自動進下一階段，到交付初版結果或實質阻礙為止。禁止付款、註冊替用戶創帳戶、外傳憑證或真實下單。

輸出 us-free-universe-research-20261106 任務報告、逐項證據及實際測試結果，區分發布、受理、執行與 CI。依 repo 政策提交；不得改 003。
