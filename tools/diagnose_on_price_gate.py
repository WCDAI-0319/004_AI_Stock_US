"""Compare frozen AlgoSeek educational sample raw closes with proxy gate; attribution required."""
import csv,json,sys
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
from tools.attribute_nine_stock import ROOT, ON, digest, load_verified
from tools.evaluate_watchlist_timing import load_prices

OUT=ROOT/'RESULTS/us-c2-on-price-rights-materiality-20261113'
DATA=ROOT/'DATA/local/us-market-data-acquisition-20261107'
ARCHIVE=ROOT/'DATA/local/us-stooq-browser-acquisition-20261107/d_us_txt.zip'
SYMBOLS=('MU','NVDA','GE','EXC')
def main():
    sys.path.insert(0,str(DATA/'qa-deps'))
    import duckdb
    source=DATA/'algoseek-sp500-2017-2021.parquet'
    receipt=json.loads((DATA/'algoseek-receipt.json').read_text(encoding='utf-8'))
    if digest(source)!=receipt['sha256']:raise ValueError('educational source hash')
    prior=json.loads((ROOT/'DATA/local/us-gim-satellite-defense-matched-20261108/replay.json').read_text(encoding='utf-8'))
    if digest(ARCHIVE)!=prior['input_sha256'][ARCHIVE.name]:raise ValueError('archive hash')
    prices=load_prices(ARCHIVE,{s:'20160104' for s in SYMBOLS})
    con=duckdb.connect(); raw={}
    for symbol in SYMBOLS:
        records=con.execute('select date,close,sec_id from read_parquet(?) where symbol=? order by date',[str(source),symbol]).fetchall()
        if len(records)!=1259 or len({x[2] for x in records})!=1:raise ValueError(f'coverage or identity {symbol}')
        raw[symbol]={date.strftime('%Y%m%d'):D(str(close)) for date,close,_ in records}
    meta=json.loads((ROOT/'RESULTS'/ON/'SOURCES.json').read_text(encoding='utf-8'))
    ledgers=load_verified(ROOT/'DATA/local'/ON/'LEDGERS.jsonl',meta,{('25c_10s','ON'),('25c_10s','OFF')})
    counts=defaultdict(Counter); mismatches={}
    for symbol in SYMBOLS:
        mismatches[symbol]=set()
        for date,raw_close in raw[symbol].items():
            proxy=prices[symbol][date].close
            year=date[:4];counts[(symbol,year)]['sessions']+=1
            if proxy<D(5)<=raw_close:
                counts[(symbol,year)]['proxy_below_raw_at_least_5']+=1;mismatches[symbol].add(date)
            if raw_close<D(5)<=proxy:counts[(symbol,year)]['raw_below_proxy_at_least_5']+=1
    for (_,account),rows in ledgers.items():
        for r in rows:
            asof=r['asof'].replace('-','')
            for symbol in SYMBOLS:
                if asof not in mismatches[symbol]:continue
                key=(symbol,asof[:4]);counts[key][f'{account}_following_trading_days']+=1
                if r['rank']:
                    counts[key][f'{account}_rank_snapshot_days']+=1
                    if symbol in r['rank']:counts[key][f'{account}_rank_present']+=1
                    if symbol in r['selected']:counts[key][f'{account}_selected']+=1
    fields=['symbol','year','sessions','proxy_below_raw_at_least_5','raw_below_proxy_at_least_5','ON_following_trading_days','ON_rank_snapshot_days','ON_rank_present','ON_selected','OFF_following_trading_days','OFF_rank_snapshot_days','OFF_rank_present','OFF_selected']
    with (OUT/'PRICE_GATE_DIAGNOSTIC.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fields);w.writeheader()
        for (symbol,year),v in sorted(counts.items()):
            w.writerow({'symbol':symbol,'year':year,**{field:v[field] for field in fields[2:]}})
    summary={s:{'days':len(d),'first':min(d) if d else None,'last':max(d) if d else None} for s,d in mismatches.items()}
    (OUT/'PRICE_GATE_PROVENANCE.json').write_text(json.dumps({'educational_source':'AlgoSeek educational S&P 500 sample, attributable via source README; isolated diagnostic only','source_sha256':digest(source),'proxy_archive_sha256':digest(ARCHIVE),'ledger_sha256':meta['ledgers_sha256'],'summary':summary},indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
