# 歷史可投資母體與原 M 品質遷移

**M_HISTORICAL_UNIVERSE_MIGRATION_DECISION_READY｜正式資料受限。** 六組基金截面重建 **343 筆普通股持股列**，均能以當時申報和開盤目錄對到候選證券及發行人 CIK。使用相同 M 評分後，六組中 **五組**首選不同於固定九檔。代理價量與可比財報有五組達 80%，2020 XLI 為 **55/69（79.71%）**，距門檻差一檔。兩個截面均未取得可核全組的原始 20 日價量及終止權益，因而不能升格為正式可交易母體或發動全期收益研究。

## 截面與分母

2020/01/30 使用 Select Sector SPDR 2019/09/30 持股表，受理時間為 2019/12/05 14:02:11 ET。普通股列金額分基金加總與 N-CSR 公布的普通股合計一致。2025/11/28 使用三份各自的 2025/09/30 NPORT-P，均在 11/26 受理，XLK 10:35:04、XLI 10:18:19、XLU 10:03:47 ET。後來的 12/05 N-CSR 從計算排除。SEC 提交索引在兩個截止日前均未顯示較新的合格報告期。持股報告有季末到決策日的時間差，不能當作同日基金實際部位。 [2019 N-CSR](https://www.sec.gov/Archives/edgar/data/1064641/000119312519307136/d818899dncsr.htm) · [2025 XLK](https://www.sec.gov/Archives/edgar/data/1064641/000141036825032038/0001410368-25-032038-index.htm) · [2025 XLI](https://www.sec.gov/Archives/edgar/data/1064641/000141036825031986/0001410368-25-031986-index.htm) · [2025 XLU](https://www.sec.gov/Archives/edgar/data/1064641/000141036825031933/0001410368-25-031933-index.htm) · [12/05 N-CSR](https://www.sec.gov/Archives/edgar/data/1064641/000119312525308890/0001193125-25-308890-index.htm)

從官方渲染頁擷取名稱，證券身分比對同日 Nasdaq ITCH 開盤目錄的普通股、原掛牌市場、交易狀態及早於截面的 SEC 發行人。330 列為唯一名稱比對，13 列為具日期的別名或獨立申報覆核。Xerox Holdings 2019 年合併申報同時列兩個 CIK，NYSE 的 XRX 接到上市母公司，SEC 當年 SIC 為 3577，因此不納 XLK 半導體。2020 的 IR 與 2025 的 IR 是不同 CIK，2020 不能接未證券級確認的同碼行情。90% 是歷史身分映射關卡，不等於每檔已有連續生效區間、逐日無停復牌或券商可交割認證。 [Xerox 表頭](https://www.sec.gov/Archives/edgar/data/1770450/000177045019000014/0001770450-19-000014-index-headers.html) · [IR 改碼原件](https://www.sec.gov/Archives/edgar/data/1699150/000114036120004816/form8k.htm) · [別名明細](ALIASES.json)

| 截面 | 基金 | 證券／CIK 匹配 | 原 M 類別候選 | 代理 20 日價量＋可比財報 | 正 FCF 且可排名 |
|---|---|---:|---:|---:|---:|
| 2020/01/30 | XLK 半導體 | 68/68 | 14 | 12/14（85.71%） | 11 |
| 2020/01/30 | XLI 工業 | 69/69 | 69 | 55/69（79.71%） | 46 |
| 2020/01/30 | XLU 公用事業 | 28/28 | 28 | 25/28（89.29%） | 9 |
| 2025/11/28 | XLK 半導體 | 68/68 | 14 | 14/14（100%） | 13 |
| 2025/11/28 | XLI 工業 | 79/79 | 79 | 71/79（89.87%） | 67 |
| 2025/11/28 | XLU 公用事業 | 31/31 | 31 | 27/31（87.10%） | 6 |

XLK 的股票分母是已披露普通股再按舊規則取當時 SIC 3674。XLI 和 XLU 使用基金普通股，沒有拿航太或電力 SIC 子類替代完整基金。前案 2020 年的 70／15／46 與 2025 年的 70／19／43 是另一組歷史 SIC 診斷分母。SEC 財報共保留 142 個 CIK 的來源收據，127 個為本輪實取，15 個是雜湊核對後復用。排除 Xerox 後，141 個 CIK 進入計算。財報只用決策日前可取得的申報，非正 FCF 算有資料但不入 M 榜。NEE 仍缺可比合併 CAPEX，未填零。GE 與 EXC 的持有人完整分拆權益與退出現金流仍為 UNKNOWN。Stooq 同代號調整收盤乘量只作成交額代理，兩天最後一筆分別是 2020/01/29 和 2025/11/26。兩天均沒有一個基金組別通過原始 20 日價量驗收。 [SEC 財報 API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) · [逐檔證據與來源](SOURCES.json)

## 同分數比較

原 M 以營收成長及 FCF margin 的名次等權相加，同分以 ticker 排序。分數隨可排名人數改變，只能在同基金、同池內比較。原固定九檔與新池都用同日資料、USD 5 及 USD 1,000 萬成交額代理門檻。無正 FCF 可選時依原規則回到該產業 ETF。等權分散至當時通過代理價量的股票，不額外用 FCF 篩等權組。 [逐檔名次、分數、缺項和交集](RANKINGS.json)

| 截面 | 基金 | 固定九檔 M | 動態池 M | 原初固定流動性首名 | 動態同日流動性首名 | 動態等權檔數 |
|---|---|---|---|---|---|---:|
| 2020/01/30 | XLK | INTC | AVGO | NVDA | AMD | 12 |
| 2020/01/30 | XLI | LMT | URI | GE | BA | 61 |
| 2020/01/30 | XLU | EXC | EVRG | NEE | NEE | 28 |
| 2025/11/28 | XLK | NVDA | NVDA | NVDA | NVDA | 14 |
| 2025/11/28 | XLI | GE | PAYX | GE | UBER | 78 |
| 2025/11/28 | XLU | XLU ETF | CEG | NEE | CEG | 31 |

兩個截面的名單選入差異涉及 2020 三類全部更換，以及 2025 工業、公用事業更換。原本已可排名的固定池證券仍在各自同期基金的可排名交集，沒有用缺失個股冒充退出。2025 CEG 為 EXC 分拆後新上市的公司，原九檔不可能納入；本輪只比較當時資格與排名。每類 M 首選占總資產目標 10%，仍以 SPY 為 70% 核心；分散到同池等權時，單檔目標介於 0.13% 和 0.83%。兩組濃度不同，本輪未比較實現報酬。 [CEG 分拆原件](https://investors.constellationenergy.com/news-releases/news-release-details/constellation-launches-largest-us-clean-energy-company-after/)

## 材料性與唯一下一步

- 2020 XLI 要有 56/69 筆才過代理 80%。缺的 14 筆包括 8 筆沒有可用的 20 日行情及 6 筆財報不可比。已知正 FCF 但缺價的 7 檔逐一及同時假設通過價量門檻，URI 仍為首名。2020 XLK 的 MXIM、XLNX 逐一或同時補入，也未翻轉 AVGO。這只處理已知財報；其餘缺少 FCF 或未證明原始價量者仍可能影響完整排行。2020 舊 XLI 的 RTN、UTX 保留各自獨立身分，未用後來 RTX 反填。 [UTX／RTN 交易原件](https://www.sec.gov/Archives/edgar/data/101829/000114036120007906/nc10010681x1_8k.htm) · [XLNX 終止權益](https://www.sec.gov/Archives/edgar/data/743988/000110465922021762/tm226258d1_8k.htm)
- 2020 ACIA、AJRD、AGR 均是當時的歷史 SIC 候選，行情仍缺。三者都不在本輪對應基金持股表，對這次基金排名無直接影響。ACIA、AJRD 正 FCF，若擴大到 SIC 母體，缺價就可能漏掉真實候選。後續收購事件有原件，沒有把現金對價充當先前歷史行情。 [ACIA 收購](https://newsroom.cisco.com/c/r/newsroom/en/us/a/y2021/m03/cisco-completes-acquisition-of-acac-1.html) · [AJRD 退市](https://www.sec.gov/Archives/edgar/data/40888/000119312523196927/d533534d8k.htm) · [AGR 退市](https://www.sec.gov/Archives/edgar/data/1634997/000119312524284174/d784430d8k.htm)
- 成交額門檻降到 500 萬或升到 2,000 萬，六組首名均一致。移除首名後，依日期與 XLK／XLI／XLU 順序的替代首名為 2020 ADI／TDG／ED、2025 AVGO／UBER／PEG。排名遷移有訊號，但母體價量與公司行動證據尚未達正式關卡。

**唯一下一步由 C_AIStock_11 接手。** 優先取得可合法使用、能按歷史證券身分連接的未調整 20 日 OHLCV 與退出權益，先驗 2020 XLI 的八個缺價對象。最小代理差額是一筆同時已有可比財報的完整價量，例如 RTN；但跨過代理 80% 仍須再用同口徑原始價量核兩個截面的正式覆蓋與公司行動。本輪已核 NYSE 的 2020 年 TAQ 試用受訂閱資格限制，而且從 2020/01/02 起，缺本截面 20 日視窗的 2019/12/31，沒有把這個來源計入覆蓋。待正式資料關卡通過才另派全期配對。 [NYSE TAQ 試用條件](https://www.nyse.com/publicdocs/nyse/data/NYSE_PDP_Complimentary_Historical_TAQ.pdf)

設計於 `dfb8a26` 登錄。未重跑原策略或前案 CFTC，2026 維持封存，費用 NT$0。原始行情留本機，公開表只保留日期、資格及排名證據。 [預登錄](DESIGN.md) · [機器可讀排名](RANKINGS.json) · [來源與雜湊](SOURCES.json)

```powershell
python -m tools.audit_m_quality_migration --fetch
python -m tools.audit_m_quality_migration
python -m unittest discover -s tests
python tools/governance.py
```
