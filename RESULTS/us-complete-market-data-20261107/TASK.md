# us-complete-market-data-20261107

task_id: us-complete-market-data-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
status: BLOCKED
publication_status: PUBLISHED_REMOTE_MATCH
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
accepted_input_blob_sha: 0ff442077bf8c1b47b1ee8d617849dc5e1a6e86a
accepted_at: 2026-11-07T05:34:39Z
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
predecessor: us-pit-universe-gap-reconciliation-20261107 (COMPLETE; writer_stopped=true)
report_path: RESULTS/us-complete-market-data-20261107/REPORT.md
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
completion_sha: null
report_blob_sha: e5fc0ce19d3b6903ab924a99921728cef76c5a71
checkpoint_at: 2026-11-07T08:56:23Z
full_universe_research_ready: false
formal_blocker: FULL_PERIOD_PIT_LISTINGS_AND_AUTHORIZED_RAW_SIP_OHLCV_UNAVAILABLE
ci: PASS
ci_sha: 92dde03235fb39077f06841b4d02f7cb2473873c
ci_run_id: 42344924827
checkpoint_sha: 92dde03235fb39077f06841b4d02f7cb2473873c

## 本輪檢查點

原 C_AIStock_11 受理並完成來源實測及本機可重播證據庫。按原任務保留未達標狀態。已驗 391,199 筆名錄觀測、76,736 筆 CTA 摘要、78 則 UTP 交易狀態，及 734 檔既有缺列的 DoltHub 正量候選。候選行情未准入。全期盤前名錄、穩定識別與生命週期，以及可合法取得且能獨立核對的 A/B/C 未調整日線仍待補。相容新來源到位後沿原工單續接。詳見 [報告](REPORT.md)。

本輪沿原工單核對 Massive 的全期資料規格及使用條款，並完成實機樣本驗收入口。瀏覽器導至註冊，本機無憑證，2017 歷史價量回 HTTP 401。先由有效帳戶開通全期權利，之後用此入口實測並接續全市場驗收。

最新指示限用免費來源。已取得 EODHD 四檔共 10,056 筆日線、OpenFIGI 六檔識別對照、Tiingo 目錄及 Alpha Vantage 官方歷史退市樣本。口徑和可用範圍見報告，正式全期資料尚未准入。

已取得免費金鑰並核對 12 個歷史日期。Alpha Vantage 可補候選名單，歷史原代號與退市前股票池仍須由官方來源補證。詳見報告的實測結果。

已建立 SEC 2016–2025 退市申報索引，核對 120 個月、9,051 筆申報。另核對 Nasdaq 四個月的綜合成交量及三檔候選日線。這些補證未能重建全期每日可投資名單，未調整綜合價量仍待合法免費來源。

## 使用者最終目標（唯一驗收）

**「004 美股研究資料建立結束，可以正式開始 2017–2025 每日全市場動能／成交量／均線選股研究」。** 使用者不接受再把資料源查詢、單一檔案下載、部分年份、827筆分類、少量ETF或「restricted universe」視為整件完成，不要每處理一個缺口就結束工單要求重新 GO。此為同一長任務：自行盤點、取用合法免費來源、建置、修復、核對、再次尋找補源、直到完整研究資料就緒；內部可多個 bounded 工作包並在原 task 保存 checkpoint，但不以 checkpoint 結案或重開同級代理。

**研究股票池範圍**：2016 暖機、2017–2025 各美股交易日，NYSE、NYSE American、Nasdaq、NYSE Arca 等美國主要上市市場，以明確且可回溯的規則決定普通股、可投資 ADR、ETF；保留上市／下市／改碼／合併／停牌／成交限制、證券種類及穩定 security identity。不得只用當前存活股、當代指數成分或 Stooq 已出現股來構造「完整」分母；不把優先股、權證、OTC、非目標證券當成漏股。可採經證據證明的等價來源及合法組合，不限單一 provider。2017–2025 全日期以來源支撐的「當日可投資證券池」為核心；價格/成交量和已到當時決策時間的資訊分開建模。

