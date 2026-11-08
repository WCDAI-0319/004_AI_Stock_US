# 2020 XLI 原始 SIP 日線驗收

**SOURCE_LIMITED。** 2026/11/08 以本機 Edge 開啟 QuantConnect 終端，轉到 Algorithm Lab，頁面顯示未登入或登入已過期。QuantConnect 免費雲端可在平台內研究，條款第 2.6 節禁止匯出原始資料，涵蓋可還原原值的轉換及驗證用途。唯一替代實測 Alpaca，在同一歷史窗口回 HTTP 401。本輪准入的新增 SIP 原始日線是 **0 筆**，兩檔試驗未通過，69 檔正式覆蓋仍為 UNKNOWN。 [宿主與 HTTP 回執](SOURCES.json) · [QuantConnect Lab](https://www.quantconnect.com/lab/) · [免費方案](https://www.quantconnect.com/docs/v2/cloud-platform/organizations/tier-features) · [條款第 2.6 節](https://www.quantconnect.com/terms/)

## 權限與行情口徑

- **QuantConnect／AlgoSeek**。官方文件列 SIP 綜合股價從 1998 年 1 月開始，包含退市股，免費帳戶可在雲端用分鐘至日線。這是文件涵蓋期間，當前宿主實際可讀日期為 0。本機帳戶資料權限、雲端執行版本、歷史 SID 和實際 OHLCV 均為 UNKNOWN。登入可解決雲端工作區的存取問題，免費雲端資料仍受 2026/10/08 版條款限制。付費 LEAN 下載和機構專約屬其他權限。 [AlgoSeek 資料集](https://www.quantconnect.com/data/algoseek-us-equities) · [資料授權](https://www.quantconnect.com/docs/v2/cloud-platform/datasets/licensing) · [Raw 與日線歷史](https://www.quantconnect.com/docs/v2/research-environment/datasets/us-equity) · [歷史證券 ID](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/security-identifiers)
- **Alpaca Basic**。官方列歷史從 2016 年開始。FAQ 說合格帳戶查詢截止早於 15 分鐘時可用 SIP，Paper Only 文件另有 IEX 限定，需核帳戶的實際權限。以官方日線端點查 `RTN,IR`、`feed=sip`、`adjustment=raw`、`asof=2020-01-29`，日期固定 2019/12/31 至 2020/01/29（ET），實得 HTTP 401。無可用已授權 API 組合。對這兩檔的最長實測可取期間仍為 0，退市映射與本機留存權待驗。401 證明該請求欠缺授權，該服務的免費帳戶覆蓋仍未判定。 [方案與年代](https://docs.alpaca.markets/us/docs/about-market-data-api) · [SIP FAQ](https://docs.alpaca.markets/us/docs/market-data-faq) · [Paper Only](https://docs.alpaca.markets/us/docs/paper-trading) · [日線規格](https://docs.alpaca.markets/us/reference/stockbars)

## 兩檔與固定母體

重新以 SHA-256 和位元組數驗過本機 20 份前案 CTA 原檔，全部符合前案 manifest。沿用原披露母體、當時身分與原 M 財報輸入。

| 歷史證券 | 當時 NYSE 普通股 CIK | 前案 CTA 綜合 HLCV | CTA 綜合 Open | 本輪 SIP 原始日線實得 |
|---|---|---:|---:|---:|
| Raytheon Company（RTN） | 0001047122 | 20/20 | 0/20 | 0/20 |
| Ingersoll-Rand plc（舊 IR） | 0001466258 | 20/20 | 0/20 | 0/20 |

前案兩檔各有 20 日 NYSE 場地內 OHLCV。CTA 綜合摘要在兩檔的 20 日都出現同日不同版次值，原始 SIP 尚無可對照數值，因此欄位差、可用的綜合 Open、時段及修訂歸因保持 UNKNOWN。混合價量＋財報覆蓋仍引用前案 **63/69**。同一來源的原始行情加財報須另驗 **56/69**，本輪在兩檔前置關卡停止。 [CTA 統計與檔案雜湊](../us-2020-xli-missing-ohlcv-exits-20261108/CTA_AUDIT.json) · [CTA 規格](https://www.ctaplan.com/publicdocs/ctaplan/notifications/trader-update/CTS_BINARY_OUTPUT_SPECIFICATION.pdf)

RTN 於 2020/04/03 每股換 2.3348 股 RTX，碎股付現。舊 IR 分拆後原股續為 TT，合格股東另獲約每股 0.8824 股新 IR。實際富邦到帳日、碎股現金、費用與可交易時間維持 `RIGHTS_UNKNOWN`。 [RTN 申報](https://www.sec.gov/Archives/edgar/data/1047122/000119312520097237/d827106d8k.htm) · [舊 IR 申報](https://www.sec.gov/Archives/edgar/data/1466258/000146625822000031/tt-20211231.htm) · [前案公司行動](../us-2020-xli-missing-ohlcv-exits-20261108/REPORT.md)

**唯一下一步由 C_AIStock_11 負責。** 有明確允許本機研究的零費用 Alpaca 歷史 SIP 權限時，對同一兩檔、同一 20 日窗口做一次有授權的 API 查核，先驗 RTN／舊 IR 身分與原始日線，再決定是否擴到 69 檔。此輪成本 NT$0。2026 維持封存。 [驗收設計](DESIGN.md) · [來源與限制](SOURCES.json)
