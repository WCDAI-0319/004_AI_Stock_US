# 來源與時點

| 輸入 | 採用及時點 |
| --- | --- |
| SPY、HYG、IEF、XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY | 前案核對的 Stooq 私人研究快照。觸發只讀已完成的前一交易日收盤及更早歷史，各價格序列按交易日對齊。依整檔 SHA 凍結，本機保存原始檔與日訊號。使用既有調整價格代理，缺乏當日價格版本及完整調整因子。 [前案來源判定](../us-stooq-browser-acquisition-20261107/REPORT.md) |
| 信用市場 | HYG／IEF 前收比率的五日報酬。HYG 是美元高收益公司債，IEF 是 7–10 年美國公債；兩者有不同利率敏感度，代理還會受流動性和除息影響。兩檔只讀收盤作訊號，核准持倉與原風險帳維持不變。 [HYG](https://www.ishares.com/us/products/239565/ishares-iboxx-high-yield-corporate-bond-etf-hyg) · [IEF](https://www.ishares.com/us/products/239456/ishares-7-10-year-treasury-bond-etf) |
| VIX | 沿用舊工單保存且指紋相符的 2016–2025 Cboe 日收盤轉載快照。VIX 跟隨 Cboe 的觀測日，收盤訊號只供下一股票交易日盤前使用。額外指數發布時刻差異由跨日執行隔開。 [Cboe 歷史行情](https://www.cboe.com/tradable-products/vix/vix-historical-data/) · [原始檔指紋](../us-gim-satellite-defense-matched-20261108/SOURCES.json) |
| 帳務 | 兩份固定配置及基準的原帳資料、前案兩成本原始 75% 回補帳、固定股票預算比較、同一利息、交割日與資金限制。原始 NAV／成交帳及新帳 SHA 見 METRICS。 [原級配置](../us-lly-cap-equity-exposure-cash-20261121/REPORT.md) · [固定股票預算](../us-fixed-equity-budget-frontier-20261122/REPORT.md) |

ICE 高收益利差有歷史可見性與原始資料授權缺口。Chicago Fed 信用子指數是週頻且會修訂。OFR 日指數在 2017 年 10 月才公開，事後也修訂了部分已發布的資料。這三個候選均未列為日頻信用觸發來源。 [FRED／ICE](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) · [ALFRED](https://alfred.stlouisfed.org/series?seid=BAMLH0A0HYM2) · [FRED 使用條款](https://fred.stlouisfed.org/legal/) · [Chicago Fed 發布時點](https://www.chicagofed.org/research/data/nfci/current-data) · [OFR 公布與修訂](https://www.financialresearch.gov/financial-stress-index/)
