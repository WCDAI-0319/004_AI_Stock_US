# 模型架構與目前版本

本檔兼管架構、介面與版本指標；尚無已定版或可執行模型。規則數值與策略身份日後保存於獨立版本檔，績效只由對應 `RESULTS/<task-id>/REPORT.md` 報告。

```text
PIT 市場與公司資料／固定 universe
  → 可投資池、長線與衛星候選、風險訊號
  → 可替換 Controller：核心／衛星曝險、波動狀態、再進場
  → 可替換 Planner：盤前目標、委託、買力預留、票數
  → 同一成交與成本引擎
  → SettlementBook：USD 現金、應收應付、歷史適用的 T+3／T+2／T+1 與權益事件
  → 同一連續帳戶：持倉、NAV、逐年／全期績效及貢獻
```

003 的 Controller／Planner 可替換界線保留；0050、台股月營收與台股固定交割假設不直接移植。主線長線核心＋衛星、波動時短線是研究假說。`current_model: NONE`；`champion: NONE`；`freeze: NONE`。不得把規劃的策略稱作已驗證版本。
