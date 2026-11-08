# 004 C1 事前登錄｜G風險減碼資金停泊：現金 vs BIL vs SHY

task_id: us-c1-g-defensive-parking-carry-matched-20261109
preregistration_status: FROZEN_BEFORE_NEW_ACCOUNT_OUTCOMES
roadmap_stage: C1
research_window: 2017-2025
warmup: 2016
holdout: 2026_SEALED
capital_usd: 100000
normal_allocation: CORE_QQQ_70_SATELLITE_XLK_XLI_XLU_10_EACH
decision_module: G_MARKET_RISK
not_Trading_signal: true
not_model_adoption: true

## 證據與假說
前案 `us-c1-g-core-etf-sleeve-priority-matched-20261109`：70/30無G長抱19.29% CAGR、同燈號等比例減碼留現金17.54%（均為EXPLORATORY_PROXY）；風險燈號100%/87.5%/75%，22次防禦窗口，且未能勝過長抱。其他G退出/再進場、I固定20日、原M完整111檔已作負研究／關閉，不重開。
H1：在**完全相同G股票曝險上限**下，將G減碼所留的現金投資到合法短久期債券ETF（BIL）可產生防禦期利息收益，扣交易費、交割買回延遲與利率/價差後提高CAGR，不額外損害MDD。SHY是預先固定的較長久期對照，用來識別利率風險；不是事後多商品掃描。
H0：停泊資金比例及持有期太小、券商交易成本與再入交割拖累過大，BIL/SHY不優於零收益現金G，也不改善對無G長抱的巨大複利落差。不得為追50%重選燈號、窗口、債券或股市比重。

## 正式歷史身分與資料
固定BIL（State Street SPDR Bloomberg 1-3 Month T-Bill ETF，2007-05-25起；官方 https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil）與SHY（iShares 1-3 Year Treasury Bond ETF，2002-07-22起；SEC https://www.sec.gov/Archives/edgar/data/886982/000156459021058226/gs-424b2.htm），上市前不持有；二者2017已上市，但**完整合法歷史可回放行情及配息口徑需C11在跑研究前驗真資料**。不以SGOV代替2017–2019（SGOV較晚上市）；不事後換在回測中贏的標的。
原股票與ETF資料優先沿 `DATA/local/us-stooq-browser-acquisition-20261107/d_us_txt.zip` 及既有 `tools/replay_g_etf_priority.py`、先前相同G路徑hash，唯一新的市場行情是BIL和SHY的歷史代理。先核2016暖機與2017–2025逐日交易日、open/close、拆股/分配、原價vs調價語意、授權/來源SHA。調整全報酬價格若含配息再投資，不能再次入帳分配；若是未調價價格，必須在有公告原件/日期時分項建股息/稅後敏感度。不得將調價股利冒充實際已交割現金、也不得把ETF推定為無本金風險。富邦個人實際稅負及券商現金利息UNKNOWN，列限制。
如果BIL/SHY皆無合法可重播的2017–2025日線，先以既有合法FRED 3月國庫券利率（`DTB3`）做**僅可比較的合成現金利息反事實**，明確 UNTRADEABLE_DIAGNOSTIC，並交對股票敞口相同下年度NAV/成本機會界限；不得把合成利息說成BIL/SHY可成交淨報酬、不得新付費/申請帳戶/重試已遭拒資料來源。若完整真ETF至少有一支可核，執行相應合法多年帳戶，另一保留SOURCE_LIMITED且以資本預算材料性界線解釋。

## 主比較事前固定
A：「無G」100%股票70%QQQ＋XLK/XLI/XLU各10%，固定原季檢；G-0：「G+現金」採前案G等比例縮全部股票，不計現金利息；G-B：「G+BIL」同一已鎖G equity-cap狀態，減碼剩餘資金於**已交割現金可用後**才買BIL；G-S：「G+SHY」以同樣方式停泊SHY。另QQQ與SPY長抱作基準。不得重新調 G 原100%／87.5%／75%的風險門檻、事件生效日、恢復規則；同一段日期 G-0/G-B/G-S 的**股票目標權重完全一致**，債券ETF持倉不計作股票曝險但另報其利率/價格風險。只改G核准的「防禦資金去向」，Allocation只計權重，Trading不產生新訊號。
- G降曝險：先按下一開盤成交賣減股票，當日未交割款不得用於BIL/SHY；待已交割可用時以同一存續G狀態買入，扣公開券商交易費和滑價，無槓桿。G恢復時先賣防禦ETF，**該筆買回股權資金不可預用未交割賣款**，必要時延至交割；G+現金組可直接動用已交割現金。所有成交/取消和短期缺口在多次狀態切換下記錄，不得虛構同日雙向券商信用。
- 原 70/30正常預算維持；G防禦時股票cap降低，BIL/SHY只承接cap以下防禦資金，不能買超使證券投資總曝險>100%；債券ETF利率/價格風險與股票風險分開。長抱 A股票100%。
- 2016暖機、2017–2025全年連續USD100,000本金，每組同日曆/同合法代理開盤、佣金25bps/side與適用Section31、滑價10bps/side主情境和預訂0/25bps，T+3/T+2/T+1已交割現金買力。每年NAV及年收益、全期CAGR/MDD、回復時間、模型費用、換手、平均股票曝險/防禦曝險/閒置現金、停泊天數/收益、退出後反彈少捕捉/因防禦資產交割造成重新進場延遲、2020與2022政策極端期分解。2017–2021/2022–2025已曝光分段僅供穩健性診斷。
- 提供合格同股票實現曝險修正/分解：G-B/G-S可能因債券ETF結算比G-0股票曝險更低，**不能把少持股/更晚買回錯當額外防禦alpha**；拆出防禦ETF持有carry、債券價格波動、實現股曝險差、佣金/slippage和現金等待，並提供以同目標股票曝險但無預支結算的對照。
- 投資決策的G訊號使用前一完成交易日資料，僅G決定何時降/恢復整體股票cap；本單沒有I政策、M基本面選股，沒有舊B高頻ETF輪動，也不因見到收益曲線改G參數/票數/研究期間。

## 本單結案門檻
`KEEP_C1_G_TBILL_PARKING_CONDITIONAL`：BIL組相同已核G風險上限，扣費後全期較G現金增加具材料性的NAV/年化（至少主滑價及25bps仍正）、無更深的重大MDD/恢復惡化，且明確揭露與無G長抱差距及稅後/現金利息未知；僅作EXPLORATORY_PROXY候選，待C2再驗。SHY若超越BIL也必須揭露久期/2022虧損，不自動採納。
`REJECT_C1_G_DEFENSE_PARKING`：BIL/SHY改善不足以抵消交易/結算或反彈損失，或只是未認列分配/資本曝險造成錯覺，沒有持續複利增量；保留負例，不續掃G門檻。
`C1_G_TBILL_DATA_LIMITED_NO_GO`：無合法全期ETF行情或配息不能得可信淨經濟比較；須交完成的可核帳戶/利率合成反事實和量化資金曝險界限/源資料缺口的材料性，不能只輸出coverage、修資料或下一單打算。

不得使用2026市場、新聞、持倉進行回測或選參；零預算/無真實交易/無Champion/Freeze/LIVE/無新券商權限。未核SIP、實際券商買力、股息稅皆如實記UNKNOWN，研究不能聲稱正式實盤淨績效。工單完成 C11停本Writer，004仍由總管持續C1。
