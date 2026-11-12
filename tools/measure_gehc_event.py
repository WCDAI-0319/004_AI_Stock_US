"""Measure the GEHC spin-off open on the exact saved ON/OFF event positions."""
import csv,json
from decimal import Decimal as D
from pathlib import Path
from tools.attribute_nine_stock import ROOT,digest

OUT=ROOT/'RESULTS/us-c2-on-price-rights-materiality-20261113'
LOCAL=ROOT/'DATA/local/us-c2-on-price-rights-materiality-20261113'
EXPECTED={'20230103':'39d3456f72167accb3227aff06ac8899e772f3cea46d188d18f44fc6b776e27a','20230104':'f948272b04a9090ebe3781a0bdb2affb15eabb03346897365411c93befe176af','20240401':'4e7c7c5a42ee481271454f67da1e8e8a78301378d65b9e8c1fce14a0f3e34715'}

def event_overnight(proxy_prev,proxy_open,raw_prev,raw_open,child_open,ratio,exposure,nav):
    proxy_return=proxy_open/proxy_prev-1
    parent_return=raw_open/raw_prev-1
    combined_return=(raw_open+child_open*ratio)/raw_prev-1
    delta=exposure*(combined_return-proxy_return)
    return {'proxy_parent_overnight':proxy_return,'raw_parent_overnight':parent_return,'raw_parent_plus_child_overnight':combined_return,'difference_in_account_nav_fraction':delta,'difference_in_usd_at_open_proxy_scale':delta*nav}

def cta_close(day):
    p=LOCAL/f'CTA.Summary.EODSUM.{day}.csv'
    if digest(p)!=EXPECTED[day]:raise ValueError('CTA hash mismatch')
    with p.open(encoding='utf-8-sig',newline='') as f:
        first=next(f).strip()
        rows=[r for r in csv.DictReader(f) if (r.get('Symbol') or '')=='GE' and r['Msg Cat/Type']=='ConsolidatedEODSummary']
    if not rows:raise ValueError('missing consolidated GE')
    row=rows[-1]
    return {'close':D(row['lastClosePrice']),'time':row['TransTime'],'header':first,'sha256':EXPECTED[day],'symbol':'GE','open_is_missing':not bool(row['openPrice'])}

def main():
    cta0,cta1=cta_close('20230103'),cta_close('20230104')
    rows=list(csv.DictReader((OUT/'EVENT_WINDOWS.csv').open(encoding='utf-8')))
    values={}
    for account in ('ON','OFF'):
        prev=next(r for r in rows if r['account']==account and r['event']=='GE_GEHC' and r['day']=='2023-01-03')
        event=next(r for r in rows if r['account']==account and r['event']=='GE_GEHC' and r['day']=='2023-01-04')
        vals=event_overnight(D(prev['proxy_close']),D(event['proxy_open']),cta0['close'],D('68.41'),D('54.13'),D(1)/3,D(event['prior_proxy_exposure']),D(event['prior_nav']))
        vals.update({'prior_proxy_exposure':D(event['prior_proxy_exposure']),'prior_nav':D(event['prior_nav']),'prior_proxy_shares':event['prior_proxy_shares'],'proxy_close_to_close':D(event['proxy_close'])/D(prev['proxy_close'])-1,'raw_parent_close_to_close':cta1['close']/cta0['close']-1})
        values[account]=vals
    receipt=json.loads((LOCAL/'official_receipts.json').read_text(encoding='utf-8'))
    if receipt['items']['gehc_8937.pdf'].get('sha256')!='76aba18012fd0e8f5a4914604d7193837079fea42dddadbd036ed95d77c43f03':raise ValueError('issuer evidence mismatch')
    doc={'basis':'GEHC opening price and GE opening price from GE issuer Form 8937 example; previous day GE last consolidated CTA. No fees, taxes, rounding, actual broker booking or future trades. Proxy share count not a real legal share count. Difference is opening-mark sensitivity, not corrected strategy PnL or a bound.','cta_prior':cta0,'cta_event':cta1,'ge_open':D('68.41'),'gehc_open':D('54.13'),'distribution_ratio':'1/3','accounts':values,'official_source_sha256':receipt['items']['gehc_8937.pdf']['sha256']}
    (OUT/'GEHC_OPEN_MATERIALITY.json').write_text(json.dumps(doc,default=str,indent=2)+'\n',encoding='utf-8')
    cta2=cta_close('20240401')
    out2={}
    for account in ('ON','OFF'):
        prev=next(r for r in rows if r['account']==account and r['event']=='GE_GEV' and r['day']=='2024-04-01')
        event=next(r for r in rows if r['account']==account and r['event']=='GE_GEV' and r['day']=='2024-04-02')
        val=event_overnight(D(prev['proxy_close']),D(event['proxy_open']),cta2['close'],D('140.53'),D('142.85'),D(1)/4,D(event['prior_proxy_exposure']),D(event['prior_nav']))
        val.update({'prior_proxy_exposure':D(event['prior_proxy_exposure']),'prior_nav':D(event['prior_nav']),'prior_proxy_shares':event['prior_proxy_shares']})
        out2[account]=val
    gev=receipt['items']['gev_8937.pdf']
    if gev.get('sha256')!='245126b0d010219c0a26dc85532f84c7c3c9f2d0e1391039a0a1315d8993c8ad':raise ValueError('GEV evidence mismatch')
    doc2={'basis':'GE and GEV opening prices from GE Form 8937, prior GE consolidated CTA. Opening comparison only; similar return does not prove complete event accounting or license adjusted OHLCV. Do not add GEV again to adjusted proxy.','cta_prior':cta2,'ge_open':D('140.53'),'gev_open':D('142.85'),'distribution_ratio':'1/4','accounts':out2,'official_source_sha256':gev['sha256']}
    (OUT/'GEV_OPEN_MATERIALITY.json').write_text(json.dumps(doc2,default=str,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'GEHC':doc,'GEV':doc2},default=str,indent=2))
if __name__=='__main__':main()
