"""Independent saved-output and selected-bar reconciliation."""
import csv,json,hashlib
from collections import defaultdict
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZipFile
from CODE.cash_ledger import public_fee,section31_rate
from tools.quarterly_selection import ROOT,OUT,ARCHIVE

def rows(n):
    with (OUT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def main():
    top=rows('TOP20.csv');rec=rows('TOP10.csv');labels=rows('LABELS.csv');effects=rows('EFFECTS.csv');sources=json.loads((OUT/'SOURCES.json').read_text(encoding='utf-8'))
    assert len(top)==160 and len(sources['summary'])==8
    for p,s in sources['summary'].items():
        g=[r for r in top if r['period']==p];r=[r for r in rec if r['period']==p]
        assert len(g)==20 and len(r)<=10
        assert {a['ticker'] for a in r}<={a['ticker'] for a in g}
        assert [int(a['rank']) for a in g]==list(range(1,21))
        assert g==sorted(g,key=lambda a:(-D(a['combined_score']),a['kind']!='ETF',a['ticker']))
        assert not {'SOXX','ARKW','RGC','DXYZ'}.intersection(a['ticker'] for a in r)
        if p.startswith('2025'):assert 'ARKF' not in {a['ticker'] for a in r}
        for a in g:
            assert a['snapshot']<=a['cutoff']<a['entry']<='20251231'
            assert D(a['close_proxy'])>=5 and D(a['avg20_dollar_proxy'])>=10000000
            if a['financial_observed']=='True':
                cutoff=date.fromisoformat(a['cutoff'][:4]+'-'+a['cutoff'][4:6]+'-'+a['cutoff'][6:]);filed=date.fromisoformat(a['filed'])
                assert filed<cutoff and (cutoff-filed).days<=150
            else:assert not a['growth'] and not a['fcf_margin'] and not a['blend_score']
    symbols={r['ticker'] for r in top};bars={}
    with ZipFile(ARCHIVE) as z:
        names={Path(n).name.lower():n for n in z.namelist()}
        for symbol in symbols|{'SPY'}:
            data={}
            with z.open(names[symbol.lower()+'.us.txt']) as f:
                f.readline()
                for line in f:
                    parts=line.decode('ascii').strip().split(',');d=parts[2]
                    if d>'20251231':break
                    if d>='20221201':data[d]=tuple(D(v) for v in parts[4:9])
            bars[symbol]=data
    calendar=sorted(bars['SPY'])
    for r in top:
        b=bars[r['ticker']];i=calendar.index(r['cutoff']);days=calendar[i-126:i+1]
        assert len(days)==127 and all(d in b for d in days)
        assert b[days[-1]][3]/b[days[0]][3]-1==D(r['return126'])
        assert sum((b[d][3]*b[d][4] for d in days[-20:]),D(0))/20==D(r['avg20_dollar_proxy'])
    buckets=defaultdict(list)
    for r in labels:
        assert r['entry_day']<='20251231' and (not r['endpoint_day'] or r['endpoint_day']<='20251231')
        if r['period']=='2025Q4' and r['label']=='NEXT_OPEN_EXIT':assert not r['net_proxy'] and not r['endpoint_day']
        if r['net_proxy']:
            entry=D(r['entry_open_proxy']);exit=D(r['endpoint_price_proxy']);n=D(10000);buyprice=entry*D('1.001');sale=n/buyprice*exit*D('.999')
            day=r['endpoint_day'];commission=int(r['commission_bps']);sellrate=section31_rate(date.fromisoformat(day[:4]+'-'+day[4:6]+'-'+day[6:]))
            cf,_=public_fee(n,False,D(0),commission_bps=commission);sf,reg=public_fee(sale,True,sellrate,commission_bps=commission)
            assert (sale-sf-reg)/(n+cf)-1==D(r['net_proxy'])
        buckets[(r['period'],r['method'],r['label'],r['commission_bps'])].append(r)
    for r in effects:
        group=buckets[(r['period'],r['method'],r['label'],r['commission_bps'])];values=[D(x['net_proxy']) for x in group if x['net_proxy']]
        assert len(group)==int(r['n_total']) and len(values)==int(r['n_calculable'])
        if r['complete_net_proxy']:assert len(values)==len(group) and sum(values,D(0))/len(values)==D(r['complete_net_proxy'])
        else:assert not group or len(values)<len(group)
    assert all(not r['user_focus'] and not r['user_final_list'] for r in rows('USER_CHOICES.csv'))
    hashes=json.loads((OUT/'HASHES.json').read_text())
    for n,h in hashes.items():
        if n=='predecessor_menu':p=ROOT/'RESULTS/us-halfyear-expanded-candidate-menu-20261114/CANDIDATES_REVIEWED.csv'
        else:p=ROOT/n if '/' in n else OUT/n
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h,n
    result={'status':'PASS_EXPLORATORY_PROXY_CHECKS','top20_rows':len(top),'top10_rows':len(rec),'labels':len(labels),'effect_rows':len(effects),'source_prices_recomputed':160,'financial_and_date_checks':True,'2026_price_reads':0,'limitations':'Checks do not validate raw price methodology, rights, PIT completeness or real broker costs'}
    (OUT/'AUDIT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
