# us-pit-sector-30slot-20261107

task_id: us-pit-sector-30slot-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
status: RESEARCH_CHECKPOINT
publication_status: NATIVE_ACCEPTED
writer: C_AIStock_11
executor: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-curated-universe-trading-research-20261107
predecessor_status: RESEARCH_CHECKPOINT
predecessor_writer_stopped: true
task_path: RESULTS/us-pit-sector-30slot-20261107/TASK.md
report_path: RESULTS/us-pit-sector-30slot-20261107/REPORT.md
success_gate: PIT_TOP5_30SLOT_CANDIDATE_TABLES_READY
completion_sha: null
accepted_input_blob_sha: 76f669ab816f822efda937b54e91ab083d01f13c
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1b65c-09d3-7920-a151-105352310c67
native_turn_started_at: 2026-11-07T14:14:07Z
checkpoint_at: 2026-11-07T15:10:26Z
report_blob_sha: 34bd79d2b122ad7237260c301ded90fbc8ef51c5
formal_blocker: PIT_UNIVERSE_SOURCE_GAP
continuation_turn_id: 01a1b684-3f0f-7740-88af-0d1442d36575
continuation_started_at: 2026-11-07T14:58:02Z
proxy_quarter_tables_completed: 1

data_budget: NT$0

## 確定的使用者目標與 001 教訓

使用者已明確說明：004 不是只拿2026年所知的科技/生技贏家回測。先在**每個歷史時期從當時可知資訊**辨識強勢產業，再從各產業的頭部ETF與優質個股建立候選池，交由下游004每日研究買賣和部位。使用者提出**Top 5 類股，分配 10／8／6／4／2，共30個 slots**。使用者問年度/半年/每季是否太慢，本輪以先前討論的 **半年更換類股、每季更換該類別候選** 作首選對照規格，另比較年度和季度全更換，但**在實證前不把頻率/分數/股票定為正式最優**。

已實讀 001 `DATA/REQUESTS/DATA-REQ-D20-MONSTER50-PIT-REBUILD.md` 和 `DATA/D93_MONSTER50_SOURCE_TO_GENERATED_CLOSURE.md`。001曾使用半導體與非半導體類股營收排名，1.10～1.01 multiplier，但歷史類別有效區間、Type1 taxonomy、係數ledger及PIT公開時點有嚴重缺口，最終標`HISTORICAL_ONLY`。004 **只吸收先分產業、再選優質頭部的原理**；不直接搬當年的係數/靜態群組，也不替舊報告補假真相。

前任 `us-curated-universe-trading-research-20261107` 已在原生Codex執行24組2017-2025固定名單探索性回測，STATE=`RESEARCH_CHECKPOINT`、writer_stopped=true。該結果仍有效但不解決歷史候選選法；保留原INPUT、TASK、REPORT及本機回執，不重跑24組。這輪第一要務是資料身分→分類→Top5與30名額**實際歷史輸出**，不是重新做固定名單交易優化，也不是再掃全美股OHLCV來源。

## 第一關：產業／證券有效時間對照，必交可查明的coverage

