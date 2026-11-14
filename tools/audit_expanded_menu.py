"""Recalculate delivered rows from frozen inputs and check menu invariants."""
import csv, json
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZipFile
from tools.build_expanded_menu import OUT, ARCHIVE, PERIODS, read_bars, recommend

def load(name):
    with (OUT/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def main():
    candidates=load('CANDIDATES.csv'); suggestions=load('SUGGESTIONS.csv'); blanks=load('USER_SELECTION_TEMPLATE.csv')
    assert len(candidates)==160 and len(blanks)==4
    assert all(not any(r[k] for k in ('user_theme','user_fixed_candidates','user_notes')) for r in blanks)
    manifest=json.loads((OUT/'SOURCES.json').read_text(encoding='utf-8'))
    with ZipFile(ARCHIVE) as z:
        members=defaultdict(list)
        for name in z.namelist():members[Path(name).name.lower()].append(name)
        calendar=sorted(read_bars(z,members['spy.us.txt'][0]))
        for p,(cutoff,decision,stamp) in PERIODS.items():
            day=cutoff.replace('-',''); i=calendar.index(day); span=calendar[i-126:i+1]
            assert stamp<=day and manifest['only_prices_through']=='2025-06-30'
            for kind in ('ETF','STOCK'):
                group=[r for r in candidates if r['period']==p and r['kind']==kind]
                assert len(group)==20 and [int(r['rank']) for r in group]==list(range(1,21))
                assert group==sorted(group,key=lambda r:(-D(r['return126']),r['ticker']))
                for r in group:
                    assert r['cutoff']==cutoff and r['decision_day']==decision and r['snapshot']==stamp
                    match=members[r['ticker'].lower()+'.us.txt']; assert len(match)==1
                    bars=read_bars(z,match[0]); assert all(d in bars for d in span)
                    close=bars[day][0]; avg=sum((bars[d][0]*bars[d][1] for d in calendar[i-19:i+1]),D(0))/20
                    assert close>=5 and avg>=10000000
                    assert close==D(r['adjusted_price_proxy']) and avg==D(r['avg20_dollar_volume_proxy'])
                    assert close/bars[span[0]][0]-1==D(r['return126'])
                    assert r['ticker']!='SOXX'
            delivered=[r for r in suggestions if r['period']==p]
            for r in delivered:
                assert any((r['kind'],r['ticker'],r['rank'])==(c['kind'],c['ticker'],c['rank']) for c in candidates if c['period']==p)
            etfs=[dict(r,sector_key=r['industry'].upper()) for r in candidates if r['period']==p and r['kind']=='ETF']
            stocks=[dict(r,sector_key=r['industry'].upper()) for r in candidates if r['period']==p and r['kind']=='STOCK']
            assert [(r['kind'],r['ticker']) for r in delivered]==[(r['kind'],r['ticker']) for r in recommend(etfs,stocks)]
            assert len(delivered)<=10 and sum(r['kind']=='ETF' for r in delivered)<=5 and sum(r['kind']=='STOCK' for r in delivered)<=5
            assert manifest['summary'][p]['TSM']['status']=='QUALIFIED' and manifest['summary'][p]['TSM']['rank']>20
    print('PASS: 160 selected rows recalculated; four cutoffs, ranks, rules, suggestions, TSM and blank user choices')

if __name__=='__main__':main()
