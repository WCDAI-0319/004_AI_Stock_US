"""Record event dates on the saved primary-cost candidate ledgers."""
import csv,json,hashlib
from decimal import Decimal as D
from pathlib import Path
from tools.evaluate_watchlist_timing import ROOT,LOCAL,load_prices
from tools.replay_gim_timing import ARCHIVE
from tools.replay_quarterly_etf_stock import TASK

def main():
 out=ROOT/'RESULTS'/TASK;local=LOCAL/TASK;receipt=json.loads((local/'RECEIPT.json').read_bytes());h=hashlib.sha256()
 symbols=('EXC','GE','NVDA');prices=load_prices(ARCHIVE,{s:'20160104' for s in symbols})
 events=[('EXC_CEG','2022-02-02','EXC'),('GE_GEHC','2023-01-04','GE'),('GE_GEV','2024-04-02','GE'),('NVDA_10_1','2024-06-10','NVDA')]
 result=[]
 with (local/'LEDGERS.jsonl').open('rb') as f:
  for line in f:
   h.update(line);a=json.loads(line);cost=a['scenario'];name=a['name']
   if cost!='25c_10s' or not name.endswith('_raw'):continue
   if hashlib.sha256(line).hexdigest()!=receipt['account_sha256'][cost][name]:raise ValueError('account hash')
   for event,day,sym in events:
    rows=a['daily'];i=next(i for i,r in enumerate(rows) if r['day']==day);r=rows[i];previous=rows[i-1];q=previous['positions'].get(sym,0)
    mark=prices[sym][previous['day'].replace('-','')].close
    result.append({'account':name,'event':event,'date':day,'symbol':sym,'prior_proxy_shares':q,'prior_exposure':str(D(q)*mark/D(r['prior_nav'])),'event_pnl':r['pnl'].get(sym,'0'),'selected_stock':','.join(r['policy_trace']['selected_stock']),'event_symbol_fills':sum(x['symbol']==sym and x['shares']!=0 for x in r['executions'])})
 if h.hexdigest()!=receipt['ledgers_sha256']:raise ValueError('ledger hash')
 with (out/'CANDIDATE_EVENT_EXPOSURE.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,result[0].keys());w.writeheader();w.writerows(result)
 print(json.dumps(result))
if __name__=='__main__':main()
