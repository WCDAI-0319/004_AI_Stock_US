# us-c2-etf-core-stock-opportunity-defense-20261112

task_id: us-c2-etf-core-stock-opportunity-defense-20261112
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: ff5d45ed1ca5c332be4d6ee81577d9465ab4c178
predecessor_task_id: us-c2-equity-etf-rotation-research-20261112
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_input_blob_sha: 5b9372393f83b8f48a2ee371a6eabf387b3adf44
predecessor_state_blob_sha: ac4789b7d4422bd1c1407714874d4c865d1b635e
predecessor_task_blob_sha: fef213869d8d4402922a7ffe6476f0ee426a60f9
predecessor_research_sha: 1296d5e39bc9e6f51ed637f93836f0a86689cc11
predecessor_ci_run_id: 43230519700
roadmap_reference_sha: 4f2c54b0ccee5ccf2257de6f43e2d9a1ef0cc4d3
spec_reference_sha: f3667316d2fa881eb14abfe393026519915cd39f
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0
roadmap_alignment_publisher_review: PASS_C2_ETF_BASE_STOCK_EXCESS_OPPORTUNITY_AND_DEFENSE

publication_status: PUBLISHED_NOT_ADMITTED
status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
writer: null
completion_sha: null
ci: NOT_RUN

- **預計交付**：ETF基底＋有證據的個股進攻＋環境快速惡化防禦之完整美元連續帳戶，機會優勢與持倉變化警報配對、誤判／再進場及成本、原始／同風險三基準和可採或負結論。
- **Roadmap 對應**：C2美股核心／ETF雙路資格；上一輪股票型ETF最強原始17.10%仍低SMH30.18%，移除G雖提高收益但放大回撤。本單直接檢驗使用者提出的ETF底座、個股優勢與快速惡化切換能否改善收益風險，不再重跑相同ETF矩陣。

## 發布者審核

PASS：已讀最新Roadmap／SPEC及前案TASK／STATE，前案完成停止且source CI已核成功。本單直接交當前主線完整帳戶與可驗收增量／負結論；使用者已授權此新研究方向與兩案派工。固定規格：[INPUT](INPUT.md)，狀態：[STATE](STATE.md)，原Writer唯一接球。以下為執行範圍，不另建Plan或registry。

## 使用者需求與投資範圍

依使用者本輪「以這版出發，然後把零零三跟零零四的下一步派出去」，承接已討論004方向：ETF為長期基底，只有當時可得資料支持個股的**相對ETF、扣成本後優勢**夠明確，才增加個股；無機會時留在合格股票型ETF。環境快速惡化時，減少高風險個股／集中曝險，切到經驗上較穩定且符合當時資格的股票型ETF；必要時保留現金，不能假設所有ETF都避險。無固定70/30、不強制滿倉或永久九股池；個股可為機會部位，ETF主力地位及其具體研究預算需事前透明，不用事後把主要個股帳改稱ETF核心。

只用股票／股票型ETF，排除BIL／IEF／TLT、GLD／商品、槓桿／反向及SOXX；現金用於交割、防禦與缺乏機會，不新增債券／商品停泊。SPY／QQQ／SMH各有風險，不能把SMH當安全停泊。004自己原生資料／費率／股利／USD帳務；003／002只參考治理方法，不帶入台股資料、原策略參數、GIM或帳戶回執。

## A：ETF基底與個股優勢必須有事前可計算的定義

精確復用上一輪可核股票型ETF、三基準及原始／風險匹配結果作對照。基底可以低換手單一或少數合格ETF，穩定性用過去可得波動／下跌風險／相關／集中等條件定義，不拿事後整段低回撤挑基金；不能把名義不同產業當天然分散。ETF選擇與風險預算須事前定義且可交易、計費，沒有合格者現金而非強買。

個股池從004合法且有歷史時點支持的母體形成，保留上市／退出／缺資料及存活偏誤，不能以現今九股或全期贏家回填當年可選池。資料不足時先做受限可比母體並公開限制，不能強稱全市場或放棄整個研究。

用少量動能水準／動能變化／可用基本面及市場狀態，定義個股相對ETF的機會門檻。先以過往可得分段／滾動資料校準，在用於決策的時間點前固定，納入摩擦、估計誤差與優勢持續性；若不能可靠校準未來收益率，可用可重現的相對強弱／勝出頻率及保守緩衝作研究代理，但明示不是已知預期報酬／不保證獲利。持有與預測窗口由C11依機制做少量預先宣告，不重掃全參數或按年挑winner。換入個股須勝過當下可持ETF的成本後替代，不只挑池內相對第一名。

## B：環境與自身持倉的變化／加速度

