# 2020 XLI 六檔 SEC 財報補核與初步 M 排名

**PRELIMINARY_M_RANKING_ONLY。** 六檔都找回同申報可核值。2020/01/30 截面的混合價量＋財報覆蓋由 **63/69 到 69/69（PROXY_MIXED_DIAGNOSTIC）**，M 正自由現金流入榜從 **53 檔到 58 檔**。URI 仍是首名，CPRT 新進第五。**FORMAL_SIP_GATE_NOT_PASSED。** [逐檔證據](SOURCES.json) · [前後完整排序](AUDIT.json)

## 原申報核對

六份 SEC 原件都以 2020/01/30 盤前的最新 10-K／10-Q 為準。使用同份申報、同幣別、同列的本期與上年同期。表內單位是 USD 百萬，斜線左為本期、右為上年同期。資本支出列為付現絕對金額，CFO 保留原符號。受理時間為美東當地時間，UTC 與精確起訖日見 manifest。

| 代號 | SEC 受理 ET | 本期／同比期間 | 營收 | CFO | CAPEX | 本期 FCF | 補後 M |
|---|---|---|---:|---:|---:|---:|---|
| AME | 2019/11/01 15:21:18 | 2019／2018 年初至 09/30 | 3,853.736／3,574.544 | 772.214／629.355 | 61.525／47.488 | 710.689 | 第 6 |
| CPRT | 2019/11/25 15:51:55 | 2019／2018 年 08/01–10/31，各為財年首季 | 554.424／461.368 | 212.458／107.683 | 131.793／62.336 | 80.665 | 第 5 |
| J | 2019/11/25 07:28:00 | 2019／2018 財年各 52 週 | 12,737.868／10,579.773 | −366.436／481.152 | 135.977／94.884 | **−502.413** | FCF 為負，排除 |
| ITW | 2019/10/28 11:35:07 | 2019／2018 年初至 09/30 | 10,640／11,188 | 2,221／2,002 | 244／282 | 1,977 | 第 30 |
| SNA | 2019/10/17 11:21:02 | 2019／2018 財年前 39 週 | 3,028.6／3,035.2 | 477.9／548.6 | 77.8／68.5 | 400.1 | 第 36 |
| JBHT | 2019/11/01 11:50:27 | 2019／2018 年初至 09/30 | 6,714.934／6,297.032 | 937.595／777.603 | 722.371／676.097 | 215.224 | 第 42 |

舊抽取規則對 AME、CPRT、J、ITW、JBHT 遺漏 `RevenueFromContractWithCustomerIncludingAssessedTax`，SNA 的 `PaymentsForCapitalImprovements` 亦未涵蓋。SNA 採包括金融服務的合併總營收，與合併 CFO 口徑對應。CPRT 現金流量表與分部註解的資本支出標籤有相同合計，只取主表一次。JBHT 用歷史 CIK 0000728535 的 `DATED_ALIAS`，營收包括燃油附加費。原始申報所用的其他值、同欄期間及符號均核對封存 CompanyFacts 一致。 [AME 10-Q](https://www.sec.gov/Archives/edgar/data/1037868/000119312519281864/d794161d10q.htm) · [CPRT 10-Q](https://www.sec.gov/Archives/edgar/data/900075/000090007519000028/cprt10312019-10q.htm) · [ITW 10-Q](https://www.sec.gov/Archives/edgar/data/49826/000004982619000103/itw-20190930x10q.htm) · [SNA 10-Q](https://www.sec.gov/Archives/edgar/data/91440/000009144019000022/sna-20190928.htm) · [JBHT 10-Q](https://www.sec.gov/Archives/edgar/data/728535/000143774919021195/jbht20190816_10q.htm)

J 的兩期營收都按持續營運列報。2019 年採 ASC 606，相同申報另列舊準則 12,714.710 百萬和採用差額 23.158 百萬。合併 CFO 與 CAPEX 如表。ECR 出售稅前收益 935.110 百萬列在終止營運，並在合併 CFO 的間接法調整中扣除。出售事業收現列投資現金流，該列為 2,801.425 百萬。附註 7 揭露 ECR 資本支出本期 9.204、前期 19.669 百萬，未提供完整的獨立 ECR CFO。單獨移除本期 ECR CAPEX、暫留合併 CFO 的敏感度仍為 −493.209 百萬。匹配持續營運營收的 FCF margin 保持 UNKNOWN。原 M 使用已核為負的合併 FCF 作資格排除，J 仍計入可觀測覆蓋。 [J 10-K，合併報表、附註 7、ASC 606 橋接](https://www.sec.gov/Archives/edgar/data/52988/000005298819000069/jecfy201910-k1.htm)

## 同池比較

| 固定 2020 XLI | 補前 | 補後 |
|---|---|---|
| M 前五 | URI、TDG、VRSK、INFO、FTV | URI、TDG、VRSK、INFO、CPRT |
| 正 FCF 且通過價量，可進 M | 53 檔 | 58 檔 |
| 只依原價量門檻的同池等權 | 69 檔 | 69 檔 |
| 同口徑成交額首名 | BA | BA |

補前重現前案完整名次和分數，補後只替換六筆財報，其他 63 檔的輸入逐筆一致。價格對照保持前案混合口徑，即 61 檔原價量代理加八檔 CTA 綜合 HLCV。20 份 CTA 原檔按前案雜湊及位元組數覆核，使用最後版及原價量門檻。沒有使用綜合 Open，也沒有以 NYSE 場內開盤替代。URI 仍居首，XLI ETF 備選規則未觸發。 [前案 CTA manifest](../us-2020-xli-missing-ohlcv-exits-20261108/CTA_AUDIT.json) · [完整對照](AUDIT.json)

直接下載五份主文件與六份索引時回 403，六份原件均由 SEC 公開瀏覽器頁核讀，受理時間由 SEC submissions API 獨立確認。manifest 所列每份原件取數雜湊為轉錄的欄位摘錄，另列官方 API 原回應與封存 CompanyFacts 的檔案雜湊。Python 雜湊種子 17 與 71 的完整輸出一致，SHA-256 為 `8790a400d57945943151ffef3db08d07f4c1dd24718c555ac3ca40866e7ad494`。

**唯一下一步由 C_AIStock_11 負責。** 以同一份凍結的申報期間與口徑，先在另一個預定歷史截面盲驗本輪核定的標籤與財報取數規則，再決定是否納入初步研究流程。正式原始日線仍需獨立驗收，本輪未做帳戶收益回測。資料費 NT$0，2026 封存。 [驗收設計](DESIGN.md)

```powershell
python -m tools.audit_xli_sec_comparables
python -m unittest discover -s tests
python tools/governance.py
```
