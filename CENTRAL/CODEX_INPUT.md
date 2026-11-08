# 004｜M 衛星股票池：成長能力、歷史選股偏差與可擴充性審查

task_id: us-m-satellite-pool-bias-scale-audit-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_research_audit
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_path: RESULTS/us-m-satellite-pool-bias-scale-audit-20261108/TASK.md
report_path: RESULTS/us-m-satellite-pool-bias-scale-audit-20261108/REPORT.md
predecessor_task_id: us-institutional-flow-g-reentry-20261108
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true

使用者 2026-11-08 明確要求：Read → GitHub派工 → 使用者回原C_AIStock_11 Codex對話自行 `do job`。**本單僅完成004衛星池成長能力、歷史選股偏差與擴充性的有界線研究審查，提出下一個有證據支持的M研究方向；不做新的全面M最佳化回測，不自動發布下一個任務。**

## 前案必須精確復用，不得重跑
- `us-institutional-flow-g-reentry-20261108` 真實 DECISION_READY_NEGATIVE、writer_stopped=true、CFTC 522週、86個買力配對、71本機測試/CI成功；加CFTC讓前案G CAGR 13.04%→12.73%，相對無G長抱17.41%。不得重跑CFTC、改寫其既有任務或再次調參。
- `RESULTS/us-gim-satellite-defense-matched-20261108/REPORT.md` 的固定2016年底九檔池：半導體NVDA/INTC/MU、工業GE/BA/LMT、公用事業NEE/EXC/DUK。2017–2025受限代理CAGR：同池等權16.70%，M品質17.43%，固定流動性首名19.86%，QQQ20.76%。同步剔除GE/EXC後M相對同池等權優勢由+0.73pp反轉至-0.38pp；九檔未包含退市，只有單一2017歷史cohort，當前不能聲稱擴展到整個歷史美股仍有alpha。
- SEC/XBRL原有324發行人季度：147可選、129非正自由現金流、48缺可比財報；NEE合併資本支出缺可核欄，GE/EXC分拆權益無正式逐項入帳。先沿舊程式/來源證據查，**只處理足以改變M結論的差異**。
- G只管市場總曝險、I只管公司/產業事件、M只管基本面品質/成長/現金流/估值；Allocation/Trading不是新增投資判斷。70%核心ETF／30%衛星是正常研究基準，不得變更正式名單或比例。

## 四個工作包（同一C11主Writer/計算者）
A｜**基本面成長能力**：用當時可得的SEC原件/已保存季度XBRL，審查九檔的營收成長率及加速、盈利/自由現金流品質、資本支出、估值訊號的PIT覆蓋、缺值和產業差異；至少分半導體/工業/公用事業。以最小原件核實NEE、GE、EXC等足以影響M排序/報酬的問題，對公司行動做上/下界敏感度，不為單一資料缺口停止其它判斷。不可拿今天的財報補2017歷史空值。
B｜**歷史選股偏差**：明列2016固定九檔的原選取分母、被排除/失敗公司、倖存者偏差、ticker↔CIK/ETF歷史成分、IPO/退市/分拆、遲發布財報與每季候選缺漏；以最少兩個不同年份、事前固定的歷史截面（優先復用已保存2017/2020/2023/2025其中兩到四個）驗證當時能否選到相同類型成長股和原池可移植性。不能以今日贏家逆推歷史候選，也不要求全市場36季Top5研究。
C｜**可擴充性**：用現有免費合法歷史ETF/SEC/價格來源測最小可重現的「當時合格股票候選集」之資料覆蓋、API可取得/授權/發布時間/完整性、必要資料增量、預估處理成本及審核難度。與固定九檔作材料性比較；分類 NOW_USABLE/PROXY_ONLY/PIT_BLOCKED/RIGHTS_BLOCKED/UNKNOWN。新資料不能以今天的ETF成分當舊成分，未證費率及實際股票權益仍保持代理。
D｜**下一個M研究方向**：基於A–C已實證結果提出最多三個真正不同的M機制候選（如成長加速×FCF轉折、品質×估值交互、當期可投資母體中的品質遷移），附可得PIT/獨立alpha論點/反例/資料工作量/驗收門檻和退出條件；推薦**唯一優先候選**並精確指出下一個可發布工單的範圍。可作小規模事前界定的覆蓋/診斷試驗，不在本輪做完整2017–2025新模型CAGR最佳化，也不自升下一階段。

## 完成與權限
2016暖機、2017–2025歷史研究、初始USD100000連續無借款/無放空帳務、原70/30、富邦25bps/side及滑價情境保持，2026嚴格SEALED。提出有證據支持的M決策點，不是自動採納Champion/FREEZE/LIVE或提高衛星曝險。原報告與負結果保持不變。報告 `RESULTS/us-m-satellite-pool-bias-scale-audit-20261108/REPORT.md` 列逐產業/逐年（有合法來源則計算）資料完整度、來源PIT日期/證券身份、樣本偏差與敏感度、候選池擴大可行性、最多三個M候選+一個首選及科學停損條件，保留本次來源hash、DESIGN、局部程式/測試/CI。沒有可核資料則說清楚具體缺口，不造無偏alpha。
僅C11可寫004 Repo與共用帳務。最多兩個確實可用、原生身份/配置相容的唯讀助手，分PIT身份、財報/分拆診斷；否則單線。先讀當前HEAD/INPUT/STATE/TASK，真實原生受理後一次同步RUNNING與native receipt，才能做研究。發布本身不代表宿主執行。requested L3/SOL_HIGH，observed依實際回執；L4/5需具體原因，L6封印。**不付費、不交易、不存敏感資料、不改002/003、不重跑CFTC、不擅自採納正式策略、不得解封2026**。達到 `M_POOL_AUDIT_DECISION_READY` 或確切受限結論後停止，回報結果/一個下一步/接球人。
