"""Replay the preregistered 004 sector and stock candidate comparison."""
from collections import Counter
from datetime import date
from decimal import Decimal as D
import json
from statistics import stdev
import sys
from pathlib import Path

from tools.evaluate_watchlist_timing import ROOT, LOCAL, build_panel, load_prices
from tools.replay_fubon_buying_power import BrokerExecution
from tools.replay_g_etf_priority import prepare, settlement_audit
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, quarter_inputs, replay
from tools.replay_gim_timing import ARCHIVE
from tools.replay_g_downside_gate import annual_detail, daily_economics, compare
from tools.replay_quality_chip_budget import common_drawdowns, daily_returns
from tools.replay_v3_batch import encode, inputs, summary

TASK = "us-c1-sector-rotation-stock-leaders-20261109"
RESULT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
ANCHORS = ("XLK", "XLI", "XLU")
DESTINATIONS = ("XLE", "XLF", "XLP", "XLV")
SECTORS = ANCHORS + DESTINATIONS
COSTS = ((25, 10), (25, 0), (25, 25), (50, 10))
SLOT, DIRECT = D(".10"), D(".05")


def rotation(sessions, panel, clock, quarters, *, destinations=DESTINATIONS, audit=False):
    universe = (*ANCHORS, *destinations)
    closes = {s: [b.close for b in panel[s]] for s in ("QQQ", "SPY", *universe)}
    returns = {s: [ZERO] + [b/a-ONE for a,b in zip(c,c[1:])] for s,c in closes.items()}
    index = {day:i for i,day in enumerate(sessions)}
    out, suspended = {}, set()
    for day in quarters:
        i = index[day]
        trends = {s: closes[s][i-1] >= sum(closes[s][i-63:i])/63 for s in universe}
        scores = {s: closes[s][i-1]/closes[s][i-127] - closes["SPY"][i-1]/closes["SPY"][i-127] for s in universe}
        broad = sum(trends[s] for s in SECTORS)
        used, actions = set(), {}
        for source in ANCHORS:
            short = sum(min(ZERO,r)**2 for r in returns[source][i-20:i])/20
            long = sum(min(ZERO,r)**2 for r in returns[source][i-63:i])/63
            was_suspended = source in suspended
            if trends[source]:
                suspended.discard(source)
            elif short > long:
                suspended.add(source)
            if source not in suspended:
                actions[source] = {"target":source, "candidates":{}, "status":"BASE"}
                if audit:
                    actions[source].update(first_block="RECOVERY" if was_suspended else
                                           "SOURCE_TREND" if trends[source] else "SOURCE_DOWNSIDE",
                                           source_trend_ok=trends[source], source_downside_elevated=short>long)
                continue
            other = [s for s in ANCHORS if s != source]
            source_down = [k for k in range(i-63,i) if returns[source][k] < 0]
            account_down = [k for k in range(i-63,i)
                            if 7*returns["QQQ"][k]+sum(returns[s][k] for s in other)<0]
            checks, eligible = {}, []
            for dest in destinations:
                groups = (source_down, account_down)
                joint = [D(sum(returns[dest][k]<0 for k in group))/len(group)
                         if len(group)>=5 else None for group in groups]
                ok = trends[dest] and scores[dest]>0 and all(x is not None and x<=D(".6") for x in joint)
                checks[dest] = {"score":scores[dest], "trend_ok":trends[dest], "co_down":joint, "eligible":ok}
                if audit:
                    failures = [name for name,blocked in (
                        ("TREND", not trends[dest]), ("RELATIVE", scores[dest]<=0),
                        ("SAMPLE", any(x is None for x in joint)),
                        ("CO_DOWN", any(x is not None and x>D(".6") for x in joint)),
                        ("OCCUPIED", dest in used)) if blocked]
                    checks[dest].update(failures=failures, first_block=failures[0] if failures else None,
                                        sample_sizes=[len(group) for group in groups])
                if ok and dest not in used:
                    eligible.append(dest)
            target = min(eligible,key=lambda s:(-scores[s],s)) if eligible and broad>=4 and clock[day][0]>D(".75") else None
            if target:
                used.add(target)
            actions[source] = {"target":target,"status":"TRANSFER" if target else "CASH", "candidates":checks}
            if audit:
                market_blocks = [name for name,blocked in (
                    ("MARKET_G", clock[day][0]<=D(".75")), ("BREADTH", broad<4)) if blocked]
                actions[source].update(market_blocks=market_blocks,
                                       first_block=market_blocks[0] if market_blocks else
                                       "NO_ELIGIBLE_CANDIDATE" if target is None else None,
                                       source_trend_ok=trends[source], source_downside_elevated=short>long)
        out[day] = {"signal_day":sessions[i-1],"breadth":broad,"slots":actions}
    return out


