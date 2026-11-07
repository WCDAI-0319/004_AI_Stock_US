# Stooq 官方瀏覽器下載接手

本輪由原 004 Codex 對話受理 `us-stooq-browser-acquisition-20261107`，固定 INPUT blob 為 `5638799e3033c9103a9e8bcf2b97fae7d9bf28c3`。實際瀏覽器操作已到圖形驗證碼，待使用者本人完成後接續同一工單。

使用 `cua.listTabs` 核對 Edge，原 Stooq 分頁已關閉。用 `cua.createBrowserTab` 新開官方頁，分頁 ID `1761416987`，並以頁面實際提供的 U.S. → Daily → ASCII（598 MB）連結點選下載。網站顯示驗證碼輸入欄和 Approve 按鈕，工具觀測到目前焦點在輸入欄。已用 `markHandoff` 保留分頁，請使用者直接於該官網輸入並按 Approve。官網頁腳明示僅限個人使用、禁止商業使用。 [Stooq 官方頁](https://stooq.com/db/h/)

目前下載資料夾和本輪資料目錄尚無 Stooq ZIP 或未完成下載檔。尚無可記錄的原 ZIP 大小、SHA-256、CRC、檔案數、歷史價量列數、調整口徑或覆蓋率。未保存 CAPTCHA 圖片、答案、cookies 或任何網站憑證。

已查閱[前案免費來源報告](../us-stooq-bulk-free-20261107/REPORT.md) 與其本機回執。既有 HistoricalData.net 免費樣本只有 2022 下半年四檔 464 筆，IEX 只有單場地資料，其他整包來源仍有全期、費用或上游權利缺口。本輪沿用這些已核證據，未重跑前案 QQQ／SPY 基準。

目前為 `BLOCKED_USER_ACTION`，具體條件是 `CAPTCHA_USER_ACTION_REQUIRED`。原工單明定驗證碼由使用者本人輸入，這一步完成後沿原 Writer、INPUT 和對話繼續，無需另立派工。

接續先確認瀏覽器下載完成，保留原下載，複製進 `DATA/local/us-stooq-browser-acquisition-20261107/`，記錄原 ZIP hash、大小、來源及取得時間，驗 ZIP 格式與 CRC。按日期隔離 2016 暖機、2017–2025 研究範圍後核對股票、ETF、退市、改碼與權益樣本。若整包含 2026，原包隔離保存，研究只解析允許日期的價量。全市場覆蓋率仍須有可核的歷史分母與證券身分。
