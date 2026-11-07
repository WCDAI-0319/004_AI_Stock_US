# 004 SEC 歷史 SIC 產業對照實證｜2017、2020、2023、2025

2026-11-07｜讀取研究，不修改正式選股／買賣模型。

## 結論

**已實證可由 SEC 申報時點取得歷史 SIC**。SEC Financial Statement Data Sets 的 `SUB` 表官方列出 `cik`、`name`、`sic`、`adsh`、`form`、`filed`、`accepted` 等欄；SEC 明載 `sic` 為「申報日期當時所指派」，不等於今天分類。官方 ZIP 從 2009 起，每季一包，含 2016 暖機至 2025。來源：
- https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets
- https://www.sec.gov/files/financial-statement-data-sets.pdf （第 4–6 頁 SUB schema，說明 `sic` 與 `accepted`）
- https://www.sec.gov/edgar/searchedgar/edgarzones.htm （申報原件標頭包含歷史 SIC）

**已核實 8 筆 SEC 原始 10-K 的跨四年樣本**，分別為 NVDA (CIK 0001045810，SIC 3674) 與 LLY (CIK 0000059478，SIC 2834)。詳見 [8 筆來源逐筆核對表](verified_8_filing_sic_observations.csv)。每列保留當年 SEC accession、申報受理時間 ET 和來源 URL。這不是從目前 SEC 公司首頁倒填歷史分類。

| 申報年 | NVDA SIC | LLY SIC | 已獨立讀到的 SEC 歷史原件 |
| --- | --- | --- | --- |
| 2017 | 3674 半導體 | 2834 製藥 | 2 |
| 2020 | 3674 半導體 | 2834 製藥 | 2 |
| 2023 | 3674 半導體 | 2834 製藥 | 2 |
| 2025 | 3674 半導體 | 2834 製藥 | 2 |

**注意：這 8 筆只是各年申報「受理後」的產業觀測；不能拿 2017-03 的申報去宣稱 2017-01-01 已可得。** 若建 2017 Q1 股票池，需要 2016 Q4 或更早已受理申報作起點，與後來申報串接。歷史 ticker NVDA / LLY 此處只是參考代號； SEC CIK 是公司身分，不證明每個歷史日的證券、股別、交易所、實際可成交資格。上市／退市／符號重用需外部 PIT security master。

## 真實執行邊界

- **SOURCE_SCHEMA_VERIFIED**：已閱讀 SEC 官方 `SUB` 欄位語意及 4 年 SEC ZIP 目錄/鏈接。
- **EIGHT_FILING_HEADERS_VERIFIED**：2 公司 × 4 年，各一筆 SEC 10-K 的 SIC、受理時間、CIK、accession。
- **ZIP_BULK_EXTRACTION_NOT_RUN**：本輪嘗試下載 SEC `2017q1.zip`、`2020q1.zip`，執行容器外連失敗；網頁可讀官方 ZIP 索引，但二進位 ZIP 沒有成功匯入。不得聲稱 SEC 全市場 `SUB` 已解析、涵蓋率已知、或每日有效區間已完成。
- **SYNTHETIC_SMOKE_PASS**：離線以自製縮小 `sub.txt` ZIP 驗證 parser 欄位、CIK、日期排序、SEC timestamp、沒有未來欄位與 SIC 空值，不等於真官方 ZIP 回測結果。
- **SEC_SCOPE_LIMITATION**：Financial Statement Data Sets 只包含支援該批 XBRL 且呈列財報的申報；不保證全市場普通股、非美發行人與 ADR、已退市者均完整；ETF 不是普通公司 SIC 分類。SEC `SIC` 是「申報時觀察」，不是確知的產業變更生效時間。還需要稽核 quarter/公司缺漏與報告修訂，記錄日期前可得性。

## 004 正確的對照表資料架構

1. **SEC SIC observation**：`CIK, accepted_at_et, SIC, accession, source_hash`，當時已申報的產業基礎，不以2026現況覆蓋。
2. **Security ID as-of**：歷史交易所 / FIGI/ISIN / 股別 / ticker / `valid_from`-`valid_to` / 停退市；須獨立來源證實，不能把 `CIK` 當 ticker。
3. **Category taxonomy**：SIC 對應穩定的 15–20 個粗產業（固定 mapping/version）；更細的 AI/資料中心/GLP-1/核能/太空等多主題標籤需要當時已公布之商業描述與證據日期，不能用後見之明。
4. **ETF own identity**：發行人、ETF benchmark/基礎類別、上市/清算、當期指數／持股來源；不從公司 `SIC` 硬塞 ETF。
5. **Ranking input**：只有類別母體、每期可交易成員與已公佈的財報完整度通過後才算 Top5；每個股票在30個 slot只占一個席位；10/8/6/4/2 是候選名額而非強制資金配置。
6. **PIT cutoff**：以 `accepted_at_et` 和下個可交易時間決定可用性，`period_end` 僅是財報統計期；若兩個 filing 之間 SIC 更改實際日期未知，標 `inferred_from_filings` 而非精確 SEC 有效日期。

## 立即可用的離線驗證入口

附工具 `CODE/build_sec_sic_asof.py` 的輸入為官網原始 ZIP（含 `sub.txt`）；它只做 filing-time SIC observation 與截止時間的最近有效觀測，保留歷史缺值，不自動宣告股票池或ETF資格。待合法取得四年官方 ZIP 後：

```bash
python CODE/build_sec_sic_asof.py --zip /path/2016q4.zip --zip /path/2017q1.zip --zip /path/2020q1.zip --zip /path/2023q1.zip --zip /path/2025q1.zip --asof "2025-03-31 16:00:00" --out /tmp/sec_sic_asof.csv
```

生產使用必須補齊每個觀測日之前的**完整連續季度序列**，上例只為展示參數和防前視；不能拿不連續 ZIP 的最後觀測稱作完整 PIT。正式測試要報四個年份各月股票和產業 coverage、歷史 ticker match、SIC switch、ETF coverage separately，未通過不得納入 Top5 交易研究。

## 下一個驗收

真正的主要缺口已從「找不到任何個股產業對照來源」收斂成 **(a) 取得官方季度 ZIP 並實算 coverage、(b) SIC/CIK 到歷史 ticker/上市股別的身份連結、(c) SEC SIC 不能描述投資主題與ETF**。應先由原 C_AIStock_11 用授權網路/官方下載入口處理 SEC `sub.txt` 的批量抽取，並獨立以交易所歷史 Security Master 補當期投資資格，不應重啟全美股 OHLCV 補洞。本研究不代表修改已發布且尚未被 native Codex 受理的主線工單。
