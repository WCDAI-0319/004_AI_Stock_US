# 原C11四期候選交付審查與修正請求

task_id: us-halfyear-expanded-candidate-menu-20261114
review_id: coordinator-menu-review-20261114
review_status: PUBLISHED_PENDING_ORIGINAL_WRITER_DISPOSITION
reviewed_head_sha: 49a593929369747db58d4cd8dca23b269b5d4cf2
reviewed_input_blob_sha: e786a5342cc67e0bccd7f091b22e7e69de20c0c7
reviewed_task_blob_sha: e95ebb26d3116736a535d2e6b36972eceb8d5889
reviewed_state_blob_sha: 0f33893974ac573495e86bbc9f844cd84df85fe7
reviewed_report_blob_sha: ac3a51b7028e5e65cd7a87d94095eca2579a38b3
recipient_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
writer_stopped_observed: false
native_host_status_observed: ORIGINAL_THREAD_FINALIZING
original_accepted_configuration: PRESERVE_ORIGINAL_SNAPSHOT
native_handoff_status: BLOCKED_NATIVE_NO_THREAD_INVOKER
review_acknowledged: UNKNOWN
research_executed_by_coordinator: false

- **預計交付**：原C11逐項核審下列具體缺陷，修正候選類別／建議去重與異常資料標記，交四期可供人工選擇的表及採納／拒絕理由。
- **Roadmap 對應**：沿本單已授權四期候選菜單的分類、排名／建議對應與重疊驗收；不新建相衝突任務，不改固定INPUT、接受快照或策略階段。

## 授權與接球
使用者2026-11-14在讀回缺口後明示「派工吧」，授權將審查交回原C11。原TASK／STATE仍標finalizing且writer_stopped=false，故本檔是同單協調審查意見，沒有重置TASK／STATE或宣布重新受理。原C11在安全決策點讀取、核對並於原TASK記逐項處置；若宿主已停止應由原Writer同步真停止／重入證據；需要超出原INPUT的新規則則明列差異再依原契約，不偷偷改原規則。不開第二Writer、不要求中斷在途運算。
## 必核缺陷與預期修正
1. **同主題去重不足**：2025-H2建議同時有GDXJ與RING，兩者名稱均指黃金礦業，但被OTHER_UNKNOWN／INTERNATIONAL分桶而各占一名。依原「避開可辨識同主題集中」要求核共同經濟曝險，至少為四期Top20及建議40列補可核主題；UNKNOWN不是分散主題，不能用不同標籤當不重疊證據。SHLD防禦科技、JETS航空、URNM／URA鈾礦等分類亦應核，不能僅因Tech／International／Utilities字串就判核心風險。優先發行人截至當期可得資料；現今持股只能作當前語義參考，不能冒充歷史穿透。
2. **證券類別與產業對應**：核2025-H1 DXYZ列為普通個股但產業為Closed End Investments，以及NUTX醫療名稱卻列Computer Services、AFRM／SEZL列工業等來源主檔疑點；用當期可得發行人／SEC／交易所資料判定，不把我的疑點直接當已證實錯誤。修分類映射時保留原來源與修正證據；若改變原「個股」母體資格，明記原表／修正版及規則適用性，不偷偷刪除重排。
3. **極端漲幅與調價核查**：RGC 2025-H2 +12417.26%及其他排名靠前極端樣本，核起訖價、拆併股／更名／股數／來源調整因子／流動性代理是否一致。極端報酬不自動等同錯誤或劣質；不能因事後跌價或不喜歡小股就刪。可證錯誤更正，無法核者標異常待核並明示建議適用限制，原始漲幅榜仍可查看。若不能支持「績優」用語，維持歷史動能菜單，不冒稱基本面審核已做完。
4. **建議名單語義**：保留原ETF優先與產業去重規則，修正可辨識重疊後交新舊差異、每期最多10檔及替代順序／理由。原5ETF+5股只是研究方法，不是使用者配置比例，不把ETF等同低風險保底；不替使用者填最終名單。若按已知當期主題無法產10檔便少列且解釋，不硬湊。若額外基本面門檻等新方法有必要，列提案而不默改本單成全新選股研究。
## 驗收與收尾
原C11同單報逐項採納／修正／有證據拒絕，交可讀四期表及一致CSV、來源／日期／hash與建議變更；單元驗證主題同義、UNKNOWN不算已分散、封閉型基金與普通股分別、類別修正及拆股口徑、截止日期與2026封存。新結果保留歷史代理限制；必要本地測試及精確source CI分開。未取得歷史ETF穿透就明記UNKNOWN，不能用測試通過代替經濟曝險驗證。原表保留可追溯，不重跑策略或另搜全市場；使用者選定半年重心後才談配置回測。
僅由原C11寫程式、原TASK／STATE及成果；本協調端只新增此審查檔，未修改在途接受文件。修完或證據充分無法修時在同TASK留下具體結論與真實停止，無須再等一般GO。本檔發布不代表送達原thread／受理／已修正；ci: NOT_RUN_REVIEW_REQUEST_ONLY。
