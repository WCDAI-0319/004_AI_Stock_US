"""Extract saved half-year rank snapshots without strategy replay or 2026 prices."""
import csv,hashlib,json
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from tools.attribute_nine_stock import ROOT,digest,load_verified
from tools.replay_equity_etf_rotation import prepare,ordered
from tools.replay_gim_timing import ARCHIVE
from tools.replay_second_pit import verified
from tools.evaluate_watchlist_timing import LOCAL,load_prices

TASK='us-four-halfyear-ranking-extract-20261113'
ETF='us-c2-equity-etf-rotation-research-20261112'
STOCK='us-c2-etf-stock-opportunity-continue-20261113'
PERIODS={'2024-H1':'2024-01-02','2024-H2':'2024-07-01','2025-H1':'2025-01-02','2025-H2':'2025-07-01'}
NAMES={'SPY':'SPDR S&P 500 ETF','QQQ':'Invesco QQQ Trust','SMH':'VanEck Semiconductor ETF','SOXX':'iShares Semiconductor ETF',
'XLB':'Materials Select Sector SPDR','XLC':'Communication Services Select Sector SPDR','XLE':'Energy Select Sector SPDR','XLF':'Financial Select Sector SPDR','XLI':'Industrial Select Sector SPDR','XLK':'Technology Select Sector SPDR','XLP':'Consumer Staples Select Sector SPDR','XLRE':'Real Estate Select Sector SPDR','XLU':'Utilities Select Sector SPDR','XLV':'Health Care Select Sector SPDR','XLY':'Consumer Discretionary Select Sector SPDR','IWM':'iShares Russell 2000 ETF','EFA':'iShares MSCI EAFE ETF','EEM':'iShares MSCI Emerging Markets ETF'}
THEMES={'QQQ':'Nasdaq-100／成長','SPY':'美國大型股','SMH':'半導體','SOXX':'半導體（現行排除）','XLB':'原物料','XLC':'通訊服務','XLE':'能源','XLF':'金融','XLI':'工業','XLK':'科技','XLP':'必需消費','XLRE':'不動產','XLU':'公用事業','XLV':'醫療保健','XLY':'非必需消費','IWM':'美國小型股','EFA':'已開發市場','EEM':'新興市場'}

