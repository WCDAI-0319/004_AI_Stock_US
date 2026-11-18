# 路由與原生驗證

本單受理請求是 SOL_HIGH／6.1 Sol／high，發布版映射 blob `df56e7a803aab99cc4eb3154452b438bf6537434`。原 C11 的本回合宿主指示回報 6.2 Sol，實際 effort UNKNOWN。受理快照照錄原請求和觀察差異。

Codex Desktop `send_message_to_thread` 的可用 model／effort 清單包含 6.1 Sol high，未列 6.2 Sol／Astra。原 C11 正執行同單，不能用跟進訊息中斷做模型試驗。Codex 原生團隊入口提供 6.1 Sol high 和 6.2 Sol high 兩組請求。對本回合查詢團隊 inventory 只返回正在執行的 `/root`，無已保存成果且配置相容的閒置子 Agent。環境列出的先前研究 Agent 在本回合工具中不可尋址，無法認證其配置或復用。為比較兩組已明示的 L3 請求，各使用一次原生唯讀隔離執行，同原件、同截止及同驗收題，不寫 repo、不讀 2026、無付費 API／外部網路、無 L6。保留請求與完成事件，觀測模型、effort 和 token 只在來源原生提供時填寫。

| 請求 | 原生工具回傳 | CSV 列數／封存 | 三基準勝季驗收 | 實際模型、effort、耗時、tokens |
|---|---|---|---|---|
| 6.1 Sol high | `/root/routing_sol61_readonly`，收到終態回覆 | 728 列，Q4 跨年退出皆 UNKNOWN | 未輸出跨方法配對，FAIL | UNKNOWN |
| 6.2 Sol high | `/root/routing_sol62_readonly`，收到終態回覆 | 728 列，Q4 跨年退出皆 UNKNOWN | 誤把基準當同列欄位，FAIL | UNKNOWN |

兩代理使用同一唯讀題，來源 SHA256 `62b403881a0b8ffb4b2a960e727ed615013a3c6d3af242999f1c91081df4941c`。原 C11 用同期間同口徑按 `method` 配對得到 3／3／3 季。兩分支的終態確認原生入口能接受指定參數並完成工作回傳，但未提供觀測模型或 effort／tokens，亦均未通過完整題。單次命令限制是本試驗的固定操作條件，兩分支失敗不足以辨識 6.1／6.2 速度、用量或品質差異。

新 6.2 profiles 登記為待驗配置，`proposed_work_classes` 供本地查詢比較；自動路由及宿主驗證仍為 false。現行 L1–L6 映射與既有 profile 意義保留，合適宿主尚未證明 6.2 high／xhigh／max 的實際配置，現行 6.1 Sol 可用路徑繼續使用。6.2 Astra xhigh 封印，沒有呼叫。