以盤前前一已完成session持倉及過去來源，觀察持股下跌廣度／惡化速度、前期權重加權的短期跌勢與相對ETF基準弱化、個股與ETF共跌／相關升高，必要市場變化作交叉；分水準與變化率，區分少數個股事件、整體機會退潮與市場集體惡化。固定前期觀察籃子或分解成分變動，不能藉賣出輸家／新買強股製造訊號恢復；缺價／空倉／持股不足為UNKNOWN，恢復條件不只依自己已清掉的股票。

當警報出現，動作可包含暫停個股新增、減少個股風險額度、換向相對穩定且仍合格的股票型ETF／降低總曝險。個股轉ETF僅可能降低集中風險，系統性股票下跌仍可能損失；ETF也不合格時准許現金，不暗中改投非股資產。明列減碼、順序、比例與恢復／再進場，反覆切換成本及錯過反彈實算，原G與新警報的疊加或替代標清，不能雙重防禦後冒稱訊號選股增益。

## C：少量交叉實驗、完整帳戶後才能判斷

先在同TASK事前登錄有界機制矩陣；至少ETF-only基底、ETF＋個股（機會門檻開／對照）、ETF＋個股加持倉惡化防禦，及必要市場變化／持倉變化單獨與合併配對。用相同母體、配置與成本拆出機會選擇、配置／曝險、防禦／重入主效應與必要交互；不把前輪17檔ETF矩陣換名重跑，不用改池與改規則的混合差異當單因素。有限相鄰設定與時間先後驗證後交最強完整帳或有證據負結論，不無限掃參直到成功。

每候選獨立2017–2025 USD100000連續現金帳戶：個股／ETF切換改變股數／現金／交割與下一次警報，必須依**各候選自己的當時持倉**動態完整重跑，不能把基準持股訊號當共同真實訊號。2016暖機，盤前一次一批、每日15實際票、各期T+3／T+2／T+1、已確認已交割買力、不預用當日未成交賣款；個股轉ETF亦受券商可用買力與交易延遲限制。逐票富邦佣金／最低額／規費、價差滑價／容量／權益扣繳按已有證據／壓力分報；調整價代理不重加股息或虛構個人實收。

交逐年及全期CAGR／倍數、MDD／尾部／恢復、12／36月滾動、集中／共跌、股票ETF各自收益與費用、真實模型持有／換手、警報誤判、原個股續抱反事實診斷／未成交／重入延遲／錯過大行情、閒置／防禦／交割現金、三固定ETF SPY／QQQ／SMH同引擎原始及同風險表。換入事件未來報酬只診斷，不可相加當策略收益。原ON僅歷史條件對照。

沿v3.4兩條資格（原始報酬／可交易同風險優勢）與事前風險預算驗收；不因ETF穩定就自動通過，不用事後全期波動倒推槓桿或以較低成本代替主結果。歷史反覆看過不是新OOS。2026繼續封存，不用作任何本單研究或選參；未核資料只限制受影響正式宣稱，材料性查證優先而非全資料考古。

## 受理、驗收與停止

原C11唯一Writer／共享帳務計算者，前案Git已結案停止，宿主即時狀態UNKNOWN；收到後先核在途並保存固定INPUT受理SHA與真回執、配置。本單requested L3 SOL_HIGH；前案observed terra非本單已觀測配置，不能自動回填或冒稱更換。原thread無可用原生工具保持BLOCKED_NATIVE，不另建替代Writer。自主走完有限研究、必要修正／測試、因果PIT／現金／費稅／交割／交易重建核帳、source CI及推送讀回，再同TASK結案，不停在普通Go或訊號盤點。

已完成前案、固定INPUT／Freeze／帳戶不回寫；前案中央STATE原文快照隨本單保存。程式及報告只寫004，raw及大量帳本DATA/local；不付費、不寫003／002／Library／排程、不Champion／LIVE或實單。若資料根本不足以構成可靠個股優勢，交受限ETF主體、優勢不可辨識證據及完整對照，不硬選股票。

| 工作包／依賴 | 接球 | 交付 |
|---|---|---|
| 母體／ETF基底／機會門檻 | 原C11 | 時點資格／合法來源／有界事前協定 |
| 持倉與市場變化警報 | 同C11 | 缺值／空倉／成分影響／恢復規則 |
| 交叉完整帳戶，依賴前兩項 | 同C11 | 各候選自己的持倉回授／資金連續 |
| 穩健性與驗收，依賴主帳 | 同C11 | 三基準雙資格／費用／原始與同風險／source CI／推薦或負結論 |

本案建議單線：共享資料及帳務相依；可與003由各自原Writer獨立執行，不共享策略、資料或現金。預估tokens／牆鐘UNKNOWN；普通修正自主完成，不升L6。

## 原生狀態

Git發布不代表受理；本環境無原thread直接啟動工具，不另開同名Writer。接手後在本TASK記accepted INPUT blob／回執／配置／結果，做到底至具體結論或外部阻塞。