1. **SEC歷史 SIC**：優先沿現有 `CODE/build_sec_sic_asof.py` 與 `RESULTS/us-sec-sic-pit-pilot-20261107/`。官方 `Financial Statement Data Sets` SEC 季度 ZIP 的 `SUB` 有 filing-time CIK/SIC/accepted；2016暖機～2025按實際 `accepted` 可用日處理，不能用財報期末、今天SIC或2026信息填2017。先真實下載至少2016 Q4、2017、2020、2023、2025相關季度原ZIP實算4年pilot；能合法批量再擴完整2016～2025，報下載bytes/hash、每季CIK數、SIC有效觀測/變更/缺失比。正式COVERAGE基數不只SUB有申報公司，要對選股研究母體的候選有分母，明列缺申報/海外ADR/退市等。
2. **SEC CIK ≠ 股票身分**：要將historical `ticker↔上市場所↔發行人CIK↔股別/ETF ID`按時間有效區間證實。可用歷史交易所證券名單、發行人舊10-K封面/交易所公告、過去已蒐證NYSE/SIP/SEC退市事件等合法免費來源，OpenFIGI僅輔助股別身分，不得把今日ticker/CIK mapping整段反填；FB/META、SIVB/SBNY、FISV/FI、代碼重用/併購和IPO須做正反例。無真歷史證據的分類可UNKNOWN，不自造。
3. **ETF獨立分類**：ETF沒有SEC公司SIC。以發行商日期明確的基金策略、index方法/當期投資產業/歷史成分或ETF公告，建立`ETF as-of theme/category`。同一ETF可以保留多重暴露標籤，但計算30名額時至多1個主類別/1個slot；廣泛跨產業QQQ/SPY等先做基準/另列跨產業而不冒稱半導體股票。QQQM/SGOV/NLR等只能從實際成立/上市日後入池，SPCX及2017-2025不適用的後上市標的不倒填。
4. **先用穩定產業骨架**：15～20個彼此相對可比的美股一般產業組別（從SEC SIC映射並記版號、反例），不足以精準區分AI、GLP-1、資料中心、太空時可加`theme_tags_asof`但證據必在決策時前發布；不要以今天商品敘述把2017全部改成AI。每個證券一個`primary_category_asof`、多個次主題標籤，但類別間不得重複佔名額。
5. 正式表至少包括：`research_asof,security_id,venue,ticker_asof,CIK,security_type,primary_category,theme_tags,source_url,source_date,available_at,valid_from,valid_to,pit_grade,missing_reason`；分類缺失列清楚UNKNOWN而不是默默丟掉影響排名的公司。對資產上市/退市、ETF總數/股票數分別報 coverage、可交易涵蓋率、重分類比例。承認SEC Financial Statement ZIP不提供全面Ticker與ETF；單源不能冒稱完整版。

## 第二關：實際 Top5 類股與 30-Slot 動態表

- **時間規則**：2017～2025九年，季度Q1/Q2/Q3/Q4共**36份季度候選表**。首個產業選擇以2016年終當時可用資訊；往後每年1月及7月更新Top5類別，每年1、4、7、10月初用上一完整交易日已可得信號更新該類別的個股/ETF；至少2017、2020、2023、2025四年各日期先真實重播。只有當時可交易/有身分證據的標的才能入選。
- **分類排名**：以可比15–20大類進行；初版試算`sector_rs_6_12m 40%`、`financial_growth_asof 35%`、`sector_breadth 25%`為先驗研究候選，不是使用者已正式核定最優值；缺財報的產業報可排名覆蓋與替代規格而非把缺失當0；統計跨產業ETF不參與財務平均，ETF可入該主類的30名額競爭。清楚定義等權/市值加權、產業內股票母體、退市與創新股處理與缺值門檻，不藉事後2026績效填入。
- **名額精確分配**：排名前五產業名額10/8/6/4/2；每類個股ETF按當時可以量化的quality、relative momentum、流動性和風險分層做候選排序，**名額不是買入權重**。每類合格不足則保留空缺（主結果不跨類補滿），另設「次順位產業遞補」為敏感度測試。任何個股/ETF去重，且先評估ETF與持股重疊。保存所有候選及未入選/缺資料的原因。
- **頻率交叉比較**：A年度產業+年度股票；B半年產業+半年股票；C每季產業+每季股票；D**半年產業+每季股票（主候選）**。先比較名單變化率、加入/退出數、資料品質、是否有足夠候選與暴露，再由下一階段同帳戶回測比較交易成本與績效，不能只用產業排名勝率替換成本後驗證。
- **每季度表**字段至少:`period,asof_at,rank,category,quota,slot_no,ticker_asof,security_id,type,issuer,score,financial_available_at,price_window_end,eligibility_reason,missing_data_flag,member_valid_from`；計類別rank表與全列候選／落選表，非只示例。每個季度嚴格沒有重覆ID、沒有超額slot、沒有下一期財報或上市前交易、沒有2026資訊；候選名單季內固定，**不表示季中不得賣出**。

## 與004買賣研究的連接

