# 004 歷史產業與證券身分四年試驗

**試驗已執行。正式 Top 5／30 席仍卡在 `PIT_UNIVERSE_SOURCE_GAP`。** 從 SEC 官網下載並實際解析 7 份財報 ZIP 和 8 份 Form 3／4／5 ZIP。財報取得 43,226 筆指定表單、10,599 個 CIK、287 筆 SIC 空值。四個日期共檢查 29,583 筆交易所名單或成交截面，10,065 筆可接到發行人 SIC 候選。另有 14 筆獨立個案檢查，包含普通股、ADS、ETF 及停牌。2026 未進入資料或排名。

## SEC 申報資料

| SEC 財報原件 | 有效表單列 | 唯一 CIK | SIC 空值 | 同季見不同 SIC 的 CIK |
|---|---:|---:|---:|---:|
| 2016q4.zip | 6,546 | 6,151 | 1 | 0 |
| 2017q1.zip | 6,059 | 5,680 | 5 | 0 |
| 2019q4.zip | 6,010 | 5,670 | 1 | 2 |
| 2020q1.zip | 5,624 | 5,347 | 1 | 0 |
| 2022q4.zip | 6,868 | 6,488 | 50 | 0 |
| 2023q1.zip | 6,360 | 6,089 | 63 | 0 |
| 2025q1.zip | 5,759 | 5,523 | 166 | 2 |