## 已有成果，必須復用，不要重做

- Stooq 官方 ZIP `DATA/local/us-stooq-browser-acquisition-20261107/d_us_txt.zip` 已取得；627,243,934 bytes、SHA256 `cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8`；2016–2025 共16,297,831個日線記錄，13,368資料檔；調整價（非一致未調整成交價）、退市缺口，個人非商用授權範圍，不得轉存 Git。
- 2025-09-18 CTA A/B 名錄 6,156 vs Stooq 有效同日代號 5,329；827差集已分類 763有正量但 Stooq缺同日日線、3有證據的代號別名、2格式候選、59 UNKNOWN；免費Kibot訪客資料僅評估，不是正式授權的全市場解法。
- CTA 正量單日精確 match 2017-01-03 2,446/4,472、2020-01-02 3,073/4,685、2025-09-18 5,327/6,103；Tape C不同日期有部分官方樣本。單日symbol match ≠完整普通股覆蓋率；穩定證券身份、逐日分母、存活者偏差未驗。
- 先讀原 `RESULTS/us-stooq-browser-acquisition-20261107/REPORT.md`、`RESULTS/us-pit-universe-gap-reconciliation-20261107/REPORT.md`、前案受限本機原件/manifest 與當前 DATA 授權政策，原工具 `check_stooq_archive.py`、`reconcile_us_universe.py` 精確復用。不重下載628MB、不重新驗已通過 CRC、不重跑相同 QQQ/SPY 代理研究。

## 自主執行範圍：從缺口到可研究資料庫，不是新的小研究案

1. **先定義歷史母體與可交易性**：按各交易所／類型使用合法免費的當時名單、官方目錄、公告、可重建的 listing/delisting/alias/daily status。建 `security_master`：stable_id、symbol、exchange、type、first/last eligible、有效期間、事件、source/first-available-at、confidence；ETF/ADR分報。用上市/下市事件填 daily universe，不以當天有成交才定是否上市；必須排除停牌不可交易卻有錯位報價的情況。
2. **搜集／補齊真正缺口**：對 2017/2020/2025 和擴展至逐年、逐日，交叉比 Stooq 與官方 A/B/C 及獨立價格源；對大量真正缺失標的，優先能**免費合法整包/大量批次**取得且有歷史退市記錄的替代來源。不可把 Tiingo免費版500 symbols/月當作「全市場已補完」。允許正常瀏覽器、免費下載、API、官方公開檔、GitHub/archive（但核上游轉授權，不能假設重新發布 = 授權）。若來源有日數、調整口徑、歷史身份問題，建立清楚的 field-level provenance、缺口治理、轉換/來源切換規則，繼續下個替代來源。分人工作業最少，授權由本工單在原有合法界線內自主處理。
3. **把價量變成可用於動能／均線／量能選股的資料**：生成可重現的日期×stable security identity 面板、原始/調整價格欄位分離，對拆股/配息/合併/現金退市按時序、在研究決策時間可得的版本正確處理；不能用事後調整後價當未調整成交價、不重複計股利。關鍵日有缺價/零量/休市/新股暖機等有明確狀態，不用零值替代未知。若只需技術特徵，應先完成 feature-level-safe 定義，但不能用未覆蓋的 universe 自稱全市場。
4. **量化並修復偏差**：按年/交易所/證券類型及上市、改碼、停牌、退市生存狀態，核 eligible-security-days、bar-days、缺失數、缺失原因及 *possible omitted winners/losers*。不同日期精確代號匹配、stable ID 對映及實際可成交代理分報；對重大缺口量化哪些足以改變 top momentum/volume 排名、交易篩選、長期淨值。沒有可信分母不可自行宣稱接近100%。對有影響候選實際免費補源並重算，不只列 URL。
5. **驗證真正可啟動策略研究**：提供可重播 `DATA/local` 合規資料組、schema/manifest/hash、sample read query、日交易池數量、OHLCV量價單位、沒有前視的動能／均線／成交量特徵、數個日期/退市/拆股的單元與對帳測試。研究期2017–2025、2016只暖機；2026及以後資料不進特徵、排名、調參。驗收資料可支援從當時全市場中篩選、滾動持有/退出和公平比較，而非拿單純存活股執行示範回測。交付 `REPORT.md`、必要的真正代碼/測試、各年/各交易所 coverage summary 及所有不會扭曲研究的剩餘明確限制；不需要等個人歷史佣金完全核實才完成**資料庫準備**（USD/Fubon成本後續策略引擎使用已標示情境）。

