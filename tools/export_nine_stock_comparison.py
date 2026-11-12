"""Export comparable saved metrics, with frozen-source hash checks."""
import csv, json
from decimal import Decimal as D
from pathlib import Path
from statistics import median
from tools.attribute_nine_stock import ROOT, OUT, digest, load_verified, ON, DISC
from tools.validate_us_core import restore
from tools.replay_c3_weekly_equal import month_windows, paired_window

SPECS=[(DISC,'METRICS.json','matrix','delivery',('A','B','C','D','A_match','C_match')),
       (DISC,'FOLLOWUP_METRICS.json','followup','followup',('A_q','C_q','A_no5','C_no5')),
       (ON,'METRICS.json',None,'',('ON','OFF')),
       ('us-c3-weekly-refill-equal-weight-robustness-20261110','METRICS.json',None,'',('passive','weekly')),
       ('us-core-etf-relative-return-risk-validation-20261112','METRICS.json',None,'',('ON_raw','ON_12v','SPY_raw','SPY_12v','QQQ_raw','QQQ_12v','SMH_raw','SMH_12v')),
       ('us-c2-etf-core-selection-rotation-20261112','METRICS.json',None,'',tuple(f'{a}_{suffix}' for a in ('L_Q','L_B','L_T','C_Q','C_B','C_T','P_Q','P_B','P_T') for suffix in ('raw','12v'))),
       ('us-c2-equity-etf-rotation-research-20261112','METRICS.json','main','',tuple(f'{a}_{suffix}' for a in ('L_Q','L_B','L_T','C_Q','C_B','C_T','P_Q','P_B','P_T') for suffix in ('raw','12v'))),
       ('us-c2-etf-core-stock-opportunity-defense-20261112','METRICS.json',None,'',('etf_only_raw','etf_only_12v','unfiltered_raw','unfiltered_12v','opportunity_raw','opportunity_12v','market_defense_raw','market_defense_12v','holding_defense_raw','holding_defense_12v','combined_defense_raw','combined_defense_12v'))]

def summary_windows(windows):
    values=[D(v['net_return']) for v in windows]
    return {'count':len(values),'median_net_return':median(values),'positive_fraction':D(sum(x>0 for x in values))/len(values),'worst_net_return':min(values)}

def rolling(rows,span):
    r=restore(rows); intervals=month_windows([x['day'] for x in r],span)
    returns=[paired_window(r[a:b],D(span)/12)['net_return'] for a,b in intervals]
    return {'count':len(returns),'median_net_return':median(returns),'positive_fraction':D(sum(x>0 for x in returns))/len(returns),'worst_net_return':min(returns)}

def main():
    table=[];annual=[];provenance={}
    for task,filename,part,folder,names in SPECS:
        path=ROOT/'RESULTS'/task/filename; source=json.loads((ROOT/'RESULTS'/task/'SOURCES.json').read_text());meta=source[part] if part else source
        if digest(path)!=meta['metrics_sha256']: raise ValueError(f'metrics hash {path}')
        payload=json.loads(path.read_text()); source_accounts=payload['accounts'];provenance[f'{task}/{filename}']={'metrics_sha256':digest(path),'ledgers_sha256':meta['ledgers_sha256'],'account_25c_10s_sha256':{name:meta['account_sha256']['25c_10s'][name] for name in names}}
        raw={}
        p=ROOT/'DATA/local'/task
        if folder:p=p/folder
        raw=load_verified(p/'LEDGERS.jsonl',meta,{('25c_10s',n) for n in names})
        for cost, cases in source_accounts.items():
            for name in names:
                if name not in cases: continue
                m=cases[name]; rec={'source':task,'account':name,'cost':cost}
                for key in ('cagr','mdd','end_nav','avg_exposure','yearly_two_way_turnover','commission','section31','slippage','avg_largest'):rec[key]=m.get(key)
                saved=m.get('rolling');rr={}
                if isinstance(saved,dict):rr={str(k):v for k,v in saved.items()}
                elif isinstance(saved,list) and saved:
                    rr={'36':summary_windows(saved)}
                if cost=='25c_10s' and ('25c_10s',name) in raw and '12' not in rr:
                    rr['12']=rolling(raw[('25c_10s',name)],12)
                    if '36' not in rr: rr['36']=rolling(raw[('25c_10s',name)],36)
                for span in (12,36):
                    data=rr.get(str(span),{})
                    for key in ('count','median_net_return','positive_fraction','worst_net_return'):rec[f'rolling_{span}_{key}']=data.get(key)
                table.append(rec)
                for year,v in m.get('annual',{}).items():
                    annual.append({'source':task,'account':name,'cost':cost,'year':year,**{key:v.get(key) for key in ('net_return','mdd','end_nav','avg_exposure','yearly_two_way_turnover','commission','section31','slippage','avg_largest')}})
    for filename,rows in [('PERFORMANCE.csv',table),('ANNUAL_PERFORMANCE.csv',annual)]:
        keys=list(dict.fromkeys(k for r in rows for k in r))
        with (OUT/filename).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)
    (OUT/'METRICS_PROVENANCE.json').write_text(json.dumps(provenance,indent=2)+'\n')
    print('performance rows',len(table),'annual rows',len(annual))
if __name__=='__main__':main()