- 將30個slot視為「當季最多可買的清單」，不是每天必須持有30檔、不強制補滿、不指定固定資金配額。已持有但下季落選的資產，**交由下游Exit控制器決定處置**，不可季初機械強迫清倉且不計成本。
- 候選每季重算與daily BUY/ADD/HOLD/REDUCE/EXIT/REENTER分離。下一階段沿用先前24組研究，並檢驗選股/進出場的交互；這輪只在有真實表後做最小資料讀取和與信號入口 smoke test，不進行正式策略或Champion。
- 研究期間2017–2025，2016預備，2026留為freeze後獨立驗證。初始USD100000富邦公開費率情境仍作下游帳務，**這輪不是績效優化/真實交易/操作建議**。

## 驗收、輸出、停止標準

- 主結果必交 `RESULTS/us-pit-sector-30slot-20261107/REPORT.md`，`COVERAGE.csv`（實際分母、來源日期、歷史ticker及ETF coverage），`CATEGORY_ASOF.csv`（SEC/ETF/identity實證），`TOP5_CATEGORY_RANKS_2017_2025.csv`，`QUARTERLY_30_SLOTS_2017_2025.csv`，`CANDIDATE_ELIGIBILITY_AUDIT.csv`，可在repo重跑的source manifest/代碼與合成負例測試；如因本機受限不能公開原料或完整結果，repo保存非限制的結果/摘要與原料權利說明，明列本機重播入口與hash。對四個年份pilot真實填入標的，對未驗年份嚴格NULL而非虛構。
- **成功標記 `PIT_TOP5_30SLOT_CANDIDATE_TABLES_READY`** 只能在2017–2025按規則可重跑生成全部36期、有效身份分類與ETF對照/必要財報欄位經獨立抽核、時間窗與產業廣度具可辯護覆蓋、無後見偏差才成立。只完成SEC的8筆或合成代碼不是成功。
- 來源受限則在可驗範圍內先交四年份實際pilot（含可入/未入/缺資料及coverage），詳細列阻塞與合法免費替代。**不要無止境逐家找整個美股OHLCV**，不可藉修復非目標全市場原始價量延遲本案。確定免費無法建立完整PIT歷史身份或主題則明列 `PIT_UNIVERSE_SOURCE_GAP`，留下可重播子集，不假稱36表正式完成，也不以付費源/未授權帳戶偷偷補完。

## Agent分工建議（僅在原Codex宿主真有可重用且相容Agent時）

- 主Writer Coordinator：`C_AIStock_11`，唯一可改004文件/程式/狀態、核原生回執/哈希、交叉整合測試、統一報告。
- 唯讀helper-1：歷史SEC SIC/CIK與其他上市股別ticker身份（含退市/改碼與2017/2020/2023/2025負例），僅回傳可驗來源及建議表，不寫repo。
- 唯讀helper-2：ETF分類/上市與清算、跨類風險、類股排名與四頻率可行性，僅回傳可驗來源/缺漏，不寫repo。
- 實際讀宿主`list_agents`並驗閒置、原生模型profile、權限與映射後才可`followup_task`；沒有可信原生工具/可用Agent時由主Writer單線自行完成，不因分工形式停工、不為派工而重建子Agents。兩個只讀方向應避免各自重複下載/讀同一巨型ZIP；主Writer先提供已存在的指向及資料清單。

## 權限

已獲使用者Go授權研究與常規免費合法資料處理/下載及004 Repo程式編輯/測試/commit/push；不允許付費/信用卡/入金/真人KYC代填、不允許繞網站限制、洩漏private或受限源、外部正式下單、007/002/003 repo寫入、引用2026當作研究期、假稱策略已定版/自動LIVE。執行結束須`結果／下一步／接球人`，附Remote HEAD/原始來源與缺失；不得把GitHub派工當Codex原生開始。

原 Writer 已完成四個實際截面的第一關試驗，詳見 [報告](REPORT.md)。正式 36 季尚缺資料。

原 Writer 已完成 2017Q1 歷史大盤成分代理試算及 30 席，正式 36 季未驗收。
