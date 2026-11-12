"""Bounded post-matrix stock opportunity and ETF core frequency sensitivity."""
import hashlib
import json
from decimal import Decimal as D
from tools.replay_etf_opportunity_defense import (TASK, ARMS, COMMON_COSTS, SCENARIOS, LOCAL, ZERO,
    prepare, make_policy, own_risk_policy, replay, serialize, account_metrics, cash_metrics,
    CashObserver, target_policy, restore)
from tools.replay_c2_portfolio_optimization import audit, paired_bridge
from tools.replay_portfolio_discovery import fixed_calendar

SPECS={'gap08':('opportunity',D('.08'),False,False),'gap12':('opportunity',D('.12'),False,False),
       'monthly_core_etf':('etf_only',D('.10'),True,False),'monthly_core_opportunity':('opportunity',D('.10'),True,False),
       'quality_unfiltered':('unfiltered',D('.10'),False,True),'quality_opportunity':('opportunity',D('.10'),False,True)}


def run(out):
    args,frozen,proof,coverage=prepare();sessions,panel,*_=args;index={d:i for i,d in enumerate(sessions)}
    source=out.parent;receipt=json.loads((source/'RECEIPT.json').read_bytes())
    metrics,hashes,bridges,risks={},{},{},{};digest=hashlib.sha256()
    out.mkdir(parents=True,exist_ok=True)
    with (out/'LEDGERS.jsonl').open('wb') as ledger:
        for cost in COMMON_COSTS:
            controls={}
            with (source/'LEDGERS.jsonl').open('rb') as stream:
                for line in stream:
                    a=json.loads(line)
                    if a['scenario']==cost and a['name'] in ('etf_only_raw','opportunity_raw','unfiltered_raw'):
                        if hashlib.sha256(line).hexdigest()!=receipt['account_sha256'][cost][a['name']]:raise ValueError('control identity changed')
                        controls[a['name'][:-4]]=restore(a['daily'])
            metrics[cost],hashes[cost],bridges[cost],risks[cost]={},{},{},{}
            book={}
            for n,(base,gap,monthly_core,quality) in SPECS.items():
                policy=make_policy(ARMS[base],panel,sessions,gap=gap,core_review=monthly_core,quality=quality)
                rows=replay('prototype',SCENARIOS[cost],*args,policy=policy,allocation=CashObserver())
                book[n]=rows
                shadow,decisions=target_policy(rows,sessions,panel,D('.12'))
                risk_policy=own_risk_policy(make_policy(ARMS[base],panel,sessions,gap=gap,core_review=monthly_core,quality=quality),shadow)
                risk=replay('prototype',SCENARIOS[cost],*args,policy=risk_policy,allocation=CashObserver(risk_control=True))
                risks[cost][n]=decisions
                for suffix,data_rows in (('raw',rows),('12v',risk)):
                    name=n+'_'+suffix;metrics[cost][name]={**account_metrics(data_rows),'cash_attribution':cash_metrics(data_rows)}
                    data=serialize({'scenario':cost,'name':name,'daily':data_rows});ledger.write(data);digest.update(data);hashes[cost][name]=hashlib.sha256(data).hexdigest()
                bridges[cost][n+'_vs_'+base]=paired_bridge(rows,controls[base],panel,index)
                print(cost,n,round(metrics[cost][n+'_raw']['cagr']*100,2),round(metrics[cost][n+'_raw']['mdd']*100,2),flush=True)
            bridges[cost]['quality_opportunity_vs_quality_unfiltered']=paired_bridge(book['quality_opportunity'],book['quality_unfiltered'],panel,index)
    payload=serialize({'accounts':metrics,'paired_bridges':bridges})
    (out/'METRICS.json').write_bytes(payload);(out/'RISK_DECISIONS.json').write_bytes(serialize(risks))
    (out/'RECEIPT.json').write_bytes(serialize({'arms':tuple(metrics[COMMON_COSTS[0]]),'frozen':frozen,'historical_pool':proof,
        'source_ledger_sha256':receipt['ledgers_sha256'],'account_sha256':hashes,'ledgers_sha256':digest.hexdigest(),
        'metrics_sha256':hashlib.sha256(payload).hexdigest(),'risk_decisions_sha256':hashlib.sha256((out/'RISK_DECISIONS.json').read_bytes()).hexdigest()}))


def audit_all(out):
    audit(out,scenarios=COMMON_COSTS)
    receipt=json.loads((out/'RECEIPT.json').read_bytes());data=(out/'RISK_DECISIONS.json').read_bytes()
    if hashlib.sha256(data).hexdigest()!=receipt['risk_decisions_sha256']:raise ValueError('risk proof mismatch')
    for accounts in json.loads(data).values():
        for decisions in accounts.values():
            for r in decisions:
                if r['asof']>=r['day'] or not ZERO<D(r['scale'])<=D(1):raise ValueError('future or leveraged risk')
    args,_,_,_=prepare();sessions,panel,_,_,_,_,context,_,_=args;months=fixed_calendar(sessions,'month')
    shadows={};count=0
    with (out/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            a=json.loads(line);name=a['name'];base=name.rsplit('_',1)[0];cost=a['scenario']
            config,gap,monthly_core,quality=SPECS[base];rows=restore(a['daily']);positions={};selected=()
            p=make_policy(ARMS[config],panel,sessions,gap=gap,core_review=monthly_core,quality=quality)
            if name.endswith('_raw'):shadows[(cost,base)]=rows
            else:
                shadow,_=target_policy(shadows.pop((cost,base)),sessions,panel,D('.12'));p=own_risk_policy(p,shadow)
            for row in rows:
                day=row['day'];selected,_,weights,trace=p(day,context[day],selected,positions,day in months)
                if serialize(weights)!=serialize(row['targets']) or serialize(trace)!=serialize(row['policy_trace']):raise ValueError('sensitivity own account signal mismatch')
                positions=row['positions'];count+=1
    p=out/'AUDIT.json';result=json.loads(p.read_bytes());result.update(own_signal_days=count,causal_risk='PASS')
    p.write_bytes(serialize(result));print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--audit',action='store_true');o=p.parse_args();out=LOCAL/TASK/'sensitivity'
    audit_all(out) if o.audit else run(out)
