# 原價與權益證據

先核原固定研究 Top10 與三基準的聯集，共 54 個代號。使用 Kibot 公開 guest 的日線歷史查詢，明確限定 2024–2025 並請求 `unadjusted=1`。回應保存本機、逐檔 SHA256 與交易日覆蓋重算，不把其價格與 Stooq 拼接。供應商說明 daily 忽略 `regularsession`，先前 SPY／QQQ 獨立抽核的八筆 close 皆有差異。本輪原價結果保留測試口徑，自動履約前置欄仍需確認原價的成交時點、場地及盤前批次適用性。 [官方 API 參數](https://www.kibot.com/api/history-request.html) · [guest 使用範圍](https://www.kibot.com/api/api-access.html) · [資料授權](https://www.kibot.com/license.html) · [前案獨立樣本](../us-free-ohlcv-proxy-and-universe-20261107/REPORT.md)

Kibot 文件明示 guest 無 adjustments 權限，因此以發行人可核證據補個別已知事件。SPY／QQQ 既有可核分配以 manifest 驗 hash。本案新增 SMH 2024、2025 的稅前分配及 2023 拆股日期，並沿前案 NVDA 拆股與 GE 分拆的發行人證據。 [資料清冊](../../DATA/SOURCE_MANIFEST.json) · [SMH 年度分配 2024](https://www.vaneck.com/us/en/vaneck-etfs-yearend-distributions-2024.pdf) · [SMH 年度分配 2025](https://www.vaneck.com/us/en/vaneck-etfs-yearend-dividend-distributions-2025.pdf) · [發行人事件](ISSUER_ACTION_SAMPLES.csv) · [Kibot adjustments 權限](https://www.kibot.com/free-historical-intraday-data.html)

發行人稅前分配與實收現金分列。原價測試有覆蓋也不代表完整股權事件，GE/GEV 分派尤其須獨立子股／零股與交割證據。股息現金、稅及股數未知保留，原 54 標的和本輪選入名單的原價／拆股／股息逐欄證據見 [帳務前置檢查](ACCOUNT_PREREQUISITES.csv)。缺資料的完整連續帳 USD 100,000 CAGR 為 UNKNOWN。僅選股代理以同口徑費率核算，2025Q4 跨年退出維持封存。
