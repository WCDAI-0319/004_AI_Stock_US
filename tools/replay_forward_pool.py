"""Causal 5/10-session ranking on the admitted 004 historical proxy panel."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from itertools import combinations
from math import ceil, sqrt
from pathlib import Path
from statistics import fmean, median, stdev
import sys

from CODE.cash_ledger import section31_rate, settlement_date
from tools.evaluate_watchlist_timing import ROOT, LOCAL, build_panel, load_prices
from tools.replay_fubon_buying_power import BrokerExecution
from tools.replay_g_etf_priority import prepare
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import BREADTH, ONE, ZERO, quarter_inputs, replay
from tools.replay_gim_timing import ARCHIVE, inputs
from tools.replay_g_downside_gate import annual_detail, daily_economics
from tools.replay_v3_batch import encode, summary

TASK = "us-c1-pool-forward-return-ranking-20261110"
WORK = LOCAL / TASK
COSTS = ((25,10),(25,0),(25,25),(50,10))
HORIZONS = (5,10)
ETFS = (*BREADTH,"SMH","SOXX")
BUDGET = D(".15")
FIRST = date(2017,1,3)


def percentile(values, p=.75):
    return sorted(values)[ceil(p*len(values))-1] if values else None


def features(panel, names):
    closes = {s:[float(r.close) for r in panel[s]] for s in names}
    dollars = {s:[float(r.close*r.volume) for r in panel[s]] for s in names}
    result = {}
    for i in range(64,len(closes[names[0]])):
        adv = {s:fmean(dollars[s][i-20:i]) for s in names}
        momentum = {s:closes[s][i-1]/closes[s][i-64]-1 for s in names if adv[s]>=10_000_000}
        mid = median(momentum.values()) if momentum else 0
        tags = {s:(closes[s][i-1]>=fmean(closes[s][i-63:i]),m>=mid) for s,m in momentum.items()}
        result[i]=(adv,tags)
    return result


def forecast(panel, names, sessions, first, horizon, pool_name, group):
    panel_features = features(panel,names)
    opens = {s:[float(r.opening) for r in panel[s]] for s in names}
    n=len(sessions)
    blocks = [(i,i+horizon,{s:(tag,opens[s][i+horizon]/opens[s][i]-1) for s,tag in panel_features[i][1].items()})
              for i in range(first%horizon,n-horizon,horizon) if i in panel_features]
    next_block = 0
    train_groups = defaultdict(list)
    train_all = []
    rows, estimates, provenance = {}, {}, {}
    fitted = None
    for i in range(first,n):
        while next_block<len(blocks) and blocks[next_block][1]<i:
            next_block += 1
            if next_block>=32:
                first_new = 0 if next_block==32 else next_block-13
                for _,_,training_block in blocks[first_new:next_block-12]:
                    for tag,y in training_block.values():
                        train_groups[tag].append(y)
                        train_all.append(y)
                average = fmean(train_all)
                model = {tag:fmean(v) if len(v)>=12 else average for tag,v in train_groups.items()}
                absolute, paired = [], []
                for _,_,block in blocks[next_block-12:next_block]:
                    residual = [y-model.get(tag,average) for tag,y in block.values()]
                    absolute.extend(map(abs,residual))
                    paired.extend(abs(a-b) for a,b in combinations(residual,2))
                fitted = average, model, percentile(absolute), percentile(paired)
        adv,tags = panel_features[i]
        scores = {}
        e1,e2 = None,None
        if fitted:
            average,model,e1,e2=fitted
            scores = {s:model.get(tag,average) for s,tag in tags.items()}
        ranked = sorted(scores,key=lambda s:(-scores[s],s))
        ranks = {s:j+1 for j,s in enumerate(ranked)}
        estimates[sessions[i]] = (scores,e1,e2,tuple(tags))
        provenance[sessions[i]] = (next_block-12 if fitted else 0,12 if fitted else 0)
        day_rows = {}
        for s in names:
            predicted=scores.get(s)
            realized=opens[s][i+horizon]/opens[s][i]-1 if i+horizon<n else None
            day_rows[s]={"as_of_close":sessions[i-1],"entry":sessions[i],
                         "end":sessions[i+horizon] if i+horizon<n else None,
                         "forecast":predicted,"realized":realized,
                         "error":None if realized is None or predicted is None else realized-predicted,
                         "rank":ranks.get(s),"abs_error_q75":e1 if predicted is not None else None,
                         "pair_error_q75":e2 if predicted is not None else None,"adv20_proxy":adv[s],
                         "sector":group[s],"lookthrough":"UNKNOWN" if s in ETFS else "DIRECT_KNOWN",
                         "pool":pool_name,"version":"RMSIGN_BUCKET_V1",
                         "status":"ADMITTED" if predicted is not None else "LOW_LIQUIDITY" if s not in tags else "WARMUP"}
        rows[str(sessions[i])] = day_rows
    return estimates,rows,provenance


def select(scores, existing, n, group, hurdle, *, threshold):
    ordered = sorted(scores,key=lambda s:(-scores[s],s))
    chosen = [s for s in existing if s in scores] if threshold else []
    swaps = []
    for symbol in ordered:
        if symbol in chosen:
            continue
        same = next((s for s in chosen if group[s]==group[symbol]),None)
        if same is not None:
            if not threshold:
                continue
            outgoing=same
        else:
            outgoing=min(chosen,key=lambda s:(scores[s],s)) if len(chosen)==n else None
        if not threshold and outgoing is not None:
            break
        old_score=0 if outgoing is None else scores[outgoing]
        cutoff=hurdle(outgoing)
        if threshold and (cutoff is None or scores[symbol]-old_score<=cutoff):
            continue
        if outgoing:
            chosen.remove(outgoing)
        chosen.append(symbol)
        swaps.append((outgoing,symbol))
    return tuple(chosen),swaps


def policy(sessions, clock, estimates, index, horizon, k, style, group, commission, slip, execution_end):
    selection,targets,intent=(),{},{}
    first=index[next(iter(clock))]
    for day,(cap,_) in clock.items():
        if day > execution_end:
            targets[day] = targets[previous_day]
            continue
        i=index[day]
        scores,e1,e2,eligible=estimates[day]
        periodic=(i-first)%horizon==0
        before=selection
        selection=tuple(s for s in selection if s in eligible)
        forced=set(before)-set(selection)
        if style=="EQUAL":
            if periodic or forced:
                selection=tuple(sorted(eligible))
            groups=defaultdict(list)
            for symbol in selection:
                groups[group[symbol]].append(symbol)
            allocation={s:BUDGET/len(groups)/len(names) for names in groups.values() for s in names}
        else:
            if periodic:
                def hurdle(old):
                    error=e2 if old else e1
                    if error is None:
                        return None
                    sell_fee=section31_rate(settlement_date(day,sessions))/1_000_000 if old else ZERO
                    friction=D(commission+slip)/10000
                    return error+float(friction+(friction+sell_fee if old else ZERO))
                selection,_=select(scores,selection,k,group,hurdle,threshold=style=="GATED")
            allocation=dict.fromkeys(selection,BUDGET/k)
        targets[day]={"QQQ":D(".70")*cap,**{s:v*cap for s,v in allocation.items()}}
        dropped=sorted(set(before)-set(selection),key=lambda s:(scores.get(s,float("-inf")),s))
        entered=sorted(set(selection)-set(before),key=lambda s:(-scores.get(s,0),s))
        if dropped or entered:
            pairs=[]
            for new in entered:
                old=next((s for s in dropped if group[s]==group[new]),None)
                if old is None:
                    old=next(iter(dropped),None)
                if old:
                    dropped.remove(old)
                pairs.append({"old":old,"new":new,"reason":"FORCED_REPLACEMENT" if old in forced else
                              "RANK_SWAP" if old else "CASH_ENTRY","old_forecast":scores.get(old),
                              "new_forecast":scores.get(new),"pair_q75":e2 if old else e1})
            pairs.extend({"old":s,"new":None,"reason":"INELIGIBLE_EXIT" if s in forced else "EXIT_TO_CASH"}
                         for s in dropped)
            intent[str(day)] = pairs
        previous_day = day
    return targets,intent


def skill_scores(rows, sessions, first, horizon):
    marks = []
    for i in range(first,len(sessions)-horizon,horizon):
        row=rows[str(sessions[i])]
        usable=sorted((x for x in row.values() if x["rank"] is not None),key=lambda x:x["rank"])
        if len(usable)<5:
            continue
        ys=[x["realized"] for x in usable]
        count=0
        for a,b in combinations(usable,2):
            count+=((a["forecast"]>b["forecast"] and a["realized"]>b["realized"]) +
                    .5*(a["forecast"]==b["forecast"] or a["realized"]==b["realized"]))
        marks.append({"day":str(sessions[i]),"top3":fmean(ys[:3])-fmean(ys),
                      "top5":fmean(ys[:5])-fmean(ys),"mae":fmean(abs(x["error"]) for x in usable),
                      "concordance":count/(len(ys)*(len(ys)-1)/2)})
    out={"blocks":len(marks),"windows":marks}
    for k in ("top3","top5","mae","concordance"):
        seq=[r[k] for r in marks]
        if len(seq)>=2:
            # Group four adjacent nonoverlapping forecast windows before computing uncertainty.
            grouped=[fmean(seq[i:i+4]) for i in range(0,len(seq)-3,4)]
            half=1.96*stdev(grouped)/sqrt(len(grouped)) if len(grouped)>1 else None
            center=fmean(grouped) if grouped else None
            out[k]={"mean":fmean(seq),"ci95":None if half is None else [center-half,center+half],
                    "block_groups":len(grouped)}
    return out


def trade_audit(case,intents,panel,index,sessions,horizon):
    orders={str(r["day"]):r for r in case["orders"]}
    records=[]
    for key,pairs in intents.items():
        order=orders.get(key)
        fills={f["ticker"]:f for f in order["fills"]} if order else {}
        i=index[date.fromisoformat(key)]
        for pair in pairs:
            old,new=pair["old"],pair["new"]
            sell,buy=fills.get(old),fills.get(new)
            sold=sell is not None and sell["units"]<0
            bought=buy is not None and buy["units"]>0
            completed=(old is None or sold) and (new is None or bought)
            future=i+horizon<len(sessions)
            record={**pair,"day":key,"sell_fill":sell if sold else None,"buy_fill":buy if bought else None,
                    "skips":{} if order is None else order["skipped"],"same_open":completed,
                    "fill_status":"MATCHED" if completed else "NO_SAME_OPEN_ORDER" if not order else "INCOMPLETE_SAME_OPEN",
                    "end":sessions[i+horizon] if future else None,"net_advantage":None}
            if completed and future:
                def leg(s,fill):
                    if s is None:
                        return ZERO,ZERO
                    base=panel[s][i].opening
                    cost=(abs(fill["price"]-base)+fill["fee"]/abs(fill["units"]))/base
                    return panel[s][i+horizon].opening/base-ONE,cost
                held,sell_cost=leg(old,sell)
                replacement,buy_cost=leg(new,buy)
                record["net_advantage"]=replacement-held-sell_cost-buy_cost
                record["match_scope"]="PER_DOLLAR_MATCH_AT_SAME_OPEN"
            records.append(record)
    # Rebalance, G and delayed fills remain visible even if no same-open pair can be formed.
    return records


def last_execution_day(sessions, bank):
    book = BrokerExecution(sessions,bank,"B_PHASE").book
    for day in reversed(sessions[:-1]):
        try:
            book.dates(day,True)
            book.dates(day,False)
        except ValueError as error:
            if not str(error).startswith("missing forward"):
                raise
        else:
            return day
    raise ValueError("No admissible cash posting date")


def audit_settlement(case, book, index):
    lags = Counter()
    for row in case["orders"]:
        for fill in row["fills"]:
            market, bank = book.dates(row["day"],fill["units"]<0)
            if fill["settlement"] != market or bank < row["day"]:
                raise ValueError("Inconsistent B_PHASE settlement")
            lags[str(index[market]-index[row["day"]])] += 1
    return lags


def position_audit(case, intents, panel, index):
    days, spells, contexts, details = {}, [], {}, []
    old_cap = ONE
    orders = {r["day"]:r for r in case["orders"]}
    for row in case["daily"]:
        day = row["day"]
        actual = {s for s,q in row["positions"].items() if s!="QQQ" and q>0}
        for s in sorted(days.keys()-actual):
            spells.append(index[day]-days.pop(s))
        for s in sorted(actual-days.keys()):
            days[s] = index[day]
        events = {ticker:pair["reason"] for pair in intents.get(str(day),())
                  for ticker in (pair["old"],pair["new"]) if ticker}
        cap_tag = "G_REDUCE" if row["cap"]<old_cap else "G_REENTER" if row["cap"]>old_cap else None
        for fill in orders.get(day,{}).get("fills",()):
            s = fill["ticker"]
            selection_tag = events.get(s)
            context = "+".join(t for t in (cap_tag,selection_tag) if t) or "REBALANCE_OR_SETTLEMENT_RETRY"
            stat = contexts.setdefault(context,{"tickets":0,"fee":ZERO,"slippage":ZERO,"gross":ZERO})
            stat["tickets"] += 1
            stat["fee"] += fill["fee"]
            stat["slippage"] += abs(fill["units"])*abs(fill["price"]-panel[s][index[day]].opening)
            stat["gross"] += abs(fill["units"])*fill["price"]
            details.append({"day":day,"context":context,**fill})
        old_cap = row["cap"]
    return {"completed_holding_spells":len(spells),
            "completed_holding_median_sessions":median(spells) if spells else None,
            "right_censored_positions":len(days),"fill_contexts":contexts},details


def run(output):
    sessions,_,clock,bank,frozen,_,_=prepare()
    stock_days,panel,_,old_pool,_,_,source,_=inputs()
    if sessions!=stock_days:
        raise ValueError("Panel calendar mismatch")
    group={s:s for s in ETFS}
    group.update({"SMH":"XLK","SOXX":"XLK"})
    for sector,members in old_pool.items():
        group.update({s:sector for s in members if s not in {"GE","EXC"}})
    names=tuple(sorted(group))
    _,extra=build_panel(load_prices(ARCHIVE,dict.fromkeys(("SPY","SMH","SOXX"),"20160104")),
                        dict.fromkeys(("SPY","SMH","SOXX"),"20160104"))
    panel={s:panel[s] for s in ("SPY","QQQ",*BREADTH,*(s for s in names if s not in ETFS))}
    panel.update(extra)
    index={d:i for i,d in enumerate(sessions)}
    first=index[FIRST]
    execution_end=last_execution_day(sessions,bank)
    pools={"ETF":tuple(sorted(ETFS)),"MIX":names}
    clockbook,ranking,predictive,training,coverage={},{},{},{},{}
    for h in HORIZONS:
        for p, pool in pools.items():
            key=f"{h}/{p}"
            clockbook[key],ranking[key],training[key]=forecast(panel,pool,sessions,first,h,p,group)
            predictive[key]=skill_scores(ranking[key],sessions,first,h)
            coverage[key]=Counter(row["status"] for day in ranking[key].values() for row in day.values())
    out=output
    out.mkdir(parents=True,exist_ok=True)
    files={}
    rank_receipt={"rows":ranking,"training":{k:{str(d):v for d,v in x.items()} for k,x in training.items()}}
    (out/"RANKINGS.json").write_bytes(encode(rank_receipt))
    files["RANKINGS.json"]=digest(out/"RANKINGS.json")
    del ranking,rank_receipt
    quarters=quarter_inputs(sessions,{})
    neutral=dict.fromkeys(clock,(ONE,False))
    all_metrics, all_trades = {},{}
    for commission,slip in COSTS:
        cost=f"{commission}c_{slip}s"
        def make(label,path,weights,schedule=None):
            return replay(sessions,panel,quarters,{},path,label,slip,False,execution=BrokerExecution(
                sessions,bank,"B_PHASE",commission_bps=commission),weight_builder=lambda *_:weights,
                weight_schedule=schedule,execution_end=execution_end)
        base={"QQQ":D(".70"),**dict.fromkeys(("XLK","XLI","XLU"),D(".10"))}
        batch={"QQQ":make("QQQ",neutral,{"QQQ":ONE}),"SPY":make("SPY",neutral,{"SPY":ONE}),
               "SMH":make("QQQ",neutral,{"SMH":ONE}),"A0":make("A0",neutral,base)}
        intent_books,selected_audit={},{}
        for key,estimates in clockbook.items():
            h=int(key.split("/")[0])
            for k,style in ((3,"DIRECT"),(5,"DIRECT"),(3,"GATED"),(5,"GATED"),(5,"EQUAL")):
                label=f"{key}/{k}/{style}"
                targets,intents=policy(sessions,clock,estimates,index,h,k,style,group,commission,slip,execution_end)
                case=make(label,clock,base,lambda d,_:dict.fromkeys(panel,ZERO)|targets[d])
                batch[label]=case
                paired=trade_audit(case,intents,panel,index,sessions,h)
                selected_audit[label],fills=position_audit(case,intents,panel,index)
                intent_books[label]={"paired":paired,"fills":fills}
        (out/f"LEDGERS_{cost}.json").write_bytes(encode(batch))
        files[f"LEDGERS_{cost}.json"]=digest(out/f"LEDGERS_{cost}.json")
        stats={}
        trade_summary={}
        for label,case in batch.items():
            row=summary(case,batch["SPY"]["daily"],batch["A0"]["daily"],panel,index)
            econ=daily_economics(case,panel,sessions,index,commission)
            row["annual_detail"]=annual_detail(case,econ)
            row["settlement"]=audit_settlement(case,BrokerExecution(sessions,bank,"B_PHASE").book,index)
            if label in intent_books:
                items=intent_books[label]["paired"]
                comparable=[r for r in items if r["net_advantage"] is not None and r["reason"]=="RANK_SWAP"]
                trade_summary[label]={"intent_counts":Counter(r["reason"] for r in items),
                    "same_open":sum(r["same_open"] for r in items),"intent_total":len(items),
                    "same_open_rank_swaps_labeled":len(comparable),
                    "swap_win_fraction":None if not comparable else D(sum(r["net_advantage"]>0 for r in comparable))/len(comparable),
                    "swap_mean_net":None if not comparable else sum(r["net_advantage"] for r in comparable)/len(comparable),
                    "held_symbol_days":sum(sum(s!="QQQ" and q>0 for s,q in r["positions"].items()) for r in case["daily"]),
                    **selected_audit[label]}
            stats[label]=row
        all_metrics[cost]=stats
        all_trades[cost]=trade_summary
        (out/f"TRADES_{cost}.json").write_bytes(encode(intent_books))
        files[f"TRADES_{cost}.json"]=digest(out/f"TRADES_{cost}.json")
        print(cost,len(batch),"accounts",flush=True)
    decision={}
    for label in all_metrics["25c_10s"]:
        if not label.startswith("5/") or label.endswith("EQUAL"):
            continue
        _,p,k,style=label.split("/")
        control=f"5/{p}/5/EQUAL"
        def passes(cost):
            x,y=all_metrics[cost][label],all_metrics[cost][control]
            return x["full"]["mdd"]>=y["full"]["mdd"] and all(x[span]["cagr"]>y[span]["cagr"]
                       for span in ("full","2017_2021","2022_2025"))
        pred=predictive[f"5/{p}"]["top"+k]
        decision[label]=pred["mean"]>0 and all(passes(cost) for cost in ("25c_10s","50c_10s"))
    result={"accounts":all_metrics,"prediction":predictive,"trade_summary":all_trades,"decisions":decision,
            "coverage":coverage,
            "frozen":frozen,"prior_source_sha256":source["input_sha256"],"pool":pools,"sector":group,
            "file_sha256":files,"last_execution_day":execution_end,"holdout":"2026_SEALED"}
    (out/"METRICS.json").write_bytes(encode(result))


if __name__=="__main__":
    output=Path(sys.argv[1]).resolve()
    if not output.is_relative_to(WORK):
        raise ValueError("Use ignored output path")
    run(output)
