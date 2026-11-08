# 2025/11/28 XLI 第二截面 SEC 抽取驗證

**VALIDATION_LIMITED｜PRELIMINARY_M_RANKING_ONLY。** 固定九檔均取得同份 SEC 原申報的營收、CFO 與 CAPEX，**8/9** 的營收與現金流範圍可直接配對。2025 XLI 混合價量＋財報覆蓋由 **71/79 升至 75/79**，M 入榜由 67 檔增至 71 檔，**PAYX 仍居首**。2025/J 合併 FCF 為正，但與持續營運營收的範圍有別，FCF margin 保持 UNKNOWN。此結果為已曝光的固定第二截面，標記 `FIXED_SECOND_SNAPSHOT_DIAGNOSTIC` 與 `EXPOSED_HISTORICAL`。 [逐檔原件與標籤](SOURCES.json) · [前後完整排序](AUDIT.json)

## 固定面板及同申報財報

九檔名單與取樣法先在提交 `6052ca7` 鎖定。2020 六檔在 2025 截面均以同一 CIK 留在 XLI，JBHT 沿用歷史別名。額外控制為其餘 CIK 升序前三的 HWM、ADP、BA。HWM 的 CIK 與 2020 舊 ARNC 相同，採 2025 原件顯示的 HWM。79 檔仍以開盤前已公開的 2025/11/26 受理 N-PORT 為基礎。既有價量使用截至 2025/11/26 的完成交易日。 [預登錄](DESIGN.md) · [XLI 原基金申報](https://www.sec.gov/Archives/edgar/data/1064641/000141036825031986/0001410368-25-031986-index.htm)

表內金額為 USD 百萬，斜線左為本期、右為上年同期。日期是 SEC 公開受理時間的美東日期。CPRT 於 11/21 17:39:54 受理，申報日標為 11/24，兩者均早於截面。期間及時區的精確值見 manifest。

| 代號 | 受理日 | 期間 | 營收 | CFO | CAPEX | 本期 FCF | M 名次補前 → 補後 |
|---|---|---|---:|---:|---:|---:|---|
| AME | 10/30 | 年初至 09/30 | 5,402.668／5,179.578 | 1,217.499／1,278.832 | 73.251／75.350 | 1,144.248 | 15 → 14 |
| CPRT | 11/21 | 財年首季至 10/31 | 1,155.030／1,146.829 | 535.253／482.274 | 108.042／236.758 | 427.211 | 缺值 → 25 |
| J | 11/20 | 52 週財年，2025/09/26 與 2024/09/27 結束 | 12,029.783／11,500.941 | 686.704／1,054.673 | 79.232／121.114 | 607.472 | 口徑未匹配 |
| ITW | 10/24 | 年初至 09/30 | 11,951／11,966 | 2,163／2,167 | 314／319 | 1,849 | 41 → 44 |
| SNA | 10/16 | 財年前 39 週，2025/09/27 與 2024/09/28 結束 | 3,816.2／3,809.2 | 813.6／924.0 | 62.5／65.4 | 751.1 | 缺值 → 38 |
| JBHT | 10/24 | 年初至 09/30 | 8,902.470／8,940.856 | 1,292.674／1,165.520 | 596.363／641.083 | 696.311 | 缺值 → 59 |
| HWM | 10/30 | 年初至 09/30 | 6,084／5,539 | 1,230／818 | 329／219 | 901 | 8 → 8 |
| ADP | 10/31 | 財年首季至 09/30 | 5,175.2／4,832.7 | 642.3／824.4 | 46.7／58.8 | 595.6 | 缺值 → 22 |
| BA | 10/29 | 年初至 09/30 | 65,515／51,275 | −266／−8,630 | 1,986／1,582 | −2,252 | FCF 為負，排除 |

九份報表核對發現，**0/9** 有期間錯配。原標籤清單未涵蓋 **3/9** 的正確營收列（CPRT、J、JBHT）與 **2/9** 的正確 CAPEX 列（SNA、ADP）。AME、ITW 已由 2020 的含稅標籤轉為不含稅標籤，主表列仍可連接同一期間。SNA 保留含金融服務的合併營收，ADP 僅將現金流量表中的已核標準標籤納入局部取數。CPRT 的分部註解把 CAPEX 和收購合列。若錯用該列，本期 FCF 會低估 4.699 百萬美元。JBHT 的主表營收包含燃油附加費。 [AME](https://www.sec.gov/Archives/edgar/data/1037868/000103786825000077/ame-20250930.htm) · [ITW](https://www.sec.gov/Archives/edgar/data/49826/000004982625000057/itw-20250930.htm) · [CPRT](https://www.sec.gov/Archives/edgar/data/900075/000119312525291660/cprt-20251031.htm) · [SNA](https://www.sec.gov/Archives/edgar/data/91440/000009144025000081/sna-20250927.htm) · [ADP](https://www.sec.gov/Archives/edgar/data/8670/000000867025000047/adp-20250930.htm) · [JBHT](https://www.sec.gov/Archives/edgar/data/728535/000143774925031696/jbht20250930_10q.htm) · [HWM](https://www.sec.gov/Archives/edgar/data/4281/000162828025047584/hwm-20250930.htm) · [BA](https://www.sec.gov/Archives/edgar/data/12927/000162828025047023/ba-20250930.htm)

2025/J 的同申報營收以持續營運列報。CFO 為合併數，附註列出部分終止營運現金流組成，但未找到可直接拆出的完整 CFO。附註所列終止營運 CAPEX 為 0／13.067 百萬，當期仍有終止營運淨損與所得稅調整。原表合併 FCF 607.472 百萬保留為已觀測現金流，該列因範圍未匹配而無可排名 margin。2020/J 則獨立重現 −502.413 百萬，ECR 出售事業價款留在投資活動。 [2025 J 原件](https://www.sec.gov/Archives/edgar/data/52988/000162828025053316/jec-20250926.htm) · [2020 六檔報告](../us-2020-xli-six-sec-m-comparables-20261109/REPORT.md)

## 材料性與下一步

沿用原 M 的營收同比與 FCF margin 名次等權、正 FCF 資格和 ticker 同分決定。前五由 **PAYX、UBER、GE、TDG、ROL** 變為 **PAYX、UBER、TDG、GE、ROL**。價量合格與等權候選都是 78 檔，成交額對照維持 UBER。僅就九檔的財報對照更新，仍有 DAY、J、ODFL、URI 四筆不具混合完整輸入。本輪覆蓋一律屬 `PROXY_MIXED_DIAGNOSTIC`。正式 SIP 原始 OHLCV 關卡仍為 `NOT_PASSED`，未開封 2026。

六檔原本的 2020 XLI 驗證程式用既存檔重現完整輸出 SHA-256 `8790a400d57945943151ffef3db08d07f4c1dd24718c555ac3ca40866e7ad494`，保留 69/69 混合覆蓋與全部名次。2025 稽核分別用雜湊種子 17、71 重跑，輸出相同 SHA-256 `d980af36ed162284bdc0120503b3b8276b322ad5fd691243398e98c4d440fe2e`。 [機器可讀稽核](AUDIT.json)

**唯一下一步由 C_AIStock_11 負責。** 針對 2025/J 尋找決策前已公開且可調和的持續營運 CFO 與 CAPEX，確認同範圍的 margin 是否可計算。保持 2020 負 FCF 和 2025 合併正 FCF 各自可追溯。零資料費，沒有新帳戶回測或策略定版。

```powershell
python -m tools.audit_xli_sec_comparables
python -m tools.audit_xli_second_snapshot
python -m unittest discover -s tests
python tools/governance.py
```