## 完成標準：只有一個可以宣告成功的終點

**DATA_READY_FOR_FULL_UNIVERSE_RESEARCH**：能以合法免費資料和可驗證每日 eligibility＋身份＋價量面板，實際完成2017–2025 全期間全市場候選選股的資料讀取；IPO/退市/更名/停牌/權益都按可用來源保留或有可證不影響研究比較的狹窄缺口；逐市場/年度覆蓋與可回溯證據充分，不能靠排除沒有資料的股票來提高比率；資料口徑不致讓動能/成交量/均線訊號產生系統性存活者偏差。實測前後幾個真正歷史日期並有無前視及重現測試，附完整可檢視的讀取入口及資料身份。無上述證據不可宣稱 READY 或 COMPLETE，即使先完成某來源 ZIP、局部歷史截面或 k 個程式。

這不是要求每個日線/每筆公司行動都有完美零誤差；真實剩餘的少量非重大缺口需以預先固定、可核實的定義分類/敏感度證明不影響選股的可比性。資料授權僅容本機個人研究的來源，不可對外再散布。

## 自主權、工作節奏與僅限真正外部阻擋的中斷

- **不逐步請 GO，不用每個小缺口結案**。原 Codex C_AIStock_11 保持同一個有唯一 writer 的長任務，自己規劃合法資料源與必要工程、測試/修正/替代、可獨立交付工作與報告；每批 checkpoint 留同 TASK。可用既有 idle 且適任 Agent 分擔最多2項不互相寫入的唯讀來源調查，由唯一 Writer 整合；是否分派按依賴/成本，不建重複 Agent。不能誤用背景執行承諾：宿主中斷時保存 checkpoint，後續需原生 continuation 才能繼續。
- 用户表示給執行團隊完整合法研究授權：可免費依法瀏覽、下載、校驗、整理、建研究資料管線、修改 004 專案範圍內程式/合成測試/報告；**不授權付費、購買資料、訂閱、綁信用卡、身份冒用、繞過驗證/授權/速率、外洩受限原檔、實盤券商交易、跨Repo股票資料匯入、2026研究、Champion/Freeze/LIVE**。既有風險和資料來源條款仍必須遵守。必要人工 CAPTCHA 依法在官網完成，不透過程式繞過；無人可操作時記來源特定等待並處理其它來源。
- 每次候選失敗須保存新證據與原因並切換下一條可行來源／拼接方法，避免一直停在單一 URL 或一次 ZIP。研究所需資料不可被「license 未核」自動假設可用；若只有付費資料、官方不可取得/條款禁止，應保留已試證據與**精確不可解的剩餘缺口**，而不是假裝達標。使用者只要資料真的建好，未達標的內部 checkpoint 不當作成功。
- 報告採同 `RESULTS/us-complete-market-data-20261107/` 原 TASK 和 REPORT 增量，不建立一串新的資料驗收主 TASK。已完成前案 immutable，GitHub 004 本 Repo 單 Writer。只在資料實際準備好後同步 STATE/TASK/Report、source commit/CI 成果，把 `DATA_READY_FOR_FULL_UNIVERSE_RESEARCH` 和真實 coverage 寫清楚。需要非可授權事項才回本主對話作阻擋決策，不做週期式小問題詢問。