def read_csv(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def snapshot(rows,day):
 indexes=[i for i,x in enumerate(rows) if x['day']==day]
 if len(indexes)!=1 or not indexes[0]:raise ValueError(f'missing unique session {day}')
 i=indexes[0];r=rows[i]
 if r['asof']!=rows[i-1]['day'] or r['asof']>=day:raise ValueError('noncausal cutoff')
 return r,rows[i-1]

def events(r,prev,s):
 f=[x for x in r['executions'] if x['symbol']==s]
 return {'model_selected':s in r['selected'],'held_before_shares':prev['positions'].get(s,0),'held_after_shares':r['positions'].get(s,0),
         'fill_buy_shares':sum(x['shares'] for x in f if x['shares']>0),'fill_sell_shares':sum(-x['shares'] for x in f if x['shares']<0),
         'order_status':';'.join(x['status'] for x in f),'unfilled_shares':sum(abs(x['remainder']) for x in f),
         'excluded_reasons':';'.join(x['reason'] for x in r['excluded'] if x['symbol']==s)}

def main():
 out=ROOT/'RESULTS'/TASK;es=json.loads((ROOT/'RESULTS'/ETF/'SOURCES.json').read_bytes())['main'];ss=json.loads((ROOT/'RESULTS'/STOCK/'SOURCES.json').read_bytes())
 er=load_verified(LOCAL/ETF/'LEDGERS.jsonl',es,{('25c_10s','L_Q_raw')})[('25c_10s','L_Q_raw')]
 sr=load_verified(LOCAL/STOCK/'LEDGERS.jsonl',ss,{('25c_10s','absolute63_raw'),('25c_10s','absolute63_quality_raw')})
 args,_,coverage=prepare();sessions,panel,_,_,_,_,context,_,_=args
 lookup={d.isoformat():d for d in context};idx={d:i for i,d in enumerate(sessions)}
 if digest(ARCHIVE)!=ss['frozen']['archive_sha256']:raise ValueError('archive hash mismatch')
 early=ROOT/'DATA/local/us-pit-sector-30slot-20261107/q1-2017/PROXY_2017Q1_CANDIDATE_AUDIT.csv'
 if digest(early)!=ss['historical_pool']['2016_identity_sha256']:raise ValueError('historical identity mismatch')
 names=dict(NAMES)
 for row in read_csv(early):
  if row['symbol'] and row['filing_holding_name']:names.setdefault(row['symbol'],row['filing_holding_name'])
 migration=ROOT/'DATA/local/us-m-historical-universe-quality-migration-20261108/migration.json'
 data=verified('DATA/local/us-m-historical-universe-quality-migration-20261108/migration.json')['dates']['2020-01-30']
 for sector in ('XLK','XLI','XLU'):
  for row in data[sector]['dynamic']['rows']:
   s=row['identity']['ticker'];names.setdefault(s,row.get('name') or row['identity'].get('issuer') or '')
 groups=ss['historical_pool']['groups'];groupname={'XLK':'半導體','XLI':'工業','XLU':'公用事業'}
 soxx=load_prices(ARCHIVE,{'SOXX':'20160104'})['SOXX']
 ranking=[];actual=[];summary={}
 def emit(period,day,kind,model,origin,scores,seq,record,prev,universe,eligible,score_kind):
  n=len(seq);info={'asof':record['asof'],'decision_day':day,'candidate_total':universe,'ranked_total':n,'pre_score_eligible':eligible,'shown':min(20,n)}
  summary.setdefault(period,{})[model]=info
  for i,s in enumerate(seq[:20],1):
   e=events(record,prev,s) if origin!='NEW_RETURN_DIAGNOSTIC' else dict.fromkeys(('model_selected','held_before_shares','held_after_shares','fill_buy_shares','fill_sell_shares','order_status','unfilled_shares','excluded_reasons'),'')
   group=THEMES.get(s,'') if kind=='ETF' else groupname.get(groups.get(s),'UNKNOWN')
   ranking.append({'period':period,'decision_day':day,'asof':record['asof'],'type':kind,'model':model,'origin':origin,
    'candidate_total':universe,'pre_score_eligible':eligible,'ranked_total':n,'rank':i,'top10':i<=10,
    'ticker':s,'name':names.get(s,''),'industry':group,'score_kind':score_kind,'score':str(scores[s]),**e})
 def actuals(period,day,model,r,prev):
  tickers=set(r['selected'])|{s for s,q in r['positions'].items() if q}|{s for s,q in prev['positions'].items() if q}|{x['symbol'] for x in r['executions']}
  for s in sorted(tickers):
   e=events(r,prev,s)
   if not(e['model_selected'] or e['held_before_shares'] or e['held_after_shares'] or e['order_status']):continue
   actual.append({'period':period,'decision_day':day,'asof':r['asof'],'model':model,'ticker':s,'name':names.get(s,''),'industry':THEMES.get(s,groupname.get(groups.get(s),'')),**e})
 for period,day in PERIODS.items():
  e,ep=snapshot(er,day);dt=lookup[day];info=context[dt];scores=info['scores']['L'];seq=ordered(scores)
  if not e['policy_trace']['review'] or seq!=e['policy_trace']['ranking']:raise ValueError(f'ETF rank differs {day}')
  for s,v in e['policy_trace']['score'].items():
   if D(v)!=scores[s]:raise ValueError(f'ETF saved score differs {day} {s}')
  emit(period,day,'ETF','ETF_L_Q','SAVED_RANK_SCORE_RECONSTRUCTED',scores,seq,e,ep,17,len(e['policy_trace']['qualified']),'126_session_return')
  # Broader historical return view of the same 17 pre-registered ETFs, without original trend/momentum screen.
  allscores=info['all_scores']['L'];fullseq=ordered(allscores)
  emit(period,day,'ETF','ETF_6M_SUPPLEMENT','NEW_RETURN_DIAGNOSTIC',allscores,fullseq,e,ep,17,len(allscores),'126_session_return')
  actuals(period,day,'ETF_L_Q',e,ep)
  # SOXX is a separate prior historical ETF, not added to the present ranking or pool.
  i=idx[dt];end=sessions[i-1].strftime('%Y%m%d');start=sessions[i-127].strftime('%Y%m%d')
  if end not in soxx or start not in soxx:raise ValueError('SOXX historical quote missing')
  summary[period]['SOXX_HISTORICAL_EXCLUDED']={'asof':e['asof'],'decision_day':day,'score':str(soxx[end].close/soxx[start].close-D(1)),'scope':'HISTORICAL_ONLY_EXCLUDED_FROM_CURRENT_UNIVERSE'}
  for model,name in [('STOCK_ABSOLUTE63','absolute63_raw'),('STOCK_QUALITY63','absolute63_quality_raw')]:
   r,prev=snapshot(sr[('25c_10s',name)],day)
   if r['asof']!=e['asof'] or not r['policy_trace']['review']:raise ValueError('stock asof/review mismatch')
   sscores={s:D(v) for s,v in r['policy_trace']['scores'].items()};positive={s:v for s,v in sscores.items() if v>0};ranked=sorted(positive,key=lambda s:(-positive[s],s))
   selected=r['policy_trace']['selected_stock']
   if selected!=ranked[:1]:raise ValueError('saved stock score/selection mismatch')
   emit(period,day,'STOCK',model,'SAVED_RANK_FROM_SCORES',positive,ranked,r,prev,len(groups),r['policy_trace']['eligible_count'],'63_session_return')
   actuals(period,day,model,r,prev)
 fields=list(ranking[0]);
 with (out/'RANKINGS.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields);w.writeheader();w.writerows(ranking)
 with (out/'ACTUAL_POSITIONS_ORDERS.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,list(actual[0]));w.writeheader();w.writerows(actual)
 sources={'research_window':'2017-2025','holdout':'2026_SEALED','cutoffs':summary,'etf':{'task':ETF,'ledger_sha256':es['ledgers_sha256'],'account_sha256':es['account_sha256']['25c_10s']['L_Q_raw']},'stocks':{'task':STOCK,'ledger_sha256':ss['ledgers_sha256'],'account_sha256':{n:ss['account_sha256']['25c_10s'][n] for n in ('absolute63_raw','absolute63_quality_raw')}},'archive_sha256':digest(ARCHIVE),'2016_identity_sha256':digest(early),'2020_migration_sha256':digest(migration),'notes':'2016/2020 names are historical source labels, not current identities. ETF scores reconstructed and checked against saved selected values and ranking; supplemental 6m is newly derived, not strategy selection.'}
 (out/'SOURCES.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(summary,ensure_ascii=False,indent=2));print('ranking rows',len(ranking),'actual rows',len(actual))
if __name__=='__main__':main()
