# 2020 XLI 八檔缺價與退出權益

**PARTIAL_SOURCE_LIMITED。** NYSE 公開的 CTA 日終檔已補到八檔在固定視窗的歷史高、低、最後價及成交量，也提供各檔的 NYSE 場地內原始 OHLCV。合併行情缺全市場開盤欄位。八檔與前案合併做截面診斷時，價量＋可比財報覆蓋由 **55/69 提升至 63/69（91.30%）**。原 M 首選仍為 **URI**。全池正式 OHLCV 關卡未通過。 [逐檔查核與原檔雜湊](CTA_AUDIT.json) · [前案排名](../us-m-historical-universe-quality-migration-20261108/RANKINGS.json)

## 價量與決策時間

視窗為 2019/12/31 至 2020/01/29 共 20 個已完成交易日，排除 01/01 及 01/20，盤前截止日 2020/01/30 本身不進訊號。NYSE 官網提供 CTA 歷史日檔的匿名下載。本輪取得 20 份，共 494,139,522 bytes。原檔在本機用於受限稽核，Git 只存來源網址、檔案雜湊、版次時間及布林結果。CTA 即時非展示費用規則與公開歷史檔分開處理，重發布和即時行情權利未驗。 [NYSE 日曆](https://ir.theice.com/press/news-details/2018/NYSE-Group-Announces-2019-2020-and-2021-Holiday-and-Early-Closings-Calendar/default.aspx) · [CTA 下載](https://www.ctaplan.com/files) · [CTA 2020 規格](https://www.ctaplan.com/publicdocs/ctaplan/notifications/trader-update/CTS_BINARY_OUTPUT_SPECIFICATION.pdf) · [CTA 非展示政策](https://www.ctaplan.com/publicdocs/ctaplan/Policy_CTA_Non_Display_with_FAQ.pdf)

同日原檔有多版摘要。綜合版只取 Equity、當時代號及 NYSE 主掛牌，且排除前日最後價代用。以同日最晚版的最後價、高、低、成交量做篩選，以第一版驗算敏感度。兩版的成交量可能不同，皆為交易所日終摘要，時間範圍不能視作純 09:30–16:00 逐筆成交。NYSE PartEOD 有該場地的五個欄位，獨立保存場地身份。原始 CTA 綜合欄位中缺 Open，並無拿 NYSE 場地開盤湊成一根全市場 K 棒。歷史申報／開盤目錄連到 CIK，CTA 逐日摘要本身沒有 CUSIP 或 CIK。 [來源與身分](SOURCES.json)

| 2020 當時代號 | 當時 CIK | CTA 綜合 HLCV | NYSE 場地 OHLCV | 綜合兩門檻 | 原 M 財報狀態 |
|---|---|---:|---:|---|---|
| RTN | 0001047122 | 20/20 | 20/20 | 通過 | 正 FCF |
| UTX | 0000101829 | 20/20 | 20/20 | 通過 | 正 FCF |
| ARNC | 0000004281 | 20/20 | 20/20 | 通過 | 非正 FCF |
| FBHS | 0001519751 | 20/20 | 20/20 | 通過 | 正 FCF |
| IR | 0001466258 | 20/20 | 20/20 | 通過 | 正 FCF |
| INFO | 0001598014 | 20/20 | 20/20 | 通過 | 正 FCF |
| NLSN | 0001492633 | 20/20 | 20/20 | 通過 | 正 FCF |
| KSU | 0000054480 | 20/20 | 20/20 | 通過 | 正 FCF |

兩門檻為最後一日最後價至少 USD 5，以及 20 日平均「每日最後價 × 成交股數」至少 USD 1,000 萬。後者為原規則的成交額估算。ARNC 加入可觀測覆蓋，但因非正 FCF 不進 M 排名。其餘七檔依原分數重排，URI 仍居首。前五由 URI／TDG／VRSK／FTV／ROL 變為 URI／TDG／VRSK／INFO／FTV，KSU 第七、UTX 第十三、RTN 第三十二。以第一版重算，所有八檔的價量門檻與 M 排序皆相同。63 筆含原 55 筆代理及本輪八筆 CTA，尚有六筆財報不可比。純 CTA 已查的八檔和前案其他證券的調整行情須分列，故 63/69 只適用混合診斷。

RTN 的 2020/01/29 原件含四次綜合摘要，最後版的 NYSE 場地 OHLCV 與綜合 HLCV 都通過一致性檢查。ChartExchange 的同日頁顯示相符的 NYSE 開盤、綜合最後價、低點與四捨五入高點，可作欄位抽查，但其成交量與 CTA 最後版相差 10,653 股（約 0.72%）。現行頁面的公司標籤與 Raytheon 不符，且該站未核證券 ID 和資料再用權，故未把它接入資料庫。 [CTA 當日原檔](https://ftp.nyse.com/cts_summary_files/CTA.Summary.EODSUM.20200129.csv) · [ChartExchange 抽查](https://chartexchange.com/symbol/nyse-rtn/historical/)

## 公司行動與現金權益

| 歷史代號 | 發行人證據所能核實的權益 | 文件 |
|---|---|---|
| ARNC | 2020/04/01 舊公司續為 HWM，每四股另配一股新 ARNC，零股以現金處理。新 ARNC 是另一 CIK，2023/08/18 被收購，每股 USD 30。 | [舊 ARNC 分拆](https://www.sec.gov/Archives/edgar/data/4281/000110465920043824/tm2015094d1_8k.htm) · [新 ARNC 收購](https://www.sec.gov/Archives/edgar/data/1790982/000114036123040367/brhc20057664_8k.htm) |
| RTN | 2020/04/03 開盤前停牌退出。每股換 2.3348 股 RTX，碎股付現。 | [RTN 8-K](https://www.sec.gov/Archives/edgar/data/1047122/000119312520097237/d827106d8k.htm) |
| UTX | 2020/04/03 先分拆，每股配 1 股 CARR 與 0.5 股 OTIS，碎股付現，原持股由同 CIK 公司以 RTX 延續。 | [UTX 8-K](https://www.sec.gov/Archives/edgar/data/101829/000114036120008397/nc10010681x2_8k.htm) |
| FBHS | 2022/12/14 分配，每股配一股 MBC，原母公司同 CIK 於 12/15 改 FBIN。 | [發行人完成公告](https://ir.fbin.com/news-releases/news-release-details/fortune-brands-completes-separation-masterbrand) · [10-K](https://www.sec.gov/Archives/edgar/data/1519751/000095017023005127/fbhs-20221231.htm) |
| IR | 2020/02/29 工業分拆併入 Gardner Denver，符合資格的舊 IR 股東每股取得約 0.8824 股新 IR，原股續為 TT。新 IR 屬不同 CIK。 | [舊 IR 8-K](https://www.sec.gov/Archives/edgar/data/1466258/000146625820000089/a8-kdiscontinuedoperat.htm) · [新 IR 8-K](https://www.sec.gov/Archives/edgar/data/1699150/000114036120004816/form8k.htm) |
| INFO | 2022/02/28 開盤前停止掛牌交易，每股換 0.2838 股 SPGI，碎股付現。 | [INFO 8-K](https://www.sec.gov/Archives/edgar/data/1598014/000119312522056012/d315930d8k.htm) |
| NLSN | 2022/10/11 完成收購，每股 USD 28，10/12 起停止 NYSE 交易。 | [NLSN 8-K 附件](https://www.sec.gov/Archives/edgar/data/1492633/000119312522260583/d407513dex991.htm) |
| KSU | 2021/12/14 完成投票信託架構下交易，要求當日開盤前暫停。每股普通股換 2.884 股 CP 加 USD 90。 | [KSU 8-K](https://www.sec.gov/Archives/edgar/data/54480/000119312521356252/d25745d8k.htm) · [對價公告](https://www.sec.gov/Archives/edgar/data/54480/000119312521356252/d25745dex991.htm) |

表中為普通股權利，所有事件晚於訊號日期。富邦複委託的實際到帳日、碎股變現價格／費用、稅款、跨境換股可用時間仍為 `RIGHTS_UNKNOWN`，未把對價當歷史收盤或替代填值。

## 資料關卡與下一步

NYSE Daily TAQ 提供含交易明細的長期官方檔，但公開歷史試用需新訂閱資格，且從 2020/01/02 起，少了 2019/12/31。QuantConnect／AlgoSeek 官方說明涵蓋 1998 年起的 SIP 日線和退市證券，提供雲端免費使用，本機 CLI 資料另有收費及方案條件。這兩個替代來源本輪未取得可核的完整免費原始序列。 [NYSE TAQ 目錄](https://www.nyse.com/data-products/catalog/daily-taq/) · [試用條件](https://www.nyse.com/publicdocs/nyse/data/NYSE_PDP_Complimentary_Historical_TAQ.pdf) · [AlgoSeek 雲端](https://www.quantconnect.com/data/algoseek-us-equities) · [本機條件](https://www.quantconnect.com/docs/v2/lean-cli/datasets/quantconnect/us-equity)

**唯一下一步由 C_AIStock_11 負責。** 在可用的免費 QuantConnect 雲端，以歷史證券 ID 與 `DataNormalizationMode.Raw` 驗 2020 XLI 同一 20 日視窗，先對 RTN 與舊 IR 的全市場 Open 和 CTA HLCV，再在同一來源驗 69 檔分母能否達 56 檔可比財報與原始價量。僅輸出授權允許的驗收統計。 [Raw 日線設定](https://www.quantconnect.com/docs/v2/research-environment/datasets/us-equity) · [歷史證券主檔](https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/quantconnect/us-equity-security-master)完整 2017–2025 研究仍需獨立資料驗收，2026 持續封存。

本輪只做兩種 CTA 口徑的截面查核。以 Python 雜湊種子 17 與 71 各跑一次，稽核輸出 SHA-256 均為 `09e5e2f93f8ce2e693b1720d87e4f3015c916d41001eec240449948174e0d531`。新增資料費 NT$0。來源及公司行動原件可循報告與 manifest 重查。 [設計](DESIGN.md) · [來源](SOURCES.json)

```powershell
python -m tools.audit_xli_missing_prices
python -m unittest discover -s tests
python tools/governance.py
```
