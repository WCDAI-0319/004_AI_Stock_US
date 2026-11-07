# 美股歷史股票池與 827 筆差集稽核

**判定 `RESTRICTED_UNIVERSE_ONLY`。** 差集稽核已交付。2017–2025 全市場動能、量能與均線選股仍缺逐日上市證券身分及合格價量，僅可使用已核日期、名單與資料口徑做有限代理探索。本輪未啟動策略選優、定版或 2026 驗證，亦未使用 2026 價量。

## 2025-09-18 的 827 筆

原 CTA A/B 日終名錄內有 6,156 個純英數、非測試、CTA Equity 類別代號。Stooq 有 5,329 筆同日有效正量精確代號匹配（86.57%）。名錄未逐檔區分普通股、ETF、ADR、優先股及其他股權商品，86.57% 的分母只適用這個快照。

| 互斥原因 | 檔數 | 證據 |
|---|---:|---|
| CTA 有正量、Stooq 缺同日日線 | 763 | 精確代號缺列，已查的改碼及格式候選另列 |
| 改碼已核，Stooq 別名同日有正量 | 3 | SPLG → SPYM、FI → FISV、MMC → MRSH |
| 格式候選待核 | 2 | FB／F_B、RCC／RC_C；不能當作同一證券 |
| 無 CTA 同日成交證據，原因 UNKNOWN | 59 | 未從樣本證實當日成交、停牌或終止 |
| 原快照停牌旗標或 Stooq 同日零量 | 0 | 只涵蓋 827 筆和快照欄位 |
| **合計** | **827** | **768 筆有 CTA 正量，409 筆有 Stooq 同名檔但當天仍缺列** |

