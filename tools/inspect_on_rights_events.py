"""Extract actual frozen ON/OFF event windows, without replaying strategy."""
from pathlib import Path
import csv,json
from decimal import Decimal as D
from tools.attribute_nine_stock import ROOT,digest,load_verified,ON
from tools.evaluate_watchlist_timing import load_prices

OUT=ROOT/'RESULTS/us-c2-on-price-rights-materiality-20261113'
ARCHIVE=ROOT/'DATA/local/us-stooq-browser-acquisition-20261107/d_us_txt.zip'
EVENTS=[('NVDA_4_TO_1','2021-07-20','NVDA'),('EXC_CEG','2022-02-02','EXC'),('GE_GEHC','2023-01-04','GE'),('SMH_2_TO_1','2023-05-05','SMH'),('GE_GEV','2024-04-02','GE'),('NVDA_10_TO_1','2024-06-10','NVDA')]

def main():
 meta=json.loads((ROOT/'RESULTS'/ON/'SOURCES.json').read_text(encoding='utf-8'))
 allrows=load_verified(ROOT/'DATA/local'/ON/'LEDGERS.jsonl',meta,{('25c_10s','ON'),('25c_10s','OFF')})
 archive_expected=json.loads((ROOT/'DATA/local/us-gim-satellite-defense-matched-20261108/replay.json').read_text(encoding='utf-8'))['input_sha256'][ARCHIVE.name]
 if digest(ARCHIVE)!=archive_expected:raise ValueError('frozen archive changed')
 symbols=sorted({s for _,_,s in EVENTS}|{'MU'});prices=load_prices(ARCHIVE,{s:'20160104' for s in symbols})
 out=[]
 for (_,name),rows in allrows.items():
  for event,day,sym in EVENTS:
   indexes=[i for i,row in enumerate(rows) if row['day']==day]
   if len(indexes)!=1 or not indexes[0]:raise ValueError('missing event session')
   i=indexes[0]
   for j in range(i-1,i+2):
    r=rows[j];prev=rows[j-1] if j else None;stamp=r['day'].replace('-','');bar=prices[sym][stamp];prevbar=prices[sym][prev['day'].replace('-','')] if prev else None
    q0=prev['positions'].get(sym,0) if prev else 0
    fills=[x for x in r['executions'] if x['symbol']==sym]
    out.append({'account':name,'event':event,'event_day':day,'day':r['day'],'symbol':sym,'prior_proxy_shares':q0,'prior_proxy_value':str(q0*prevbar.close),'prior_nav':r['prior_nav'],'prior_proxy_exposure':str(q0*prevbar.close/D(r['prior_nav'])),'post_proxy_shares':r['positions'].get(sym,0),'symbol_pnl_usd':r['pnl'].get(sym,'0'),'selected':sym in r['selected'],'rank_score':r['rank'].get(sym,''),'fills':json.dumps(fills,ensure_ascii=False,separators=(',',':')),'cash':r['cash'],'buying_power':r['buying_power'],'pending':json.dumps(r['pending'],separators=(',',':')),'proxy_open':str(bar.opening),'proxy_close':str(bar.close)})
 with (OUT/'EVENT_WINDOWS.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
 print(json.dumps([r for r in out if r['day']==r['event_day']],ensure_ascii=False,indent=2))
if __name__=='__main__':main()
