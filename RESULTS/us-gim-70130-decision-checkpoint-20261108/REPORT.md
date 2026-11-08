# GIM 事件至持倉決策研究檢查點

狀態為 PARTIAL_EVIDENCE。已補兩個歷史事件及可測試的權重約束原型。I 的獨立報酬增量、ETF 及實際持股曝險、完整帳務交互仍待實證，尚未達決策驗收。

## 當時資訊與決策

| 事件 | 可核實時間 | I 的候選判斷 |
|---|---|---|
| 禮來 Mounjaro | FDA 與公司公布 2022-05-13 核准成人第二型糖尿病用途，公開時分未核。 | 確認藥物核准，研究假設在下一個交易日 2022-05-16 才可使用。重新審視禮來的產品前景及基本面，不能直接推導新的獲利或買入。 |
| Ozempic 假藥警訊 | FDA 於 2023-12-21 提醒市場出現假冒 Ozempic，公開時分未核。 | 被冒用藥品是 semaglutide，不能因此認定禮來 tirzepatide 的產品是假藥或財報惡化。對禮來維持觀察，另核實受影響品牌及公司。 |

兩則皆用日期後一個交易日作保守可用時點；較早發布時分及當時 ETF 穿透持股待核。此處的候選判斷不代表歷史持倉或真實委託。 [FDA 核准資料](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2022/215866Orig1s000Approv.pdf) · [禮來公告](https://investor.lilly.com/news-releases/news-release-details/fda-approves-lillys-mounjarotm-tirzepatide-injection-first-and) · [FDA 假藥警訊](https://www.fda.gov/news-events/press-announcements/fda-roundup-december-22-2023)

## 可測試原型

CODE/gim_scenario_probe.py 只把已給定的 G 總曝險、I 限額及 M 狀態轉成權重上限。研究情境以核心 70%、衛星 30% 為初始上限。已測總曝險低於核心上限、嚴重事件限制衛星、事件未知暫停新增、市場恢復仍保留個股限額及缺少事件限額拒絕運算。

此原型的衛星限額是單一合成衛星情境，不含 ETF 穿透、既有持股、減碼股數、委託或成交帳務。42 項本機測試通過，其中五項為本輪原型測試。

## 尚缺

ETF 及直接持股的時點曝險、事件更新／結案、共享帳本的真實事件情境及 G、G+I、G+M、G+I+M 可比數字尚未完成。不能判定 I 的增量，亦無法宣告 GIM_EVENT_TO_ALLOCATION_DECISION_READY。下一步以發行人歷史基金持股與可驗實際持股替合成例子接入同一帳本，再做事件窗對照。2026 保持封存。
