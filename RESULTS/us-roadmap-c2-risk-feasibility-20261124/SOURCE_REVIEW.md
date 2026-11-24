# 歷史原價、權益與樣本外清冊

## 配對差距與權益材料性

- **開盤。** SPY 兩套評估來源在 2,513 個配對日的開盤相對前收差，中位數 0.91 bps，最大 95.19 bps，超過 20 bps 有 7 日。2020 年疫情波動日確實在異常日期。年度季調與衛星對 SPY 的實現年波動差分別為 −1.505／−2.142 個百分點，獨立行情為 −1.522／−2.106。月度失準、週度通過在兩套來源一致。獨立行情採開收已全調整的同尺度序列，沒有券商開盤撮合或真實成交證明。 [原始來源評估](../us-roadmap-c2-longrun-spec-20261123/SOURCE_EVALUATION.json) · [本次完整帳回執](REPLAY_RECEIPTS.json)
- **SPY／QQQ。** State Street 的 SPY CUSIP 78462F103 分配表在 2016–2025 有 40 筆，Invesco 的 QQQ 2020–2025 有 25 筆。兩個本機原件的 SHA 均符合既有 manifest。SPY 保持固定股數和歷史訊號，按該帳每筆除息權益試減毛額 30%，年度 SPY 實現年波動實測只增加 0.014 個百分點，數學上限 0.242 點；新週度 SPY 增加 0.010 點，上限 0.223 點。此為固定決策的單日稅拖比較，券商稅率、正式現金帳、買力與逐筆成交仍須另證。QQQ 2017–2019 權益尚未收錄。 [來源 manifest](../../DATA/SOURCE_MANIFEST.json) · [State Street 原件](https://www.ssga.com/library-content/products/fund-data/etfs/us/spdr-etf-historical-distributions.xlsx) · [敏感度核帳與原件指紋](SOURCE_IDENTITY.json)
- **BNTX。** 每 1 ADS 對 1 普通股，2022-06-02 除息、06-03 登記、06-17 ADS 支付，原每股 EUR 2。DTC 載標準初扣 26.375%，發行人另列特定託管鏈的補扣與退款。OCC 初步美元估計的發放日期與較後發行人及 DTC 記錄不同，只採後者作付款日期依據。用比初步美元毛額更寬的 USD 2.20，依除息前原價與代理尺度換算原股，固定持股扣除一日分派，原兩個候選的全期年波動變化上限為 0.042／0.046 個百分點，新週度候選為 0.037／0.057 點。這筆權益不足以解釋舊 SPY 差距，個人 USD 實收、退款及可用日期保留 UNKNOWN。 [BioNTech 分配資訊](https://investors.biontech.de/stock-information/information-dividend) · [DTC 通知](https://www.dtcc.com/Globals/PDFs/2022/August/24/17280-22) · [OCC 初步通知](https://infomemo.theocc.com/infomemos?number=50501) · [固定持倉敏感度](SOURCE_IDENTITY.json)
- **SMH。** 2023-05-05 開盤 2 比 1 拆股，CUSIP 沿原。VanEck 2022 當期分配為每當時一股 USD 2.4010，現行歷史表改為拆股後每股 USD 1.2005。2017–2022 當期每股毛分配為 1.3960、1.6380、2.1222、1.5022、1.5733、2.4010 美元。2021 拆股後精確等值 USD 0.78665，現表呈現 0.7867。同一歷史帳要按同一尺度重建股數與權益，採全調整行情的評估帳不再另加該現金。Kibot 訪客「拆股調整」回覆在該日與 raw 同有斷點，SIP 原價和券商現金鏈未取得。 [VanEck 拆股](https://www.vaneck.com/us/en/press-releases/smh-vaneck-semiconductor-etf-share-split-press-release.pdf) · [2021 分配原件](https://www.vaneck.com/us/en/vaneck-etfs-2021-yearend-distributions-fixed-income-and-equity.pdf) · [2022 分配原件](https://www.vaneck.com/us/en/vaneck-etfs-2022-yearend-dividends-distributions.pdf) · [現行分配表](https://www.vaneck.com/us/en/investments/semiconductor-etf-smh#distributions)

## 零預算來源與正式鎖定

Alpaca Basic 歷史起於 2016。美國官方 FAQ 指已認證的免費帳號可查結束時間早於 15 分鐘的 SIP 歷史。本單匿名對 SPY 2016-01-04 的 SIP、raw、原代號測試取得 HTTP 401，現執行環境無可用 API 金鑰對。要證實這條零費用來源，仍須合法已認證下載、全期間與核准標的覆蓋、原始權益、正常時段成交及指定開收盤口徑驗證。Alpaca 的日線成交條件可略過 official open／close 更新價格，並含部分延長時段成交量，不直接等同正常時段開盤和 ADV。Kibot Guest 條款維持內部評估用途。 [本機存取回執](ALPACA_ACCESS_RECEIPT.json) · [Alpaca 美國行情 FAQ](https://docs.alpaca.markets/us/docs/market-data-faq) · [歷史 raw 定義](https://docs.alpaca.markets/us/reference/stockbarsingle-1) · [Alpaca 使用條款](https://files.alpaca.markets/disclosures/library/TermsAndConditions.pdf) · [Kibot Guest](https://www.kibot.com/api/api-overview.html) · [Kibot 授權](https://www.kibot.com/license.html)

C3 可保存候選與程式指紋。正式鎖定仍缺相應未調整歷史 OHLCV、指定正常時段可執行價格及成交量、當時證券身分與公司權益的完整鏈、適用費稅與券商可用款證據。這些是在候選實際曝險與後段優勢範圍內具名的資料依賴。 [資料可信度](../../DATA/PROJECT_DATA_TRUST_POLICY.md) · [C3 準備清冊](C3_PREPARATION.json)

## 2026 日期和資料身分

前案 Stooq 原件 SHA 與今日核對相同。既有股名日期索引覆蓋 SPY 與七個合格歷史標的 2026-01-02 至 11-06 共 214 筆，SPCX 自 06-12 至 11-06 有 103 筆。前案 Kibot 事件回執最後日期為 11-20，已列 11-02 至 11-20 事件曝光。兩份身分及既有曝光照清冊保存。本次未開 2026 價格欄或估值。正式全樣本仍缺其餘交易日期、有授權的原價量及權益／存取證據，狀態為 `NOT_SEALED`。 [本次身份回核](SOURCE_IDENTITY.json) · [原封存清冊](../us-roadmap-c2-longrun-spec-20261123/SEAL_INVENTORY.json) · [封存政策](../../DATA/2026_SEAL_POLICY.md)
