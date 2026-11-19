# 歷史來源、上市與企業行動核對

本案重用 [004 已驗 Stooq 封存](../us-stooq-browser-acquisition-20261107/REPORT.md)，原始 ZIP 雜湊與既有交易／銀行日曆雜湊見成果。原始檔在本機個人探索使用。Git 交衍生績效及稽核，原始行情與逐日大帳留本機。合格日期之後到 2025-12-31，各標的對 SPY 市場日曆零缺日。2016 只作暖機，研究從 2017-01-03 開始。

| 標的 | 原件可採首日 | 策略首次可配 | 核對 |
| --- | --- | --- | --- |
| QQQ | 2016-01-04 | 2017-01-03 | 同一期信託及代號可追至暖機期。[2016 基金報告](https://www.sec.gov/Archives/edgar/data/1067839/000119312516806695/d272217dn30b2.htm) |
| SMH | 2016-01-04 | 2017-01-03 | 既有 Semiconductor ETF，2023 年 2 比 1 分拆延續同 CUSIP。[2017 摘要](https://www.sec.gov/Archives/edgar/data/1137360/000093041317000294/c86240_497k.htm) · [分拆公告](https://www.vaneck.com/us/en/press-releases/smh-vaneck-semiconductor-etf-share-split-press-release.pdf) |
| LLY | 2016-01-04 | 2017-01-03 | Eli Lilly 持續交易及普通股股利證據。[2017 Form 10-Q](https://www.sec.gov/Archives/edgar/data/59478/000005947817000183/lly-6302017x10q.htm) |
| ETN | 2016-01-04 | 2017-01-03 | Eaton 普通股持續交易。[2017 發行人年報](https://www.eaton.com/content/dam/eaton/company/investor-relations/Eaton_Complete_AnnualReport_2017_Final.pdf) · [2017 股利公告](https://www.eaton.com/ca/en-gb/company/news-insights/news-releases/2017/eaton-declares-quarterly-dividend-payable-august-18--2017.html) |
| AMGN | 2016-01-04 | 2017-01-03 | Amgen 普通股持續交易及現金股利。[發行人 2017 股利公告](https://www-ext.amgen.com/newsroom/press-releases/2017/10/amgen-announces-2017-fourth-quarter-dividend) |
| BNTX | 2019-10-10 | 2020-05-01 | BioNTech ADS。2019 首日及 2022 每 ADS 對應 2 歐元特別股利已核。[首日發行人公告](https://www.sec.gov/Archives/edgar/data/1776985/000156459020024741/bntx-ex991_6.htm) · [特別股利](https://www.sec.gov/Archives/edgar/data/1776985/000177698522000050/bntxq22022pressrelease.htm) |
| VRT | 2020-02-10 | 2020-09-01 | 原 ZIP 同欄 2018 起的 GSAH 歷史排除。Vertiv 合併後首交易日與現金分派另核。[2019／2020 公司身分](https://www.sec.gov/Archives/edgar/data/1674101/000119312521143296/d137112ddef14a.htm) · [2023 年報](https://www.sec.gov/Archives/edgar/data/1674101/000162828024006498/vrt-20231231.htm) |
| SPCX | UNKNOWN | 不合格 | 研究窗口內可核的同代號曾指 The SPAC and New Issue ETF，不能承接到核准發行人。[2020 SEC 基金文件](https://www.sec.gov/Archives/edgar/data/1719812/000138713120010977/spac-497_121420.htm) |

SMH 公告的分拆後首日為 2023-05-05，封存調整價收盤變動 +2.11%。這筆抽核支持未將分拆當成重大單日虧損，並沒有為全期間補齊原股數權利。BNTX 特別息和其他分派保持與調整價同口徑，未重複加進現金收益。獨立未調整日線、股息入帳與稅額、ADS 手續費及完整點時公司行動清冊仍待正式驗證。整股張數和交易成本會受調整比影響。目標與估計使用先前已完成的收盤資料，這仍屬探索性的調整價代理。券商逐筆實績未驗，上市前區間不填代理行情。

短端採 [美國財政部原競標結果](https://fiscaldata.treasury.gov/datasets/treasury-securities-auctions-data/) 年化投資報酬率。早期加查 261 筆官方 XML，245 筆有官方發布時間，16 筆舊 XML 缺時間時對到官方同日結果 PDF 的製作時間，並用次日 ET 日期才入帳。製作時間僅為同日佐證。延續前案 211 筆已驗利率，無跨 2026 利率或價格。利率和費稅仍是帳務假設，券商實收保持 UNKNOWN。[早期列級來源](EARLY_TREASURY_13W.csv) · [來源雜湊](EARLY_TREASURY_SOURCE.json) · [既有利率](../us-approved-universe-idle-cash-carry-20261119/TREASURY_13_WEEK_RELEASES.csv) · [競標發布制度](https://www.treasurydirect.gov/research-center/timeline/auctions/)
