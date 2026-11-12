"""Reconcile saved C2 ledgers; no strategy replay or 2026 data."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import csv, hashlib, json
from CODE.gim_satellite_inputs import cohort, HISTORY
from tools.replay_fubon_buying_power import PREVIOUS_SHA
from tools.replay_gim_satellite import identity_gate

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'RESULTS/us-c2-nine-stock-universe-attribution-review-20261112'
ON='us-c2-strong-holdings-capital-reallocation-20261110'
DISC='us-c2-pit-stock-universe-return-discovery-20261110'
NINE=('BA','DUK','EXC','GE','INTC','LMT','MU','NEE','NVDA')

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def load_verified(path, metadata, wanted):
    if digest(path)!=metadata['ledgers_sha256']: raise ValueError(f'ledger hash {path}')
    found={}
    with path.open('rb') as f:
        for line in f:
            r=json.loads(line); key=(r['scenario'],r['name'])
            if key not in wanted: continue
            if hashlib.sha256(line).hexdigest()!=metadata['account_sha256'][key[0]][key[1]]: raise ValueError(f'account hash {key}')
            found[key]=r['daily']
    if set(found)!=set(wanted): raise ValueError(f'missing accounts {wanted-set(found)}')
    return found

def summarize(rows):
    annual=defaultdict(lambda: defaultdict(D)); days=Counter(); buys=Counter(); sells=Counter(); blocked=Counter(); ranks=Counter(); selected=Counter(); fees=Counter(); unfilled=Counter(); buy_notional=Counter(); pending=D(0); buying=D(0); cash=D(0)
    for r in rows:
        year=r['day'][:4]
        if not '2017'<=year<='2025': raise ValueError('outside research window')
        for s,v in r['pnl'].items(): annual[year][s]+=D(v)
        for s,q in r['positions'].items():
            if q: days[(year,s)]+=1
        for e in r['executions']:
            s=e['symbol']; q=e['shares']
            if not q: unfilled[(year,s,e['status'])]+=1
            if q>0:
                buys[(year,s)]+=1
                buy_notional[(year,s)]+=D(q)*D(e['price'])
            elif q<0: sells[(year,s)]+=1
            if q:
                for f in ('commission','section31','slippage'): fees[f]+=D(e[f])
        for e in r['excluded']: blocked[(year,e['symbol'],e['reason'])]+=1
        if r['rank']:
            for s in NINE:
                if s in r['rank']: ranks[(year,s)]+=1
                if s in r['selected']: selected[(year,s)]+=1
        cash+=D(r['cash']); buying+=D(r['buying_power']); pending+=sum((D(x[1]) for x in r['pending']),D(0))
    total=sum((v for year in annual.values() for v in year.values()),D(0))
    delta=D(rows[-1]['nav'])-D(rows[0]['prior_nav'])
    if abs(total-delta)>D('0.00000001'): raise ValueError(f'PnL does not reconcile: {total} {delta}')
    return annual,days,buys,sells,blocked,ranks,selected,fees,unfilled,buy_notional,{'gross_bank_cash_mean':cash/len(rows),'buying_power_mean':buying/len(rows),'signed_pending_mean':pending/len(rows),'net_pnl':total,'ending_nav':D(rows[-1]['nav'])}

def run():
    meta=json.loads((ROOT/'RESULTS'/ON/'SOURCES.json').read_text()); rows=load_verified(ROOT/'DATA/local'/ON/'LEDGERS.jsonl',meta,{('25c_10s','ON'),('25c_10s','OFF')})
    summaries={k:summarize(v) for (_,k),v in rows.items()}
    with (OUT/'STOCK_YEAR.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['account','year','symbol','net_pnl_usd','position_days','buy_fills','sell_fills','rank_present_review_days','selected_rank_snapshot_days','excluded_reasons_counts','unfilled_counts','buy_notional_usd'])
        for name,(annual,days,buys,sells,blocked,ranks,selected,_,unfilled,buy_notional,_) in summaries.items():
            for y in map(str,range(2017,2026)):
                for s in NINE:
                    reasons=';'.join(f'{reason}:{count}' for (year,sym,reason),count in sorted(blocked.items()) if (year,sym)==(y,s))
                    w.writerow([name,y,s,annual[y][s],days[y,s],buys[y,s],sells[y,s],ranks[y,s],selected[y,s],reasons,';'.join(f'{status}:{count}' for (year,sym,status),count in sorted(unfilled.items()) if (year,sym)==(y,s)),buy_notional[y,s]])
    source=json.loads((ROOT/'RESULTS'/DISC/'SOURCES.json').read_text()); accounts={}
    for part,folder,names in [('matrix','delivery',('A','B','C','D','A_match','C_match')),('followup','followup',('A_q','C_q','A_no5','C_no5'))]:
        path=ROOT/'DATA/local'/DISC/folder/'LEDGERS.jsonl'
        a=load_verified(path,source[part],{('25c_10s',n) for n in names})
        accounts.update({name:summarize(v)[-1] for (_,name),v in a.items()})
    audit=ROOT/HISTORY/'q1-2017/PROXY_2017Q1_CANDIDATE_AUDIT.csv'; sic=ROOT/HISTORY/'SEC_SIC_OBSERVATIONS.csv'
    prior=ROOT/'DATA/local/us-gim-satellite-defense-matched-20261108'
    prior_replay=prior/'replay.json'
    if digest(prior_replay)!=PREVIOUS_SHA: raise ValueError('prior replay hash')
    prior_hashes=json.loads(prior_replay.read_bytes())['input_sha256']
    for path in (audit,sic):
        if digest(path)!=prior_hashes[path.name]: raise ValueError(f'prior source hash {path}')
    cohort_rows=cohort(audit,sic)
    for group in cohort_rows.values():
        for row in group:
            path=prior/f"identity-{row['symbol']}.csv"
            if digest(path)!=prior_hashes[path.name] or not identity_gate(path): raise ValueError(f'identity gate {path}')
    if {r['symbol'] for v in cohort_rows.values() for r in v}!=set(NINE): raise ValueError('cohort mismatch')
    with (OUT/'COHORT.csv').open('w',newline='',encoding='utf-8') as f:
        cols=['fund','symbol','issuer_cik','identity_status','filing_date','accession','turnover20_proxy','price_gate_source','eligibility'];w=csv.DictWriter(f,cols,extrasaction='ignore');w.writeheader()
        for v in cohort_rows.values(): w.writerows(v)
    provenance={'cohort_prior_replay_sha256':digest(prior_replay),'identity_sha256':{row['symbol']:digest(prior/f"identity-{row['symbol']}.csv") for group in cohort_rows.values() for row in group},'ledgers':{ON:meta['ledgers_sha256'],DISC+'/matrix':source['matrix']['ledgers_sha256'],DISC+'/followup':source['followup']['ledgers_sha256']},'audit_sha256':digest(audit),'sic_sha256':digest(sic),'account_25c_10s_sha256':{ON:meta['account_sha256']['25c_10s'],DISC+'/matrix':source['matrix']['account_sha256']['25c_10s'],DISC+'/followup':source['followup']['account_sha256']['25c_10s']}}
    summary={}
    for name,(annual,days,buys,sells,blocked,ranks,selected,fees,unfilled,buy_notional,totals) in summaries.items():
        bystock={s:sum((annual[y][s] for y in annual),D(0)) for s in NINE}
        summary[name]={'stocks':bystock,'MU_NVDA_profit_fraction':(bystock['MU']+bystock['NVDA'])/totals['net_pnl'],'fees':fees,'totals':totals,'blocked':{str(k):v for k,v in blocked.items()}}
    (OUT/'RECONCILIATION.json').write_text(json.dumps({'accounts':summary,'discovery':accounts},default=str,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (OUT/'PROVENANCE.json').write_text(json.dumps(provenance,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(summary,default=str,ensure_ascii=False)[:12000])
if __name__=='__main__': run()
