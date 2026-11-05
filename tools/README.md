# 工具

`python tools/governance.py` 檢查研究 manifest 宣告的日期範圍、現行 TASK 與 STATE 的身份、已發布 INPUT 的 Git blob。

`python tools/check_etf_slice.py <normalized-bars.csv> <verified-sessions.txt>` 核對 QQQ／SPY 兩檔日線的日期、欄位、唯一性、OHLCV 範圍及 session 覆蓋，回傳正規化檔 SHA-256。session 檔每行一個已獨立核對的美東日期。來源權利、原始檔 SHA、價量語義和公司行動須另外核對，通過結構檢查後才能完成資料准入。
