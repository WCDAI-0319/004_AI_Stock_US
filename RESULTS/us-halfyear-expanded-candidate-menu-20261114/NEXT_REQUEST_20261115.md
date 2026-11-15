# 原C11下一批需求：四期名單關鍵證據收斂

parent_task_id: us-halfyear-expanded-candidate-menu-20261114
request_id: next-menu-materiality-20261115
request_status: QUEUED_PENDING_ORIGINAL_WRITER_SAFE_HANDOFF
requested_recipient: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 820be3758a177db63ef8781f2ad0470de34856b1
accepted_input_blob_sha_preserved: e786a5342cc67e0bccd7f091b22e7e69de20c0c7
observed_state_blob_sha: f4187321a24f5df1804f4e26e10ae2e93494d4de
observed_task_blob_sha: b9be025abb2a4b71e6cee7543011ec9fc6671c64
observed_writer_stopped: false
observed_native_host_status: ACTIVE_ORIGINAL_THREAD
native_handoff_status: BLOCKED_NATIVE_NO_THREAD_INVOKER
request_acknowledged: UNKNOWN

- **預計交付**：針對四期修正版建議中會改變入選的價格／權益及ETF重疊缺口，交可核證據、名單影響與可供使用者選重心的最終研究菜單。
- **Roadmap 對應**：現行半年候選人工選擇交付；前案修正版39筆建議及32筆極端樣本待核，本批只補會影響名單的材料性證據，非重找全資料或重啟策略搜尋。

## 授權與原任務接續
使用者在讀回最新結果後明示「Both go next」。本檔是下一批已授權需求佇列，尚非新INPUT或新任務受理。原C11目前STATE／TASK仍active且writer_stopped=false；先完成原單在途收尾並同步真停止，在安全決策點判斷：原INPUT內可完成的分類／來源修正留同TASK；超出原INPUT的新工作必須依DISPATCH_CONTRACT在真停止後另立固定INPUT／TASK／STATE再受理。本協調端沒有覆寫原INPUT／STATE／TASK、變更既有配置或創建第二Writer。不要因舊狀態未同步而重跑已交付成果。
## 下一批具體交付
1. 復用REVIEWED_REPORT、39筆建議與17筆變更、EXTREME_PRICE_REVIEW及既有來源；先列每期「尚未驗證且若有錯會改變建議」的最小標的集合。優先查建議仍含且代理漲幅>=300%的個股、RGC與與其替補有關的身分／拆股；原榜其他標的暫列未知，不逐檔全市場考古。
2. 免費官方／發行人／SEC／交易所歷史資料查起訖未調整價與可核調整因子／拆併股／改碼／掛牌身分。極端漲幅不自動等同錯誤；找到可信錯誤才更正，資料不足保留待核及其影響，不以事後跌價或今天公司狀態回選歷史。分類修正與資格／排名／建議變更各列依據；不把RGC待核擴為所有大漲股一律剔除。
3. ETF優先查每期建議檔及明確替補中會造成重疊的組合，特別同科技／金融科技、黃金／白銀礦業與區域／寬基。用當期可得或最接近此前的歷史發行人持股／指數曝險資料；來源若在截止後才可得，僅事後查核，不能當歷史選股輸入。無歷史穿透可用時保留UNKNOWN，分開說已知同主題與未證持股重疊，不把不同名稱等同分散，也不憑未驗權重算精確重疊率。
4. 不新增基本面打分／重新定義績優，不改固定126日主排序或替使用者選股；有必要的品質門檻或新去重方法另列提案及取捨，不默套成原規則。相同方法下可修正的資料錯誤保留原版與更正版，不悄悄回寫舊研究。使用者尚未決定半年重心，名單欄保持空白，不啟動配置／輪動新回測。
## 完成條件
交四期可讀表及一致CSV、每期研究建議（不足10照實）、採納／排除／待核理由、會影響名單的證據矩陣及來源hash；表上明示歷史動能及事後審查，不稱績優認證／歷史事前選股能力。若合法免費歷史資料不足，完成其他分支並交有證據的限制與可選替代，不無限等待或以全資料齊全作前置。只保留必要本單檔，原始快取DATA/local。
原C11單線做相關計算／驗證及必要source CI，並核固定截止與2026封存，原生停止狀態如實同步。不付費、不改權限／排程／正式策略或LIVE；兩市場完全隔離。修正完或可核負結論才統一回報，普通問題自行處理。
## 發布者判斷
本需求直接收斂原四期菜單的已知證據缺口；本檔只新增協調需求、沒有重置正在執行的單。正式新工單仍須等原Writer真停止及按既有程序驗收發布；本環境無原thread呼叫工具，不冒稱已送達／接受／開始。沿原接受配置，無自動升級，無新Agent／Writer；ci: NOT_RUN_REQUEST_ONLY。
