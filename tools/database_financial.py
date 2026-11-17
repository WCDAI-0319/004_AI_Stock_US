"""Financial periods from stored US-GAAP/IFRS contexts; never synthesize TTM."""
from collections import defaultdict
from datetime import date
from decimal import Decimal as D
import json
REVENUE=('RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet','RevenueFromContractWithCustomerIncludingAssessedTax','Revenue')
CFO=('NetCashProvidedByUsedInOperatingActivities','CashFlowsFromUsedInOperatingActivities')
CAPEX=('PaymentsToAcquirePropertyPlantAndEquipment','PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities')
FORMS={'10-K','10-Q','20-F','6-K','10-K/A','10-Q/A','20-F/A','6-K/A'}
def select_contexts(values,cutoff):
    groups=defaultdict(list)
    for r in values:
        x=r['context'];filed=x.get('filed','')
        if filed<cutoff.isoformat() and x.get('form') in FORMS and r['unit'] in ('USD','EUR','TWD'):groups[filed,x['accn'],x['form']].append(r)
    if not groups:return {'status':'UNKNOWN_NO_COMPATIBLE_FILING'}
    key=max(groups);filed,accn,form=key;base={'filed':filed,'accession':accn,'form':form,'accepted':None,'first_available':'FILED_DAY_PROXY'}
    if (cutoff-date.fromisoformat(filed)).days>150:return dict(base,status='MISSING_OR_STALE')
    rows=groups[key];facts=defaultdict(set)
    for r in rows:
        x=r['context'];start=x.get('start');end=x.get('end')
        if start and end and end<filed:facts[(r['tag'],start,end,r['unit'])].add(D(str(x['val'])))
    periods=[(s,e,u) for tag,s,e,u in facts if tag in CFO]
    if not periods:return dict(base,status='MISSING_COMPARABLE_CFO')
    start,end,unit=max(periods,key=lambda x:(x[1],x[0]));duration=(date.fromisoformat(end)-date.fromisoformat(start)).days
    if not 60<=duration<=390:return dict(base,status='UNSUPPORTED_PERIOD')
    def val(tags,s,e):
        for tag in tags:
            v=facts.get((tag,s,e,unit),set())
            if len(v)==1:return next(iter(v))
        return None
    rev=val(REVENUE,start,end);cfo=val(CFO,start,end);capex=val(CAPEX,start,end)
    prior=[(s,e) for tag,s,e,u in facts if tag in REVENUE and u==unit and abs((date.fromisoformat(start)-date.fromisoformat(s)).days-365)<=10 and abs((date.fromisoformat(end)-date.fromisoformat(e)).days-365)<=10]
    old=val(REVENUE,*max(set(prior))) if prior else None
    if rev is None or old is None or cfo is None or capex is None or rev<=0 or old<=0 or capex<0:return dict(base,status='MISSING_COMPARABLE_REVENUE_OR_TOTAL_CAPEX',unit=unit,period_start=start,period_end=end)
    margin=(cfo-capex)/rev
    return dict(base,status='ELIGIBLE' if margin>0 else 'NONPOSITIVE_FCF',growth=rev/old-1,margin=margin,cfo=cfo,capex=capex,revenue=rev,unit=unit,period_start=start,period_end=end,period_kind='ANNUAL' if duration>=330 else 'REPORTED_QUARTER_OR_YTD_NOT_TTM')
def get_contexts(c,cik,source_id=None):
    query="SELECT payload FROM observations WHERE kind='financial_context_v2' AND json_extract(payload,'$.cik')=?"
    args=[cik]
    if source_id is not None:query+=' AND source_id=?';args.append(source_id)
    return [json.loads(r[0]) for r in c.execute(query,args)]

def legacy_records(values):
    """Reconstruct the frozen original parser's input from normalized database rows."""
    from CODE.gim_satellite_inputs import REVENUE,CFO,CAPEX,UTILITY_CAPEX,INCOME
    standard=set((*REVENUE,*CFO,*CAPEX,*UTILITY_CAPEX,*INCOME,'Assets'))
    records={}
    for r in values:
        x=r['context'];tag=r['tag']
        if r['unit']!='USD' or x.get('form') not in ('10-K','10-Q'):continue
        if not ((r['taxonomy']=='us-gaap' and tag in standard) or (r['taxonomy']=='dei' and tag=='EntityPublicFloat')):continue
        key=x['accn'];record=records.setdefault(key,(date.fromisoformat(x['filed']),x['form'],defaultdict(set)))
        start=date.fromisoformat(x['start']) if 'start' in x else None
        record[2][tag,start,date.fromisoformat(x['end'])].add(D(str(x['val'])))
    return records