官網頁面的下載按鈕取得原件。程式直接下載五個起始 ZIP 回 HTTP 403。真實 ZIP 的受理時間帶 `.0`，原解析器會拒絕，已修正並加回歸測試。SEC ZIP 的時間在抽核中也有分鐘粒度，例如 Apple 官網原始受理 18:02:44、ZIP 顯示 18:03:00。本次 cutoff 統一到截面前一曆日的美東午夜前，避免把當日 Form 345 或分鐘粒度誤作精準盤前時間。沒有申報時間的 Form 345 使用申報日，隔日才可用。對每代號保留近 120 日內所有已見 CIK，衝突則留空；SIC 使用近 370 日最後一筆已知觀測，空 SIC 保留未知。兩個窗口是試驗設定。季度未連續，覆蓋率會受下載範圍影響。 [SEC 財報資料](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets) · [財報欄位](https://www.sec.gov/files/financial-statement-data-sets.pdf) · [SEC Form 345](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets) · [Form 345 欄位](https://www.sec.gov/files/insider_transactions_readme.pdf)

## 真實截面覆蓋

| 截面 | 來源列數 | 普通股／ADS 截面分母 | 單一 CIK 候選 | 可接到 SIC | ETF 旗標／代碼 |
|---|---:|---:|---:|---:|---:|
| 2017-09-12 | 3249 | 2496 | 1990 | 1909 | 331 |
| 2020-01-30 | 8915 | 4929 | 3588 | 3318 | 2206 |
| 2023-03-13 | 5343 | UNKNOWN | UNKNOWN | 1678（股別未明） | UNKNOWN |
| 2025-11-28 | 12076 | 5474 | 3630 | 3160 | 4735 |

2017 是 Nasdaq 歷史名單的普通股／ADS 名稱代理。2020 與 2025 取 ITCH 盤前目錄，普通股／ADS 分母限 NYSE 與 Nasdaq 市場碼。ETF 欄保留目錄原旗標或代碼，發行商實證另計。2023 是 CTA Tape A/B 日終正量截面，缺 Tape C 及股別；1,678 筆只屬未分類的發行人連結。這些截面彼此範圍不同，不能當作全市場覆蓋率。詳細見 [覆蓋表](COVERAGE.csv) 和 [個案對照](CATEGORY_ASOF.csv)。

- **2017-09-12**，NVDA 對到當時的 Nasdaq 普通股及 3674 半導體，QQQ 用當年基金公開說明書歸為跨產業。ROKU 不在該日名單，當期 S-1 也明載尚無公開市場。 [NVIDIA 年報](https://www.sec.gov/Archives/edgar/data/1045810/000104581017000027/nvda-2017x10k.htm) · [QQQ 公開說明書](https://www.sec.gov/Archives/edgar/data/1067839/000119312517021968/d284522d485bpos.htm) · [Roku S-1](https://www.sec.gov/Archives/edgar/data/1428439/000119312517275689/d403225ds1.htm)
- **2020-01-30**，同日 FI 是 Frank’s International、FISV 是 Fiserv，兩個 CIK 不同。AAPL 的普通股和 BNTX 的 ADS 有當時證據，BNTX 在本試驗缺可用 SIC。Invesco QQQM 尚未上市。 [Frank’s 申報](https://www.sec.gov/Archives/edgar/data/1575828/000157582819000028/fiq32019exhibit991.htm) · [Apple 季報](https://www.sec.gov/Archives/edgar/data/320193/000032019320000010/a10-qq1202012282019.htm) · [BioNTech 公開說明書](https://www.sec.gov/Archives/edgar/data/1776985/000119312519266733/d635330d424b4.htm) · [QQQM 上市通知](https://www.nasdaqtrader.com/content/newsalerts/2020/infocircular/QQQJ%20QQQM%205704%20Circular.pdf)
- **2023-03-13**，Nasdaq 停牌事件排除 SIVB、SBNY；NLR 從當時基金文件及同日 CTA 正量核對，歸核能。日終成交只作事後驗證，未當作當日盤前訊號。 [SIVB 停牌](https://ir.nasdaq.com/news-releases/news-release-details/nasdaq-halts-svb-financial-group) · [SBNY 停牌](https://ir.nasdaq.com/news-releases/news-release-details/nasdaq-halts-signature-bank) · [NLR 基金文件](https://www.sec.gov/Archives/edgar/data/1137360/000113736022000698/vaneckuraniumnuclearenergy.htm)
- **2025-11-28**，Fiserv 同一 CIK 從 NYSE 的 FI 改為 Nasdaq 的 FISV，該日目錄僅 FISV。NVDA 有同日目錄及當年普通股申報。QQQM 另列跨產業，SGOV 另列短期美債。 [Fiserv 轉板申報](https://www.sec.gov/Archives/edgar/data/798354/000119312525254670/d17957d8k.htm) · [NVIDIA 年報](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm) · [SGOV 上市通知](https://www.nyse.com/publicdocs/nyse/markets/nyse/rule-interpretations/2020/NYSE%20RB-20-045.pdf)

## 重播及未通過項目

[來源雜湊與大小](PILOT_MANIFEST.json)附每個實讀 ZIP 及兩份市場截面原件。現有本機資料可重跑如下。候選明細 `CANDIDATE_ELIGIBILITY_AUDIT.csv` 留在同一個 Git 忽略目錄，逐列保留截止日期、申報 accession、CIK、SIC 及未知理由。

```powershell
python -m tools.audit_pit_industry DATA/local/us-pit-sector-30slot-20261107 DATA/local/us-pit-universe-gap-reconciliation-20261107/historical-directory-snapshots.csv DATA/local/us-complete-market-data-20261107/free-sources/cta-eod-20230313.csv DATA/local/us-pit-sector-30slot-20261107
```

目前仍缺可驗證的 36 個季度截面、歷史股別與上市有效區間、ETF 逐期分類與重疊，以及產業財務成長／廣度分母。沒有產出正式 Top 5、30 席或更新頻率績效結論。下一步由原 C_AIStock_11 先擴充已確認可下載的 SEC 連續季度和歷史代號資料，再補季度交易所名單及 ETF 分類。先核對 2017 年首季的可用母體，通過後才計算排名。

## 2017 年第一季代理名單與 30 席重播

**首季 30 席代理試算已產出。** 名單只涵蓋 2016 年 9 月底 Select Sector SPDR 已披露的美國大盤股部位。該申報於 2016-12-06 17:15 ET 受理，逐檔採當時基金類別，不以今日 GICS 或主題回填。十類共 503 筆，XLFS 和 XLF 的披露名單相同，只保留 XLF。另核 SPY 2016 年 9 月底持股已於 11-28 公開，作資料來源對照。兩份都是 9 月底快照，未涵蓋後續全部調整。 [產業基金申報索引](https://www.sec.gov/Archives/edgar/data/1064641/000119312516786454/0001193125-16-786454-index.html) · [產業基金持股](https://www.sec.gov/Archives/edgar/data/1064641/000119312516786454/d235287dncsr.htm) · [SPY 申報](https://www.sec.gov/Archives/edgar/data/884394/000119312516777823/0001193125-16-777823-index.htm)

- 用 2016-12-30 收盤為資料截止，重播 2017-01-03。原件持股名稱與此前 SEC 3／4／5 公司名稱及代號作唯一對照。只具申報日期的來源排除 12-30 當日列。300 筆有截止日 CTA 正量，95 筆只接到 2016-10-28 Nasdaq 目錄代理。股別不明、同名異 CIK、上市證據不足各列原因。FB 以當時舊代號辨識，缺同碼連續行情時排除，沒有用 META 補入。 [SEC Form 345](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets) · [CTA 日終資料](https://www.ctaplan.com/files) · [Nasdaq FB 改碼公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2022-125)
- 產業 40% 採產業 ETF 的 6／12 個月相對 SPY 強度均值，使用 2016 首日及 6 月末至 12 月末的調整價；35% 採同一 SEC 申報、相同 US GAAP 標籤的 2016Q3 單季營收年增中位數；25% 採成分股站上 200 日均線比例。各項取截面百分位。主規格要求營收與廣度各覆蓋至少 50% 的披露成分；另算 65% 相對強度／35% 廣度。可比單季財報缺漏保留空值，XLRE 無全期連續價格，未列入兩組排行。 [SEC 財報資料](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets)
- 個股以正淨利及可比營收為品質門檻，按同一相對強度排序。收盤價門檻 USD 5，20 日平均成交額門檻 USD 1,000 萬。成交額為調整收盤乘來源成交量的代理，30 席中 20 檔用 CTA 原始末價核股價門檻，10 檔用 Stooq 調整收盤代理。產業 ETF 與個股競爭同一配額，兩版 30 席最後均由個股取得。跨產業 ETF 不佔席。同公司只保留唯一，無合格者留空。
- 主規格順序 **XLK／XLI／XLV／XLU／XLB**。價格與廣度順序 **XLF／XLI／XLK／XLB／XLY**。兩份各填 30 席且各有 30 個不同 CIK，共通 16 檔。若將主規格最低覆蓋從 50% 提到 60%，只剩三類可評；降到 40% 則金融升為第一。覆蓋率直接影響結論，首季代理結果不足以決定正式產業配置。
- 事後以 2017-01-03 名單核對，主組 30 檔均見於 Alpha Vantage 代理名單，20 檔見於當日 CTA 正量資料。這兩項從未參與排序。缺 2017 年開盤前精確的 Nasdaq 掛牌資料，當日完整狀態與股別區間仍不能認證。

[首季證據](PROXY_2017Q1_EVIDENCE.json)保存來源及輸出雜湊。完整逐檔資料及兩版席位留在本機 `DATA/local/us-pit-sector-30slot-20261107/q1-2017/`。其中 `sector-fund-holdings.txt` 取官方申報普通股表的十類持股名稱，合併兩筆換行名稱並核筆數。重播入口如下。

```powershell
python -m tools.replay_sector_q1_2017 DATA/local/us-pit-sector-30slot-20261107/q1-2017 DATA/local/us-pit-sector-30slot-20261107/2016q4.zip DATA/local/us-stooq-browser-acquisition-20261107/d_us_txt.zip DATA/local/us-pit-sector-30slot-20261107/q1-2017
```

正式 36 季驗收維持 `PIT_UNIVERSE_SOURCE_GAP`。下一步由原 C_AIStock_11 先用另一個季度檢查同一套申報持股重播是否可延伸，再分開補精確市場身分及證券存續區間。2026 未讀取或使用。