def pick_stocks(sessions, panel, pool, filings, quarters):
    records = {}
    index = {d:i for i,d in enumerate(sessions)}
    for day in quarters:
        i = index[day]
        sectors = {}
        for sector, names in pool.items():
            ranked, liquid, rows = [], [], {}
            etf = panel[sector]
            for stock in names:
                prices = panel[stock]
                volume = sum(b.close*b.volume for b in prices[i-20:i])/20
                fact = filings[day][stock]
                score = prices[i-1].close/prices[i-127].close-etf[i-1].close/etf[i-127].close
                older = []
                if fact and fact.get("period") and fact.get("start"):
                    for prior_day in filings:
                        if prior_day >= day:
                            break
                        old = filings[prior_day][stock]
                        if (old and "growth" in old and 300 <= (fact["period"]-old["period"]).days <= 400
                                and abs((fact["period"]-fact["start"]).days-(old["period"]-old["start"]).days)<=9):
                            older.append(old)
                accel = fact["growth"]-older[-1]["growth"] if older and "growth" in fact else None
                eligible = volume>=10_000_000 and bool(fact and fact["status"]=="ELIGIBLE")
                if eligible:
                    liquid.append((stock,volume))
                    if score>0 and fact["growth"]>0 and accel is not None and accel>0:
                        ranked.append((stock,score,accel))
                rows[stock] = {"filing":None if not fact else fact["filed"],"accession":None if not fact else fact["accession"],
                               "quality_eligible":eligible,"relative_return":score,"acceleration":accel}
            sectors[sector] = {"candidates":rows,"leader":min(ranked,key=lambda r:(-r[1],-r[2],r[0]))[0] if ranked else None,
                               "liquidity":min(liquid,key=lambda r:(-r[1],r[0]))[0] if liquid else None}
        records[day]=sectors
    return records


def targets(arm, day, rotation_book, leaders, omitted=()):
    result = {"QQQ":D(".70")}
    for original in ANCHORS:
        sector = original
        if arm in ("C","D","CASH","MIX"):
            sector = rotation_book[day]["slots"][original]["target"]
            if arm=="CASH" and sector!=original:
                sector = None
        if arm=="MIX":
            result[original] = result.get(original,ZERO)+SLOT/2
        if sector is None:
            continue
        choice = leaders[day].get(sector,{})
        stock = choice.get("liquidity" if arm=="LIQ" else "leader") if arm in ("B","D","LIQ","MIX") else None
        stock = stock if stock not in omitted else None
        if arm=="MIX":
            stock_weight = DIRECT/2 if stock else ZERO
            result[sector] = result.get(sector,ZERO)+SLOT/2-stock_weight
        else:
            stock_weight = DIRECT if stock else ZERO
            result[sector] = result.get(sector,ZERO)+SLOT-stock_weight
        if stock:
            result[stock] = stock_weight
    return result


def stock_contributions(case,panel,index,stocks):
    old = {}
    totals = dict.fromkeys(sorted(stocks),ZERO)
    orders = {r["day"]:r["fills"] for r in case["orders"]}
    for row in case["daily"]:
        i = index[row["day"]]
        for s in stocks:
            bars = panel[s]
            totals[s] += old.get(s,0)*(bars[i].close-bars[i-1].close)
        for f in orders.get(row["day"],[]):
            s = f["ticker"]
            if s in stocks:
                totals[s] += f["units"]*(panel[s][i].close-f["price"])-f["fee"]
        old = row["positions"]
    return totals


