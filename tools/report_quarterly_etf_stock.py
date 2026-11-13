"""Export verified candidate metrics and same-clock comparison, not raw ledgers."""
import csv,hashlib,json,shutil
from decimal import Decimal as D
from pathlib import Path
from tools.evaluate_watchlist_timing import ROOT,LOCAL
from tools.replay_quarterly_etf_stock import TASK,ARMS

BASE='us-core-etf-relative-return-risk-validation-20261112'
OLD='us-c2-etf-core-stock-opportunity-defense-20261112'
OUT=ROOT/'RESULTS'/TASK

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    local=LOCAL/TASK;receipt=json.loads((local/'RECEIPT.json').read_bytes())
    if sha(local/'METRICS.json')!=receipt['metrics_sha256']:raise ValueError('new metrics hash')
    if sha(local/'RISK_DECISIONS.json')!=receipt['risk_decisions_sha256']:raise ValueError('risk decisions hash')
    cand=json.loads((local/'METRICS.json').read_bytes())
    source=json.loads((ROOT/'RESULTS'/BASE/'SOURCES.json').read_bytes());base_path=ROOT/'RESULTS'/BASE/'METRICS.json'
    if sha(base_path)!=source['metrics_sha256']:raise ValueError('baseline metrics hash')
    bench=json.loads(base_path.read_bytes())['accounts']
    oldsource=json.loads((ROOT/'RESULTS'/OLD/'SOURCES.json').read_bytes());oldpath=ROOT/'RESULTS'/OLD/'METRICS.json'
    if sha(oldpath)!=oldsource['metrics_sha256']:raise ValueError('old metrics hash')
    old=json.loads(oldpath.read_bytes())['accounts']
    rows=[];annual=[];gates={}
    for cost,cases in cand['accounts'].items():
        accounts={**cases,**{n:bench[cost][n] for n in ('SPY_raw','QQQ_raw','SMH_raw','SPY_12v','QQQ_12v','SMH_12v','ON_raw','ON_12v')},**{n:old[cost][n] for n in ('etf_only_raw','etf_only_12v','opportunity_raw','opportunity_12v')}}
        gates[cost]={}
        for name in ARMS:
            raw=cases[name+'_raw'];risk=cases[name+'_12v']
            maxbase=max(D(bench[cost][s+'_raw']['cagr']) for s in ('SPY','QQQ','SMH'))
            raw_pass=D(raw['cagr'])>maxbase and D(raw['mdd'])>=D('-.25')
            full=all(D(risk['cagr'])>D(bench[cost][s+'_12v']['cagr']) for s in ('SPY','QQQ','SMH'))
            periods={period:all(D(risk['periods'][period]['cagr'])>D(bench[cost][s+'_12v']['periods'][period]['cagr']) for s in ('SPY','QQQ','SMH')) for period in ('2019-2021','2022-2025')}
            risk_pass=full and all(periods.values()) and D(risk['mdd'])>=D('-.25')
            gates[cost][name]={'raw':raw_pass,'risk12v':risk_pass,'risk_full_beats_all':full,'periods_beats_all':periods,'risk_mdd_pass':D(risk['mdd'])>=D('-.25')}
        for name,m in accounts.items():
            rec={'cost':cost,'account':name}
            for k in ('cagr','mdd','end_nav','peak','trough','recovery','trough_to_recovery_calendar_days','avg_exposure','cash_ratio','avg_buying_power','avg_largest','max_largest','yearly_two_way_turnover','commission','section31','slippage','orders'):rec[k]=m.get(k)
            for span in ('12','36'):
                v=m['rolling'][span]
                for k in ('count','median_net_return','positive_fraction','worst_net_return'):rec[f'rolling_{span}_{k}']=v.get(k)
            rows.append(rec)
            for year,v in m['annual'].items():
                annual.append({'cost':cost,'account':name,'year':year,**{k:v.get(k) for k in ('net_return','mdd','end_nav','avg_exposure','cash_ratio','yearly_two_way_turnover','commission','section31','slippage','avg_largest')}})
    for filename,data in [('ACCOUNT_COMPARISON.csv',rows),('ANNUAL_METRICS.csv',annual)]:
        with (OUT/filename).open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,list(data[0]));writer.writeheader();writer.writerows(data)
    (OUT/'QUALIFICATION.json').write_text(json.dumps(gates,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    shutil.copyfile(local/'METRICS.json',OUT/'METRICS.json');shutil.copyfile(local/'AUDIT.json',OUT/'AUDIT.json');shutil.copyfile(local/'RECEIPT.json',OUT/'SOURCES.json')
    print(json.dumps({'gates_25c_10s':gates['25c_10s'],'gates_50c_10s':gates['50c_10s'],'comparisons':len(rows),'annual_rows':len(annual)},indent=2))
if __name__=='__main__':main()
