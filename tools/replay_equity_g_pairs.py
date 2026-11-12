"""Paired stock ETF selection, holding and market-defense accounts."""
import hashlib
import json
from pathlib import Path
from tools.replay_equity_etf_rotation import (TASK, COMMON_COSTS, SCENARIOS, D, LOCAL, ZERO,
    prepare, calendar, make_policy, replay, serialize, account_metrics, cash_metrics, CashObserver,
    target_policy, assert_quote_coverage)
from tools.replay_c2_portfolio_optimization import audit, paired_bridge


def run(out):
    args, frozen, coverage=prepare()
    sessions,panel,bank,pool,quarters,candidates,context,groups,end=args
    no_g={day:{**info,'cap':D(1)} for day,info in context.items()}
    by_g={True:args,False:(sessions,panel,bank,pool,quarters,candidates,no_g,groups,end)}
    metrics,hashes,bridges,decisions={},{},{},{}
    digest=hashlib.sha256();index={d:i for i,d in enumerate(sessions)}
    out.mkdir(parents=True,exist_ok=True)
    with (out/'LEDGERS.jsonl').open('wb') as stream:
        for cost in COMMON_COSTS:
            scenario=SCENARIOS[cost];commission,slip,_=scenario
            hurdle=max(D('.05'),D(8*(commission+slip))/10000)
            metrics[cost],hashes[cost],bridges[cost],decisions[cost]={},{},{},{}
            book={}
            for selector in ('L','P'):
                for holding,frequency in (('Q','quarter'),('Q','halfyear'),('B','month')):
                    for enabled in (True,False):
                        name=f'{selector}_{holding}_{frequency}_{"G" if enabled else "noG"}'
                        current=by_g[enabled];reviews=calendar(sessions,frequency)
                        policy=make_policy(selector,holding,reviews,hurdle)
                        rows=replay('prototype',scenario,*current,policy=policy,rebalance_calendar=reviews,allocation=CashObserver())
                        book[name]=rows
                        p,scales=target_policy(rows,sessions,panel,D('.12'))
                        risk=replay('prototype',scenario,*current,policy=p,allocation=CashObserver(risk_control=True))
                        decisions[cost][name]=scales
                        for suffix,values in (('raw',rows),('12v',risk)):
                            key=name+'_'+suffix
                            previous={}
                            for row in values:
                                assert_quote_coverage(row,previous,context[row['day']]['raw_observed'])
                                previous=row['positions']
                            metrics[cost][key]={**account_metrics(values),'cash_attribution':cash_metrics(values)}
                            data=serialize({'scenario':cost,'name':key,'daily':values})
                            stream.write(data);digest.update(data);hashes[cost][key]=hashlib.sha256(data).hexdigest()
                        print(cost,name,round(metrics[cost][name+'_raw']['cagr']*100,3),flush=True)
            for selector in ('L','P'):
                for holding,frequency in (('Q','quarter'),('Q','halfyear'),('B','month')):
                    a=f'{selector}_{holding}_{frequency}_G';b=f'{selector}_{holding}_{frequency}_noG'
                    bridges[cost][a+'_vs_noG']=paired_bridge(book[a],book[b],panel,index)
    payload=serialize({'accounts':metrics,'paired_bridges':bridges})
    (out/'METRICS.json').write_bytes(payload)
    (out/'RECEIPT.json').write_bytes(serialize({'arms':tuple(metrics[COMMON_COSTS[0]]),'frozen':frozen,'universe':coverage,
        'account_sha256':hashes,'ledgers_sha256':digest.hexdigest(),'metrics_sha256':hashlib.sha256(payload).hexdigest()}))


def audit_all(out):
    audit(out,scenarios=COMMON_COSTS)
    checked=0
    with (out/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            account=json.loads(line)
            if not account['name'].endswith('_12v'):continue
            for row in account['daily']:
                trace=row['policy_trace'];asof=trace['source_asof']
                if (asof is not None and asof>=row['day']) or not ZERO<D(trace['risk_multiplier'])<=D(1):
                    raise ValueError('risk matching used future data or leverage')
                for clock in ('preopen','at_submission'):
                    if abs(sum(map(D,row['allocation'][clock].values()),ZERO)-D(row['opening_buying_power']))>D('1e-16'):
                        raise ValueError('cash clock mismatch')
                checked+=1
    p=out/'AUDIT.json';result=json.loads(p.read_bytes())
    result.update(causal_risk_account_days=checked,causal_risk_and_cash_clocks='PASS')
    p.write_bytes(serialize(result));print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--audit',action='store_true');opt=parser.parse_args()
    out=LOCAL/TASK/'g_pairs'
    audit_all(out) if opt.audit else run(out)