def run(out):
    sessions, _, clock, bank, frozen, _, _ = prepare()
    historical_sessions, panel, filings, historical_pool, _, _, historical, _ = inputs()
    if historical_sessions != sessions:
        raise ValueError("M and G calendars differ")
    pool = {s:[t for t in names if t not in {"GE","EXC"}] for s,names in historical_pool.items()}
    stocks = set().union(*map(set,pool.values()))
    _, extra = build_panel(load_prices(ARCHIVE, dict.fromkeys(("SPY","SMH","SOXX"),"20160104")),
                           dict.fromkeys(("SPY","SMH","SOXX"),"20160104"))
    panel = {s:panel[s] for s in ("SPY","QQQ",*SECTORS,*sorted(stocks))}
    panel.update(extra)
    quarter = quarter_inputs(sessions,{})
    index = {day:i for i,day in enumerate(sessions)}
    rotation_book = rotation(sessions,panel,clock,quarter)
    leaders = pick_stocks(sessions,panel,pool,filings,quarter)
    neutral = dict.fromkeys(clock,(ONE,False))
    metrics, ledgers, attrib, crisis, drop = {}, {}, {}, {}, {}
    def make(arm, commission, slip, omitted=()):
        path, variant = clock, arm
        if arm in ("SPY","QQQ","A0"):
            path = neutral
            weights = {arm:ONE} if arm in ("SPY","QQQ") else targets("A",next(iter(quarter)),rotation_book,leaders)
            weights_for = lambda _arm,_pool,_data: weights
        elif "/" in arm:
            symbol, weight, gate = arm.split("/")
            weight = D(weight)/100
            weights = {symbol:weight, **({"QQQ":ONE-weight} if weight<ONE else {})}
            path = clock if gate=="G" else neutral
            variant = "QQQ" if weight==ONE and gate=="HOLD" else arm
            weights_for = lambda _arm,_pool,_data: weights
        else:
            weights_for = lambda _arm,_pool,day: dict.fromkeys(panel,ZERO) | targets(arm,day,rotation_book,leaders,omitted)
        return replay(sessions,panel,dict(zip(quarter,quarter)),{},path,variant,slip,False,
                      execution=BrokerExecution(sessions,bank,"B_PHASE",commission_bps=commission),weight_builder=weights_for)

    def stats(case, reference, control, commission):
        e = daily_economics(case,panel,sessions,index,commission)
        row = summary(case,reference["daily"],control["daily"],panel,index)
        w = {s:[r["positions"].get(s,0)*panel[s][index[r["day"]]].close/r["nav"] for r in case["daily"]] for s in panel}
        row.update(annual_detail=annual_detail(case,e),annual_volatility=stdev(daily_returns(case))*252**.5,
                   settlement=settlement_audit(case,sessions,index),
                   mean_weight={s:sum(values)/len(values) for s,values in w.items() if any(values)},
                   max_weight={s:max(values) for s,values in w.items() if any(values)},
                   stock_contribution_usd=stock_contributions(case,panel,index,stocks))
        return row,e

    arms = ("SPY","QQQ","A0","A","B","C","D","CASH","LIQ",
            *(f"{s}/{w}/{g}" for s in ("SMH","SOXX") for w in (30,50,100) for g in ("HOLD","G")))
    for commission,slip in COSTS:
        key = f"{commission}c_{slip}s"
        batch = {a:make(a,commission,slip) for a in arms}
        economics = {}
        metrics[key] = {}
        for a,c in batch.items():
            metrics[key][a],economics[a] = stats(c,batch["SPY"],batch["A0"],commission)
        pairs = (("C","A"),("B","A"),("D","C"),("D","B"),("C","CASH"),("B","LIQ"))
        start,end = date(2017,1,3),date(2025,12,31)
        crisis[key] = common_drawdowns({"10/A":batch["A0"],**{f"10/{k}":v for k,v in batch.items() if k!="A"}},tuple(a for a in arms if a!="A"))
        crisis[key]["A_with_own_G"] = common_drawdowns({"10/A":batch["A0"],"10/control":batch["A"]},("control",))
        attrib[key] = {f"{a}-{b}":compare(batch[a],batch[b],economics[a],economics[b],start,end) for a,b in pairs}
        for label,first,last in (("2017_2021",start,date(2021,12,31)),("2022_2025",date(2022,1,1),end),
                                 ("2020",date(2020,1,1),date(2020,12,31)),("2022",date(2022,1,1),date(2022,12,31))):
            for a,b in pairs:
                attrib[key][f"{a}-{b}"][label] = compare(batch[a],batch[b],economics[a],economics[b],first,last)
        attrib[key]["interaction_log_growth"] = attrib[key]["D-C"]["log_growth_difference"]-attrib[key]["B-A"]["log_growth_difference"]
        if (commission,slip)==COSTS[0]:
            for a in ("B","D"):
                source = metrics[key][a]["stock_contribution_usd"]
                ranked = sorted((s for s in stocks if any(o["ticker"]==s for r in batch[a]["orders"] for o in r["fills"])),
                                key=lambda s:(-source[s],s))
                for n in (1,3):
                    omitted = ranked[:n]
                    case = make(a,commission,slip,omitted)
                    label = f"{a}_omit_{n}"
                    drop[label] = {"omitted":omitted,"stats":stats(case,batch["SPY"],batch["A0"],commission)[0]}
                    batch[label] = case
        ledgers[key] = batch
    comparisons = {}
    for a,b in (("C","A"),("C","CASH"),("B","A"),("D","C"),("D","B")):
        deltas = {}
        for key,batch in metrics.items():
            deltas[key] = {period:{k:batch[a][period][k]-batch[b][period][k] for k in ("cagr","mdd")}
                           for period in ("full","2017_2021","2022_2025")}
        passes = all(row["full"]["cagr"]>0 and row["full"]["mdd"]>=0 and
                     row["2017_2021"]["cagr"]>0 and row["2022_2025"]["cagr"]>0 for row in deltas.values())
        comparisons[f"{a}-{b}"] = {"deltas":deltas,"passes":passes}
    # The conditional combined sizing check is required only when each main mechanism passes.
    if comparisons["C-A"]["passes"] and comparisons["B-A"]["passes"]:
        for commission,slip in COSTS:
            key = f"{commission}c_{slip}s"
            batch = ledgers[key]
            batch["MIX"] = make("MIX",commission,slip)
            metrics[key]["MIX"],_ = stats(batch["MIX"],batch["SPY"],batch["A0"],commission)
    out.mkdir(parents=True,exist_ok=True)
    signals = {"rotation":{str(d):v for d,v in rotation_book.items()},
               "stock":{str(d):v for d,v in leaders.items()}}
    traded = {}
    for a in ("B","D","LIQ"):
        orders = ledgers["25c_10s"][a]["orders"]
        traded[a] = [{"day":r["day"],"ticker":f["ticker"],"units":f["units"],"fee":f["fee"],"settlement":f["settlement"]}
                     for r in orders for f in r["fills"] if f["ticker"] in stocks]
    for name,content in (("LEDGERS",ledgers),("SIGNALS",signals)):
        (out/f"{name}.json").write_bytes(encode(content))
    values = {"accounts":metrics,"attribution":attrib,"decisions":comparisons,"crisis":crisis,"stock_sensitivity":drop,
              "stock_trade_evidence":traded,"stock_pool":pool,"sectors":SECTORS,
              "rotation_counts":Counter(slot["status"] for r in rotation_book.values() for slot in r["slots"].values()),
              "data_receipt":frozen,"prior_stock_inputs_sha256":historical["input_sha256"],
              "local_outputs_sha256":{n:digest(out/n) for n in ("LEDGERS.json","SIGNALS.json")},
              "holdout":"2026_SEALED"}
    (out/"METRICS.json").write_bytes(encode(values))
    print(f"{len(arms)} accounts x {len(COSTS)} costs, plus {len(drop)} diagnostics, each 2262 sessions")


if __name__=="__main__":
    output=Path(sys.argv[1]).resolve()
    if not output.is_relative_to(WORK):
        raise ValueError("Use an ignored local output directory")
    run(output)
