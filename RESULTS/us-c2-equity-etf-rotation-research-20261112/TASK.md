# us-c2-equity-etf-rotation-research-20261112

task_id: us-c2-equity-etf-rotation-research-20261112
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 61b98080112412282a7e694e25bbcbfb74db65d4
predecessor_task_id: us-c2-etf-core-selection-rotation-20261112
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_input_blob_sha: 3a8f5f9d3e291005916223c78d3846ece7b12541
predecessor_state_blob_sha: 852d8d808d6e4b1ed29fe06241560e3ed119b13c
predecessor_task_blob_sha: 5d8a592f9be34eab4777a24b627af223ad335493
predecessor_research_sha: e6732c8455d4d260a65a0c41d6421d177a4555e4
predecessor_ci_run_id: 43188565831
roadmap_reference_sha: 4f2c54b0ccee5ccf2257de6f43e2d9a1ef0cc4d3
spec_reference_sha: f3667316d2fa881eb14abfe393026519915cd39f
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0
roadmap_alignment_publisher_review: PASS_EQUITY_ONLY_C2_FULL_ACCOUNT

publication_status: PUBLISHED_NOT_ADMITTED
status: DECISION_READY_NEGATIVE
native_codex_started: false
writer: null
completion_sha: null
ci: NOT_RUN

- **預計交付**：股票與股票型ETF範圍內，ETF主體篩選×續抱輪動完整連續帳戶、條件交互與SPY／QQQ／SMH基準比較、逐年／風險／真實費用情境及明確候選或負結論。
- **Roadmap 對應**：最新股票及股票型ETF研究範圍與C2 ETF主體雙重驗收；前案21檔含BIL／IEF／TLT／GLD，不能視為新股票範圍績效。本單直接交符合新範圍的完整帳戶，並量化篩選、持有及市場防禦交互，非僅池清單。

## 發布者語意審核

PASS：依最新Roadmap及前案已確認結果，本單直接交完整帳戶和可驗收結論；固定INPUT見[INPUT](INPUT.md)，執行狀態見[STATE](STATE.md)。指定原Writer單線承接，本環境未取得原生受理，不可把發布稱已開始。

## 目標與範圍

使用者指示「004 收斂範圍只看股票和 etf, 其他不考慮」，並指示兩案派工。遵照現行SPEC：只研究個股與股票型ETF，ETF作主體，不強制固定股債或70/30；排除債券／國庫券ETF（BIL／IEF／TLT）、黃金／商品ETF（GLD）及其他非股票風險工具，現金保留交割及防禦餘額，不另買非股資產停泊。SOXX排除、無槓桿多頭主帳。股票與ETF允許參選，先以股票型ETF建立主體，再在資料足夠時研究個股衛星的增量；不是永遠禁止個股。原ON九股為條件式歷史對照，不作候選母體事後回填。

## C2矩陣與策略研究，一次交完整結論

