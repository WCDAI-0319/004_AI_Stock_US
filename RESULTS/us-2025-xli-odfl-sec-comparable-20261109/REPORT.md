# 2025 XLI｜ODFL 財報補核

**ODFL 符合初步 M 排名資格，列第 50／72 名。** 2025-11-28 盤前 XLI 的價量代理與財報混合覆蓋由 75/79 升至 76/79。首名及前五維持 PAYX、UBER、TDG、GE、ROL。只更動 ODFL 一筆財報輸入。

## 同份 SEC 10-Q 核對

CIK 0000878927、Nasdaq 普通股 ODFL、歷史身分 UNIQUE_NAME。SEC 原申報 accession 0001193125-25-268415 於 2025-11-06 10:55:40 ET（15:55:40 UTC）受理，早於 2025-11-28 09:30 ET 截止。使用原申報損益表與現金流量表中 2025 與 2024 年 1 月 1 日至 9 月 30 日的合併資料。 [SEC 申報索引](https://www.sec.gov/Archives/edgar/data/878927/000119312525268415/0001193125-25-268415-index.htm) · [SEC 10-Q](https://www.sec.gov/Archives/edgar/data/878927/000119312525268415/odfl-20250930.htm)

| 同期項目，百萬美元 | 2025 首九月 | 2024 首九月 |
| --- | ---: | ---: |
| 營收 | 4,189.093 | 4,428.981 |
| 營業現金流 | 1,059.840 | 1,258.224 |
| 購建不動產及設備現金流出 | 369.258 | 600.399 |
| FCF | **690.582** | 657.825 |

2025 營收同比 **−5.4163%**，FCF margin **16.4852%**。採現金流量表的購建支出總額 369.258，資產出售收入 10.915 留在投資活動。管理層討論的 358.343 淨資本支出已扣出售收入，故不代入原 M。 [SEC 10-Q 現金流量表及管理層討論](https://www.sec.gov/Archives/edgar/data/878927/000119312525268415/odfl-20250930.htm)

原缺漏可重現。這份申報的營收用 `RevenueFromContractWithCustomerIncludingAssessedTax`，舊抽取器未列該標籤。營業現金流和資本支出各自沿用 `NetCashProvidedByUsedInOperatingActivities` 與 `PaymentsToAcquireProductiveAssets`。瀏覽器已讀原申報及索引，SEC 抽取 XML 在瀏覽介面不支援該格式，直接讀取回 403。三組標籤、幣別、兩期及數值以既存 SEC CompanyFacts 同 accession 交叉確認。 [欄位與指紋](SOURCES.json)

## 排名與回歸

沿用 20 個已完成交易日的價量代理，最後一日為 2025-11-26。ODFL 通過 US$5 與 US$1,000 萬平均成交金額代理門檻。保留原 M 的營收同比與 FCF margin 等權名次、正 FCF 條件與 ticker 同分規則。入榜數由 71 增至 72，ODFL 得 60 分。價量資格、成交額排序、等權對照與 79 檔價量面板指紋相符。兩種 Python 雜湊種子 17、71 產出相同結果。 [完整稽核](AUDIT.json)

2020 XLI 混合覆蓋 69/69、J 合併 FCF −502.413 百萬美元、2025 J 持續營運 FCF margin UNKNOWN 均核對保留。此截面已曝光，正式 SIP 原始日線驗收仍為 NOT_PASSED，2026 封存。

剩餘缺口為 DAY（缺 20 日價量及可比財報）、J（缺精確同口徑營業現金流）、URI（缺可比財報）。下一個可獨立驗證的步驟是補核 **URI** 的 2025 年盤前 SEC 同期財報，因該檔已有 20 日價量代理。