原始名錄證實代號當日出現在 CTA 檔，CTA 日終摘要另證實其中 768 筆有正量。改碼公告證實三組代號的連續性。MMC 的公告發於 2025 年、2026-01-14 生效，此處只用來回溯辨認 2025 年歷史檔，不能作 2025-09-18 當時的訊號。F_B 候選不能直接套用 2022 年 Nasdaq 的 FB → META 公告。 [CTA 檔案與名錄規格](https://www.ctaplan.com/files) · [SPLG 改碼通知](https://www.ssga.com/us/en/intermediary/library-content/products/fund-docs/etfs/us/information-schedules/ap-notice/notice-to-aps-ticker-fund-name-and-benchmark-index-name-changes-10-31-25.pdf) · [Fiserv 8-K](https://www.sec.gov/Archives/edgar/data/798354/000119312525254670/d17957d8k.htm) · [Marsh 改碼通知](https://www.marsh.com/en/corp/about/news/marsh-mclennan-to-change-nyse-symbol-to-mrsh.html) · [Nasdaq FB 改碼公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2022-125)

### 免費補回

- **3 檔既有日線**用已核別名找回，同日價量按 Stooq 調整口徑。
- **6 檔新增樣本**為 BK、K、GTLS、CTRA、WOLF、AL，各取得 2025-09-17、18、19 三筆正量且 OHLC 結構有效的日線，共 18 筆。這批走 Kibot 訪客 API，僅作本機評估，日線取價和正式收盤未證實同一口徑。逐檔回執含 SHA-256、URL 與取得時間。 [Kibot 訪客 API](https://www.kibot.com/api/api-overview.html) · [Kibot 授權](https://www.kibot.com/license.html)
- 其餘 747 筆僅有 CTA 可檢核的高、低、末筆收盤欄與總量，12 筆僅採信正量，59 筆仍 UNKNOWN。CTA 摘要不提供這些列的可用綜合開盤。**正式補入可成交 OHLCV 為 0 檔。** [CTA Pillar 規格](https://www.ctaplan.com/publicdocs/ctaplan/CTS_Pillar_Output_Specification.pdf)

退市以原公告對照。TWTR 在 2022-10-28 開盤前停止交易，現金對價 USD 54.20。ATVI 在 2023-10-13 合併完成，現金權利 USD 95。SBNY 樣本在 Nasdaq 暫停後仍有列，須核成交場地、條件和時間。保留原查核的行情與權益差異，不能用缺價填零或假定退出可成交。 [TWTR 8-K](https://www.sec.gov/Archives/edgar/data/1418091/000119312522272772/d411753d8k.htm) · [ATVI 8-K](https://www.sec.gov/Archives/edgar/data/789019/000119312523255762/d537928d8k.htm) · [Nasdaq SBNY 公告](https://ir.nasdaq.com/news-releases/news-release-details/nasdaq-halts-signature-bank) · [前輪退市樣本](../us-free-ohlcv-proxy-and-universe-20261107/REPORT.md)

## 歷史截面

CTA EOD 表以簡單代號、最後一筆綜合股權摘要、當日正量為分母。2017 舊檔排除有 suffix 的列，只有 Tape network，可分 A／B、無可靠 primary listing 欄。2020、2025 檔以 primary listing 分 NYSE、NYSE American、NYSE Arca 及其他上市市場，明細見 CSV。歷史檔以發布日終證據驗已發生的成交，不把它用作同日開盤可知名單。 [舊版 CTA 規格](https://www.ctaplan.com/publicdocs/ctaplan/notifications/trader-update/cts%20output%20spec%20v%2076a_042215.pdf)

| CTA 日期 | 正量代號 | Stooq 同日正量精確代號 |
|---|---:|---:|
| 2017-01-03 | 4,472 | 2,446 |
| 2020-01-02 | 4,685 | 3,073 |
| 2025-09-18 | 6,103 | 5,327 |

CTA EOD 正量母體和原 6,156 名錄不同。2017 與 2020 同日官方歷史 Symbol File 未取得，CTA EOD 只能提供已成交的下界。2025 已另保留日終 Symbol File。

Tape C 採 Nasdaq 市場碼 G／Q／S。2017 從官方檔案的網頁存檔讀檔尾建檔時間，普通股／ADS 是名稱分類、ETF 採旗標。2020／2025 取官方 ITCH 壓縮樣本前 8,000,000 bytes，讀取從 Start of Messages 到 Start of System Hours 邊界的 `R` Stock Directory 和 `H` Trading Action。證券類別按 ITCH 類型分；非 G／Q／S 保留跨市場或 UNKNOWN，無法用 Nasdaq 訊息代替上市場的歷史名錄。下表每欄為「Stooq 同日正量精確匹配／Nasdaq 同日名錄」。

| Tape C 日期 | 普通股／ordinary | ADS | ETF |
|---|---:|---:|---:|
| 2017-09-12 | 1,072／2,395 | 45／101 | 216／331 |
| 2017-12-15 | 1,104／2,391 | 48／105 | 220／336 |
| 2020-01-30 | 1,370／2,561 | 89／161 | 273／398 |
| 2025-11-28 | 2,778／3,168 | 177／192 | 841／1,065 |

在 2020、2025 的普通股匹配中，分別有 1,369、2,775 檔同時有開系統前 `T` 狀態，餘下 1、3 檔不符合這項雙重檢查。開系統前狀態不能證明整天可交易。2017 存檔時刻與上表 CTA 日期不同，不能把兩個分母相加。 [2017 年 9 月名錄](https://web.archive.org/web/20170912200147id_/http://www.nasdaqtrader.com:80/dynamic/SymDir/nasdaqlisted.txt) · [2017 年 12 月名錄](https://web.archive.org/web/20171216211803id_/http://www.nasdaqtrader.com:80/dynamic/SymDir/nasdaqlisted.txt) · [Nasdaq 名錄欄位](https://www.nasdaqtrader.com/Trader.aspx?id=SymbolDirDefs) · [Nasdaq ITCH 公開樣本](https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/) · [ITCH 規格](https://nasdaqtrader.com/content/technicalsupport/specifications/dataproducts/NQTVITCHSpecification.pdf)

### 證券身分與排名風險

逐日分母須以穩定證券識別、上市地、商品類別及有效日期維護，另保留原始代號、別名、來源公布時間與擷取時間。須能區別同一發行人的多類股份、重用代號、退市和換碼。篩選研究池時排除測試、warrant、preferred、rights 和 OTC，無證據的類別保留 UNKNOWN。現有檔案可驗代號文字相符、部分改碼連續性及正量代理，無法證實整期證券身分和可成交性。2017–2025 各年、各市場及類型的 eligible security-days、缺 bar-days、已核身分、上市、退市及停牌占比均為 UNKNOWN。

對 827 筆以「CTA 末筆收盤欄 × 當日總量」作排序代理，低於 USD 100 萬有 545 筆、100 萬至未滿 1,000 萬有 124 筆、1,000 萬至未滿 1 億有 71 筆、1 億以上有 16 筆、UNKNOWN 有 71 筆。排序代理並非真實成交總額。在 6,156 個代號內，6,083 個可計算此代理，已知前 100 沒有精確代號缺列。其餘 73 個無法排序，其中 71 個屬差集，若都能取得有效值，前 100 的差集席次理論界為 0 至 71；上界並非估計值。改碼、退市和缺日線也會造成均線暖機中斷、動能缺值及倖存者偏差，單日成交額結果無法界定多日期排序偏差。

## 重跑與來源記錄

以原已驗 Stooq ZIP 和 `archive-audit.json` 重用三天快照，只針對差集與新的 Nasdaq 日期查 ZIP。原檔與新輸入均保留在 `DATA/local/`，未上傳第三方原始資料。由 repo 根執行 `python tools/reconcile_us_universe.py`。本輪工作路徑為 `DATA/local/us-pit-universe-gap-reconciliation-20261107/`。

| 本機檔案 | SHA-256 |
|---|---|
| `cta-ab-827-gaps.csv` | `e78d92beaf836e5d2896c0c9b3babda1b3a6f9d9a21c3c07b9a27618d25d646b` |
| `historical-coverage.csv` | `06c036d1311124a16fb48eca419f1e80720775f64284f56eec30d8993e1b52c9` |
| `historical-directory-snapshots.csv` | `360bdc48a1123a20cba81d59ade4c77da907e65b364a9231e605505509afc907` |
| `summary.json` | `ac3ceecfbd78571b1a8d1fc62f77c164aa91101551c1de272d2fb7f5a8201135` |
| `kibot-recovery-receipts.json` | `91195f231a443e024a1cdea8eadd18b7225cde39d8e2da703afa446c950695f3` |

| 新來源 | HTTP／範圍 | SHA-256 |
|---|---|---|
| [CTA 2017-01-03](https://ftp.nyse.com/cts_summary_files/CTA.Summary.EODSUM.20170103.csv) | 200，全檔 | `e852cb734a31545878c90c7b170cca9706199a6fb2ac93a5f71f4f9fd7b08faa` |
| [CTA 2020-01-02](https://ftp.nyse.com/cts_summary_files/CTA.Summary.EODSUM.20200102.csv) | 200，全檔 | `c5643312b071e621f8689c3551efb5ed4d17302ad4e80f12317fc0f07ef03830` |
| [CTA 2025-09-18](https://ftp.nyse.com/cts_summary_files/CTA.Summary.EODSUM.20250918.csv) | 200，全檔 | `a04280c52f6172e5ab02a564e750f055eb5171ba5cdbe525b02922002de4b416` |
| [Nasdaq 2020-01-30](https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/01302020.NASDAQ_ITCH50.gz) | 206，8 MB 前綴 | `abbdf451e8b81bb397c045055edc15176087000b908d86ec8dc82f17e98a498b` |
| [Nasdaq 2025-11-28](https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/S112825-v50.txt.gz) | 206，8 MB 前綴 | `8a5b781497d4e0f0e89e391e6e998043ad9ecc162419c4cc0147a86267d746ff` |
| Nasdaq 2017-09-12 存檔 | 200，檔尾 15:41 ET | `63825cb45a83d60fc3614a3549da786550fbe28700f1da93633bdb722bdee370` |
| Nasdaq 2017-12-15 存檔 | 200，檔尾 21:31 ET | `8871ce32a11747d0af6f654f72a0447929c3571a6dfa354127e0d4c1bf698ad4` |

原 Stooq SHA-256 為 `cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8`，原 CTA 2025 名錄 SHA-256 為 `6a94ffae4e28a9731c7c883ff74d2c48b23fa6aa22777d2cf9317cdb88c31782`。FINRA 三日和 SEC FTD 三個月份切片的候選檔請求均回 HTTP 403；即使取得，兩者的申報範圍也不足以證明全市場可交易名錄。HTTP 範圍、來源與 UTC 取得時間見本機 `source-receipts.json`、`nasdaq-wayback-receipts.json`。 [FINRA 資料口徑](https://www.finra.org/finra-data/browse-catalog/short-sale-volume-data) · [SEC FTD 口徑](https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data)

最小補件是先挑 CTA／Nasdaq 能同日對照的三個歷史截面，驗證來源是否有當時可知的證券識別、類別、上市／退市／換碼生效日，並抽核一檔正常交易、一檔改碼、一檔退市的未調整日線。全期來源須補齊有效期間與權益事件，才能算逐日分母並驗正式選股。計數核對、測試與 CI 見 [工單](TASK.md)。
