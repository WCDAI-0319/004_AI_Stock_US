"""Verify saved gate decisions and independently reprice first-round effects."""
import csv,json,hashlib
from collections import defaultdict
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZipFile
from tools.quality_first import OUT,ROOT,ARCHIVE
from CODE.cash_ledger import public_fee,section31_rate
def load(n):
    with (OUT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def main():
    top=load('TOP20.csv');rec=load('TOP10.csv');elig=load('ELIGIBILITY.csv');counts=load('COUNTS.csv');effect=load('PAIRED_EFFECTS.csv');selections=load('METHOD_SELECTIONS.csv');windows={r['period']:r for r in counts};index={(r['period'],r['ticker']):r for r in elig}
    for p in windows:
        a=[r for r in top if r['period']==p];b=[r for r in rec if r['period']==p];assert len(a)==20 and len(b)<=10 and {r['ticker'] for r in b}<={r['ticker'] for r in a}
        assert a==sorted(a,key=lambda r:(-D(r['score']),r['ticker']))
        for r in a+b:
            e=index[p,r['ticker']];assert e['Q1']=='True'
            if r['kind']=='STOCK':
                assert r['filed'].replace('-','')<windows[p]['cutoff'];assert D(r['fcf_margin'])>0
                assert (date.fromisoformat(windows[p]['cutoff'][:4]+'-'+windows[p]['cutoff'][4:6]+'-'+windows[p]['cutoff'][6:])-date.fromisoformat(r['filed'])).days<=150
    selected=defaultdict(list)
    for r in selections:selected[r['period'],r['method']].append(r['ticker'])
    for p in windows:
        for m,rs in [('PRIMARY_TOP20',[r for r in top if r['period']==p]),('PRIMARY_MOM_TOP10',[r for r in top if r['period']==p][:10])]:selected[p,m]=[r['ticker'] for r in rs]
        for s in ('SPY','QQQ','SMH'):selected[p,s]=[s]
    symbols=set(s for ss in selected.values() for s in ss);bars={}
    with ZipFile(ARCHIVE) as z:
        names={Path(n).name.lower():n for n in z.namelist()}
        for s in symbols:
            data={}
            with z.open(names[s.lower()+'.us.txt']) as f:
                f.readline()
                for line in f:
                    x=line.decode('ascii').strip().split(',');day=x[2]
                    if day>'20251231':break
                    if day>='20230101':data[day]=(D(x[4]),D(x[7]))
            bars[s]=data
    for e in effect:
        w=windows[e['period']];day=w['mark'] if e['label']=='MARK_CLOSE' else w['exit'];column=1 if e['label']=='MARK_CLOSE' else 0;values=[]
        for s in selected[e['period'],e['method']]:
            if not day or w['entry'] not in bars[s] or day not in bars[s]:continue
            entry=bars[s][w['entry']][0];end=bars[s][day][column];sale=D(10000)/(entry*D('1.001'))*end*D('.999');c=int(e['commission_bps']);buy,_=public_fee(D(10000),False,D(0),commission_bps=c);d=date.fromisoformat(day[:4]+'-'+day[4:6]+'-'+day[6:]);sell,reg=public_fee(sale,True,section31_rate(d),commission_bps=c);values.append((sale-sell-reg)/(D(10000)+buy)-1)
        assert len(values)==int(e['calculated'])
        if e['net_proxy']:assert sum(values,D(0))/len(values)==D(e['net_proxy'])
        if e['period']=='2025Q4' and e['label']=='NEXT_OPEN_EXIT':assert not e['net_proxy'] and not values
    drawdowns=[]
    for p,w in windows.items():
        names=selected[p,'Q1_M1_DEDUP'];days=sorted(d for d in bars['SPY'] if w['entry']<=d<=w['mark']);peak=D(1);mdd=D(0);valid=True
        for d in days:
            if not names or any(d not in bars[s] or w['entry'] not in bars[s] for s in names):valid=False;break
            value=sum((bars[s][d][1]/bars[s][w['entry']][0] for s in names),D(0))/len(names);peak=max(peak,value);mdd=min(mdd,value/peak-1)
        drawdowns.append({'period':p,'method':'Q1_M1_DEDUP','daily_close_price_proxy_mdd':str(mdd) if valid else '', 'status':'GROSS_ADJUSTED_PRICE_PATH_ONLY_NOT_FULL_ACCOUNT' if valid else 'UNKNOWN_MISSING_BARS'})
    with (OUT/'HOLDING_DRAWDOWN.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(drawdowns[0]));w.writeheader();w.writerows(drawdowns)
    assert all(not r['focus'] and not r['final_list'] for r in load('USER_CHOICES.csv'))
    for r in load('LONGRUN_EFFECTS.csv'):
        if r['period']=='2025Q4' and r['label']=='NEXT_OPEN_EXIT':assert not r['net_proxy']
    hashes=json.loads((OUT/'HASHES.json').read_text())
    for n,h in hashes.items():assert hashlib.sha256((ROOT/n if '/' in n else OUT/n).read_bytes()).hexdigest()==h,n
    result={'status':'PASS_PROXY_RECONCILIATION','quarters':8,'top20':len(top),'top10':len(rec),'effects_repriced':len(effect),'longrun_quarters':len(load('LONGRUN_COUNTS.csv')),'hypotheses':10,'limitations':'Does not admit raw rights, original financial filing versions, full PIT or broker fees'}
    (OUT/'AUDIT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