1. 維持2016暖機、2017–2025、USD100000連續帳戶；2026封存。先建立歷史當時已上市且可交易的廣泛市場／科技／半導體／產業股票型ETF池，可復用上輪合法來源中的合格子池並以合法證據擴充，不能稱全市場或憑今日贏家回填；類股上市、退市／更名、來源缺失及分配／股利標清。混合或不明類型排除主池並明示。無法補齊整個歷史母體不阻止有明示限制的可比研究。
2. 在一致股票ETF母體、同引擎與費用下，將前案的有限動能／訊號變化選擇×季度續抱／排名緩衝／趨勢退出等持有方案配對復用或重跑，分離母體與機制影響；不得把舊混合21檔的10.94%直接說成新母體績效。對股票池增加必要有限機制以解決實證失效，按結果可自主修正或轉向，不能只複製前次負結果或無限窮舉；事前在同TASK登錄規則與範圍，釐清選誰、何時進退、持有多久、剩餘資金，以及G市場防禦／持有／輪動×選股交互。配對有／無G、慢換／原換及無擇時同池等權；保持回撤及總曝險／選股限制可解釋，防止將G損失或曝險差混稱選股優勢。長抱SPY、QQQ、SMH、同池等權、前案ON一併列；不事後挑弱基準。
3. 以完整帳戶而非單訊號說明輪動後相對續抱的實際交易、持有期與5／10／20／60交易日事件診斷（重疊樣本明示、非收益相加），核新增／錯過大漲、替換成本／失誤、趨勢防守、跌後再進，不能先假定賣掉贏家或績效原因。股票衛星只能在當時可投資母體與資料有支持時做有限配對增量，與ETF-only獨立標識，不能把現今九股事後當無偏母體。
4. 報告每套CAGR、逐年報酬、期末倍數、最大回撤與恢復、12／36月滾動、持股／產業／共同下跌集中、閒置資金與已交割買力、未成交、同股每日去重操作及實際票、周轉、逐項費用與成本壓力。逐筆盤前一批、每日15實際票、T+3／T+2／T+1適用日期和已確認買力，無未成交或未交割賣款提前使用，富邦公開費率分項及滑價／股息與稅按可核證據與敏感度，不稱個人實收。風險對照沿前案事前12%波動方法，但原始回報與同風險分開，最大回撤及用戶風險取捨透明，不保證勝基準。
5. 遵守v3.4兩路驗收（原始淨報酬／可交易同風險核心），2017–2025已多次曝光，不冒稱全新樣本外。依時間切分與過去資訊、交易成本與容量壓力、合理相鄰參數及小型交互驗穩健；未達保留負例，交直接持有ETF替代與最強可信候選。不拿2026調參或作本次績效。
6. 原C11唯一Writer／共享帳務計算者，先核前案終態與原thread在途，不另開Writer；原thread如本環境不可用需保持原生未受理，不假裝執行。前案input與已結案結果保留；完成新帳戶／因果資料／帳務核驗／必要測試／來源CI／推送遠端讀回後報結果。缺少的ETF原始價、退市、股利扣稅、實際滑價與個人費率按材料性標未認證，不因局部缺口停止其餘研究；不付費、不碰2026、券商實單、003／002、Library或正式排程，不自動Champion／LIVE。

單線理由：同一資料池與帳戶、矩陣和穩健性有先後依賴，交原C11；可有有界只讀獨立審查但不能雙Writer。普通決策自主繼續到完整比較，不用等一般Go；若現有合法資料根本無法形成可比帳戶，交最小受限成果與精確缺口。工單中記錄預計交付／Roadmap對應、來源、驗證、結果、下一步及接球人。

## 原生受理與事前比較

原 C11 原 thread 於 2026-11-12T13:39:09.446Z 受理固定 INPUT 5b9372393f83b8f48a2ee371a6eabf387b3adf44，turn 01a1cffb-d1e6-7741-9e6d-f69c7ec610d7，user receipt msg_01a1cffb-d236-7860-a7f8-383d7177bc57。前案已停止。單一 Writer；requested SOL_HIGH，實際本環境模型 gpt-6.1-terra，effort UNKNOWN。

先登錄有限配對：沿前案 3 個選擇×3 個持有機制，以相同歷史資料與帳務改用 17 個股票型 ETF；排除 BIL/IEF/TLT/GLD。另沿用同池等權、年度過去資料選模、月／半年／排名緩衝敏感度，5 種成本及 12% 風險帳戶。進一步獨立配對無 G 與 G，並依證據作有限調整。2016 暖機、2017–2025；2026 封存。逐筆帳戶、來源限制、既有 ETF 基準及 ON 作歷史對照；不將前案混合池績效冒稱本池結果。

## 計算與核帳

主矩陣176帳戶398112日，G／無G與季度／半年／排名緩衝配對120帳戶271440日；合計296帳戶669552日。主矩陣因果訊號、風險、現金及來源 hash PASS；G配對120帳戶、135720個12v帳戶日的因果風險及現金時鐘 PASS。184單元測試與治理檢查通過。

主情境最強原始配對 P_Q_halfyear_noG 年化17.10%、最大回撤 -32.02%；其12v年化9.45%、回撤 -19.59%，SMH原始30.18%，12v13.16%。主矩陣及配對最高同風險年化均低於SMH，兩路資格未達。前案ON僅歷史對照；新池無債券、商品及槓桿ETF。CI及推送讀回待完成。

## 結案

writer_stopped: true
ci: SUCCESS
ci_head_sha: 1296d5e39bc9e6f51ed637f93836f0a86689cc11
ci_run_id: 43230519700

296帳戶及669552帳戶日驗收，184測試通過；精確提交CI成功，遠端公開成果hash讀回通過。17檔股票型ETF代理資料的本輪策略未通過v3.4雙路資格；原C11停止本單，2026封存，不自動採納或LIVE。
