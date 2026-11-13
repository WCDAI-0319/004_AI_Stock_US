"""Render four saved half-year cross sections; no strategy replay."""
import csv,json
from decimal import Decimal as D
from pathlib import Path
from tools.extract_halfyear_rankings import ROOT,TASK,PERIODS

def pct(s):return f'{D(s)*100:+.2f}%'
def cell(row):
 if not row:return '—'
 marks=[]
 if row['model_selected']=='True':marks.append('選')
 if row['fill_buy_shares'] and int(row['fill_buy_shares'])>0:marks.append('買')
 if row['fill_sell_shares'] and int(row['fill_sell_shares'])>0:marks.append('賣')
 if row['held_after_shares'] and int(row['held_after_shares'])>0:marks.append('持')
 name=row['name'] or '名稱未知';industry=row['industry'] or '分類未知';name=name.replace('|','/');industry=industry.replace('|','/')
 return f"{row['ticker']} · {name} · {industry} · {pct(row['score'])}"+(f" {'/'.join(marks)}" if marks else '')
def main():
 root=ROOT/'RESULTS'/TASK
 with (root/'RANKINGS.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
 with (root/'ACTUAL_POSITIONS_ORDERS.csv').open(encoding='utf-8-sig',newline='') as f:actual=list(csv.DictReader(f))
 source=json.loads((root/'SOURCES.json').read_text(encoding='utf-8'));cut=source['cutoffs']
 lines=['# 2024–2025 四期 ETF 與個股歷史排名',
 '這是四個歷史截面的**模型候選清單與事後模擬帳戶**，不是使用者當時已選的名單，也不是現在的買入建議。2017–2025 已曝光，2026 未讀入計算。ETF 與個股採不同既有模型，不應將分數跨模型直接比較。',
 '三組原模型排名：ETF_L_Q 為17檔股票ETF池中通過資格、200日趨勢及126個交易日正報酬的季度排名，選前2；ETF分數從凍結代理價重建，並逐期核對原帳既存排名及已選分數。STOCK_ABSOLUTE63 為歷史半導體／工業／公用事業105股池，資格通過後以前63個交易日正報酬排序，最多選1股；STOCK_QUALITY63 另要求決策日前150日內可比、營收非負成長及正自由現金流率。兩個股票分數直接取已保存帳本。它們都是季度策略，這裡只擷取半年第一個交易日。',
 '每格依序為 ticker、來源中的歷史名稱、類別、模型分數；前10列的序號加粗。**選**＝該模型的目標選入；**買／賣**＝當日有模擬成交；**持**＝當日交易後仍持有。選不等於成交，也不保證全部成交。持有與成交是事後觀察，並非決策時可知。原ETF策略可能選到未成交標的；模型最多各選2檔ETF或1檔衛星，並非選10檔。持倉單位為調整價模型股數，不是使用者券商股數。完整含持股數、未成及拒單見 [逐筆明細](ACTUAL_POSITIONS_ORDERS.csv)。',
 'QQQ 是既有代理，與使用者偏好的 QQQM 不是同一證券。這些原模型的研究結果均未達正式升階資格。這裡的排序是歷史動能，不是未來報酬預測或對現有持倉的建議。',
 ]
 for period in PERIODS:
  info=cut[period];etf=info['ETF_L_Q'];raw=info['STOCK_ABSOLUTE63'];qual=info['STOCK_QUALITY63']
  lines += [f"## {period}｜截止 {etf['asof']}，決策 {etf['decision_day']}",
  f"ETF 池17檔、原模型可排名 {etf['ranked_total']} 檔；105股池中未篩選模型可排名 {raw['ranked_total']} 檔、財務篩選模型 {qual['ranked_total']} 檔。若不到20，全部列出；其餘不補成虛構排名。",
  '|排名|ETF 原 L_Q 模型|個股原 63 日模型|個股原 63 日＋財務模型|','|---:|---|---|---|']
  lookup={}
  for model in ('ETF_L_Q','STOCK_ABSOLUTE63','STOCK_QUALITY63'):
   lookup[model]={int(x['rank']):x for x in rows if x['period']==period and x['model']==model}
  for rank in range(1,21):
   a,b,c=(lookup[m].get(rank) for m in ('ETF_L_Q','STOCK_ABSOLUTE63','STOCK_QUALITY63'))
   if not any((a,b,c)):break
   label=f'**{rank}**' if rank<=10 else str(rank)
   lines.append(f'|{label}|{cell(a)}|{cell(b)}|{cell(c)}|')
  vals=[x for x in actual if x['period']==period]
  lines+=['','該日三個模型的目標、交易後實際持有與成交（含不在前20的舊部位）：','',
          '|模型|標的|目標選入|前收持有／交易後持有|當日買／賣股數|委託結果／未成／限制|','|---|---|---|---:|---:|---|']
  for x in vals:
   labels={'ETF_L_Q':'ETF L_Q','STOCK_ABSOLUTE63':'個股 63日','STOCK_QUALITY63':'個股 63日＋財務'}
   lines.append(f"|{labels[x['model']]}|{x['ticker']} {x['name']}|{'是' if x['model_selected']=='True' else '否'}|{x['held_before_shares']}／{x['held_after_shares']}|{x['fill_buy_shares']}／{x['fill_sell_shares']}|{x['order_status'] or '無委託'}／{x['unfilled_shares']}／{x['excluded_reasons'] or '無已記錄限制'}|")
  lines.append('')
 lines+=['## 另算：17 檔 ETF 的前六個月報酬',
 '以下為原17檔股票型ETF在各期截止日前126個交易日報酬的**新計算對照**：不要求原模型的200日趨勢或報酬為正，因此不是原模型排名或策略選入。所有四期可比較均為17檔，沒有滿20檔，不擴成事後成功ETF名單。具名與主題見 [CSV](RANKINGS.csv) 的 ETF_6M_SUPPLEMENT。',
 '|排名|2024 H1|2024 H2|2025 H1|2025 H2|','|---:|---|---|---|---|']
 for rank in range(1,18):
  cells=[]
  for period in PERIODS:
   r=next((x for x in rows if x['period']==period and x['model']=='ETF_6M_SUPPLEMENT' and int(x['rank'])==rank),None)
   cells.append(f"{r['ticker']} {pct(r['score'])}" if r else '—')
  lines.append('|'+str(rank)+'|'+'|'.join(cells)+'|')
 lines+=['','SOXX 曾出現在較早歷史研究，但現行股票ETF候選池明確排除；以下僅提供同口徑的歷史126日報酬，不納入上述排序或當作本輪實際選入。','',
 '|歷史截面|截止日|SOXX 前126交易日報酬|','|---|---|---:|']
 for period in PERIODS:
  z=cut[period]['SOXX_HISTORICAL_EXCLUDED'];lines.append(f"|{period}|{z['asof']}|{pct(z['score'])}|")
 lines+=['','## 資料範圍','本單只提取既有凍結資料與模型，未執行新回測。ETF 原池17檔，個股原池約105檔，僅半導體、工業、公用事業；並非全美股、全部醫藥或全ETF。個股池存在歷史退市／身分／連續資料排除，可能有存活偏差。來源為回溯調整價代理，日期均不晚於截止日，但事後下載的調整版本及原模型設計本身不證明當年已事前凍結；拆股、GEHC／GEV／CEG分派、股息與價格門檻存在已知材料性限制。名稱採2016／2020歷史來源，可能與當時或現名不同。','完整可篩選清單：[所有排名與分數](RANKINGS.csv)；[實際選入、持有與委託](ACTUAL_POSITIONS_ORDERS.csv)；[來源、分母與帳本 SHA](SOURCES.json)。本單不代使用者挑選10檔，不改模型、不開始新策略回測。']
 text=''
 for i,line in enumerate(lines):
  if i: text+='\n' if lines[i-1].startswith('|') and line.startswith('|') else '\n\n'
  text+=line
 (root/'REPORT.md').write_text(text+'\n',encoding='utf-8')
 print('report written',len(lines),'blocks')
if __name__=='__main__':main()
