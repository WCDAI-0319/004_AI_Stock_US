"""Replay the frozen stock-pool × financial-coverage experiment."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from CODE.gim_satellite_inputs import HISTORY, financial_records
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT, load_prices
from tools.replay_c2_portfolio_optimization import audit
from tools.replay_c3_weekly_equal import month_windows, paired_window
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import quarter_inputs
from tools.replay_gim_timing import ARCHIVE, PRIOR
from tools.replay_portfolio_discovery import fixed_calendar
from tools.replay_portfolio_prototype import I_FIRST, I_END, SCENARIOS, replay, replay_inputs, serialize, stats
from tools.replay_second_pit import ASOF, HISTORICAL_END, MIGRATION, OLD, SECTORS, START, verified

TASK = "us-c2-pit-stock-universe-return-discovery-20261110"
C1 = "us-c1-portfolio-prototype-20261110"
C3 = "us-c3-weekly-refill-equal-weight-robustness-20261110"
ZERO, ONE = D(0), D(1)
ARMS = {"A":(False,"price"),"B":(False,"blend"),"C":(True,"price"),"D":(True,"blend"),
        "A_match":(False,"matched"),"C_match":(True,"matched")}
FOLLOWUP = {"A_q":(False,"price"),"C_q":(True,"price"),"A_no5":(False,"price"),"C_no5":(True,"price")}
COMMON_COSTS = ("25c_10s","25c_0s","25c_25s","50c_10s","25c_10s_low_capacity")


def read_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def historical_candidates(small):
    path = ROOT/HISTORY/"q1-2017"
    manifest = json.loads((path/"PROXY_2017Q1_MANIFEST.json").read_bytes())
    csv_path = path/"PROXY_2017Q1_CANDIDATE_AUDIT.csv"
    if digest(csv_path) != manifest["outputs"][csv_path.name]:
        raise ValueError("2016 identity evidence changed")
    sic_path = ROOT/HISTORY/"SEC_SIC_OBSERVATIONS.csv"
    observed_sic = {r["cik"]:r["sic"] for r in sorted(read_csv(sic_path),key=lambda r:r["accepted_at_et"])
                    if r["accepted_at_et"][:10]<="2016-12-30"}
    early, small_identity = {},{}
    for r in read_csv(csv_path):
        s, cik, fund = r["symbol"],r["issuer_cik"],r["fund"]
        if s in small and fund==small[s]:
            small_identity[s] = (fund,cik)
        if (fund not in SECTORS or r["identity_status"] not in {"CTA_PRE_CUTOFF_POSITIVE","NASDAQ_OCT_DIRECTORY_PROXY"}
                or r["price_gate_source"] not in {"CTA_RAW_LAST","STOOQ_ADJUSTED_PROXY"}
                or D(r["turnover20_proxy"] or 0)<10_000_000 or (fund=="XLK" and observed_sic.get(cik)!="3674")):
            continue
        if s in early and early[s]!=(fund,cik):
            raise ValueError(f"ambiguous pre-2017 identity: {s}")
        early[s] = (fund,cik)
    if small_identity.keys()!=small.keys():
        raise ValueError("original small-pool identities missing")
    early.update(small_identity)
    migration = verified(f"DATA/local/{MIGRATION}/migration.json")["dates"]
    second, third = migration[str(ASOF)],migration["2025-11-28"]
    later, all_later, latest = {},{},{}
    for fund in SECTORS:
        for r in second[fund]["dynamic"]["rows"]:
            if r["sector_scope"] is not True:
                continue
            identity = r["identity"]
            s,cik = identity["ticker"],identity["cik"]
            all_later[s] = (fund,cik)
            if s in second[fund]["dynamic"]["base"]["eligible_price"]:
                later[s] = (fund,cik)
        for r in third[fund]["dynamic"]["rows"]:
            if r["sector_scope"] is True:
                latest[r["identity"]["ticker"]] = r["identity"]["cik"]
    if len(all_later)!=111:
        raise ValueError("2020 snapshot denominator changed")
    reasons = {}
    for s in sorted(early.keys()|all_later.keys()):
        known = [p[1] for p in (early.get(s),all_later.get(s)) if p]
        if s in latest:
            known.append(latest[s])
        if s in HISTORICAL_END or len(set(known))>1:
            reasons[s] = "KNOWN_EXIT_OR_IDENTITY_CONFLICT"
        elif s in all_later and s not in early and s not in later:
            reasons[s] = "2020_NO_ADMITTED_STARTING_PRICE"
    return early,later,reasons,{"2016_candidate_count":len(early),"2020_fund_scope":len(all_later),
        "2020_pass_start_price_count":len(later),"2016_identity_sha256":digest(csv_path),
        "2016_sic_sha256":digest(sic_path)}


def input_data():
    *original,frozen = replay_inputs()
    sessions,old_panel,bank,pool,_,_,original_context,small,end = original
    early,later,excluded,proof = historical_candidates(small)
    members = early|later
    with ZipFile(ARCHIVE) as z:
        index = Counter(Path(n).name.lower() for n in z.namelist())
    calendar = [d.strftime("%Y%m%d") for d in sessions]
    expected = set(calendar)
    panel = {s:old_panel[s] for s in (*small,"SMH","SPY")}
    activation = {s:sessions[252] for s in small}
    reasons = dict(excluded)
    for s in sorted(members):
        if s in small or s in reasons:
            continue
        if index[f"{s.lower()}.us.txt"]!=1:
            reasons[s] = "MISSING_OR_DUPLICATE_ARCHIVE_MEMBER"
            continue
        try:
            bars = load_prices(ARCHIVE,{s:"20160104"})[s]
        except ValueError:
            reasons[s] = "INVALID_PROXY_OHLCV"
            continue
        if bars.keys()!=expected:
            reasons[s] = "INCOMPLETE_CONTINUOUS_2016_2025_PROXY"
            continue
        panel[s] = [bars[d] for d in calendar]
        activation[s] = sessions[252] if s in early else START
    groups = {s:small[s] if s in small else (early.get(s) or later[s])[0] for s in activation}
    records, facts_hash = {},{}
    receipt = verified(f"RESULTS/{MIGRATION}/SOURCES.json")["companyfacts_receipts"]
    old_hash = verified(f"RESULTS/{OLD}/METRICS.json")["archive_input_sha256"]
    for s in sorted(activation):
        cik = (early.get(s) or later[s])[1]
        n = f"CIK{cik}.json"
        candidates = ((LOCAL/MIGRATION/n,(receipt.get(cik) or {}).get("local_sha256")),(PRIOR/n,old_hash.get(n)))
        for file,checksum in candidates:
            if file.is_file() and checksum:
                if digest(file)!=checksum:
                    raise ValueError(f"archived SEC source changed: {s}")
                records[s] = financial_records(file)
                facts_hash[s] = {"cik":cik,"sha256":checksum}
                break
    proof.update(excluded=reasons,active_from=activation,groups=groups,financial_files=facts_hash,
                 exclusions_by_reason=dict(Counter(reasons.values())))
    args = (sessions,panel,bank,pool,quarter_inputs(sessions,records),tuple(groups),None,groups,end)
    return original,args,frozen,small,activation,proof,original_context


def observed(fact, day):
    return bool(fact and fact["filed"]<day and (day-fact["filed"]).days<=150
                and fact["status"] in {"ELIGIBLE","NONPOSITIVE_FCF"}
                and fact.get("growth") is not None and fact.get("margin") is not None)


def percentile(values):
    ordered = sorted(values.values())
    return {s:D(bisect_left(ordered,v))/max(len(ordered)-1,1) for s,v in values.items()}


def choose(rank,facts,groups,day,mode,slots=3,group_cap=2):
    values = {s:v for s,v in rank.items() if mode=="price" or observed(facts.get(s),day)}
    if mode=="blend":
        p = percentile(values)
        g = percentile({s:facts[s]["growth"] for s in values})
        f = percentile({s:facts[s]["margin"] for s in values})
        values = {s:D(".70")*p[s]+D(".15")*(g[s]+f[s]) for s in values}
    result, counts = [],Counter()
    for s in sorted(values,key=lambda s:(-values[s],s)):
        group = groups[s]
        if counts[group]>=group_cap:
            continue
        result.append(s)
        counts[group]+=1
        if len(result)==slots:
            break
    return tuple(result)


def tape(args,small,activation,original_context,price_floor):
    sessions,panel,_,_,quarters,_,_,groups,_ = args
    month = fixed_calendar(sessions,"month")
    context, coverage = {},defaultdict(Counter)
    names = tuple(sorted(groups))
    ma = {s:sum((bar.close for bar in panel[s][:200]),ZERO) for s in names}
    turnover = {s:sum((bar.close*bar.volume for bar in panel[s][180:200]),ZERO) for s in names}
    adv = {s:sum((bar.volume for bar in panel[s][180:200]),ZERO) for s in names}
    facts = {}
    for i in range(200,len(sessions)):
        day = sessions[i]
        if day in quarters:
            facts = quarters[day]
        if day.year>=2017:
            original = original_context[day]
            marks = {s:bars[i-1].close for s,bars in panel.items()}
            rank, trends, prev_vol = {},set(),{s:adv[s]/20 for s in names}
            prev_vol.update({s:original["adv"][s] for s in ("SPY","SMH")})
            for s in names:
                if day<activation[s]:
                    continue
                group = groups[s]
                liquid = marks[s]>=price_floor and turnover[s]>=200_000_000
                fact_is_observed = observed(facts.get(s),day) if liquid else False
                labels = [f"wide/{day.year}/{group}"]
                if s in small:
                    labels.append(f"small/{day.year}/{group}")
                for label in labels:
                    coverage[label]["universe_days"] += 1
                    if liquid:
                        coverage[label]["liquid_days"] += 1
                        coverage[label]["financial_and_liquid_days"] += fact_is_observed
                if marks[s]>ma[s]/200:
                    trends.add(s)
                    change = marks[s]/panel[s][i-127].close-ONE
                    if liquid and change>ZERO and day in month:
                        rank[s] = change
            context[day] = dict(i=i,marks=marks,rank=rank,drawdowns={},rejected={},adv=prev_vol,
                               trends=trends,facts=facts,filings={},cap=original["cap"],
                               issuer_block={"NVDA":"I_BLOCK"} if I_FIRST<=day<=I_END else {})
        for s in names:
            bars = panel[s]
            ma[s] += bars[i].close-bars[i-200].close
            turnover[s] += bars[i].close*bars[i].volume-bars[i-20].close*bars[i-20].volume
            adv[s] += bars[i].volume-bars[i-20].volume
    return context,dict(coverage)


def make_policy(wide,mode,small,groups):
    def policy(day,info,previous,positions,monthly):
        if monthly:
            eligible = {s:v for s,v in info["rank"].items() if wide or s in small}
            selected = choose(eligible,info["facts"],groups,day,mode)
        else:
            selected = tuple(s for s in previous if s in info["trends"])
        filings = {s:info["facts"][s]["accession"] for s in selected
                   if monthly and observed(info["facts"].get(s),day)}
        size = info["cap"]/3
        return selected,info["issuer_block"],dict.fromkeys(selected,size),{"used_accessions":filings}
    return policy


def summary(rows,groups,panel,index):
    result = stats(rows,9)
    result["annual"] = {y:stats([r for r in rows if r["day"].year==y],1) for y in range(2017,2026)}
    result["periods"] = {f"{a}-{b}":paired_window([r for r in rows if a<=r["day"].year<=b],b-a+1)
                         for a,b in ((2017,2021),(2022,2025))}
    result["rolling"] = [paired_window(rows[a:b],3) for a,b in month_windows([r["day"] for r in rows])]
    sectors = defaultdict(lambda:ZERO)
    entries = Counter()
    weights, counts = defaultdict(lambda:ZERO),Counter()
    for s,pnl in result["symbol_net_pnl"].items():
        sectors[groups.get(s,s)]+=pnl
    for row in rows:
        y = row["day"].year
        i = index[row["day"]]
        counts[y] += 1
        for symbol,quantity in row["positions"].items():
            if quantity:
                weights[y,groups.get(symbol,symbol)] += quantity*panel[symbol][i].close/row["nav"]
        for fill in row["executions"]:
            if fill["shares"]>0:
                entries[groups.get(fill["symbol"],fill["symbol"])]+=1
    result["sector_net_pnl"], result["sector_buy_fills"] = dict(sectors),dict(entries)
    result["annual_sector_exposure"] = {str(y):{g:v/counts[y] for (a,g),v in weights.items() if a==y} for y in counts}
    return result


def run(output,followup=False):
    original,args,frozen,small,activation,proof,old_context = input_data()
    sessions,panel,_,_,_,_,_,groups,_ = args
    index = {day:i for i,day in enumerate(sessions)}
    context,coverage = tape(args,small,activation,old_context,5)
    primary = (*args[:6],context,*args[7:])
    quarterly = fixed_calendar(sessions,"quarter")
    if followup:
        no5,coverage_no5 = tape(args,small,activation,old_context,0)
        secondary = (*args[:6],no5,*args[7:])
        coverage = {"primary":coverage,"no5":coverage_no5}
    previous = json.loads((ROOT/"RESULTS"/C1/"SOURCES.json").read_bytes())
    c3_path = ROOT/"RESULTS"/C3
    c3_bytes = (c3_path/"METRICS.json").read_bytes()
    if hashlib.sha256(c3_bytes).hexdigest()!=json.loads((c3_path/"SOURCES.json").read_bytes())["metrics_sha256"]:
        raise ValueError("historical C3 metrics identity changed")
    previous_c3 = json.loads(c3_bytes)
    arms = FOLLOWUP if followup else ARMS
    results, hashes, smh_receipts = {},{},{}
    output.mkdir(parents=True,exist_ok=True)
    ledger_hash = hashlib.sha256()
    with (output/"LEDGERS.jsonl").open("wb") as stream:
        for fee,scenario in SCENARIOS.items():
            if fee not in COMMON_COSTS:
                continue
            smh = replay("SMH",scenario,*original)
            encoded = serialize({"name":"SMH","scenario":fee,"daily":smh})
            smh_receipts[fee] = hashlib.sha256(encoded).hexdigest()
            if smh_receipts[fee]!=previous["account_sha256"][fee]["SMH"]:
                raise ValueError("SMH baseline identity changed")
            results[fee] = {"SMH":summary(smh,groups,panel,index),"historical_c3":previous_c3["accounts"][fee]}
            hashes[fee] = {}
            for label,policy in arms.items():
                arm_args = secondary if label.endswith("_no5") else primary
                calendar = quarterly if label.endswith("_q") else None
                rows = replay("prototype",scenario,*arm_args,policy=make_policy(*policy,small,groups),
                              rebalance_calendar=calendar)
                if len(rows)!=2262 or any(len(r["tickets"])>15 for r in rows):
                    raise ValueError("account clock or ticket mismatch")
                results[fee][label] = summary(rows,groups,panel,index)
                data = serialize({"scenario":fee,"name":label,"daily":rows})
                stream.write(data)
                ledger_hash.update(data)
                hashes[fee][label] = hashlib.sha256(data).hexdigest()
    factor = {}
    if not followup:
        for fee,group in results.items():
            v = {k:group[k]["cagr"] for k in ARMS}
            factor[fee] = {"expand_price":v["C"]-v["A"],"expand_blend":v["D"]-v["B"],
                           "finance_small":v["B"]-v["A"],"finance_wide":v["D"]-v["C"],
                           "interaction":(v["D"]-v["C"])-(v["B"]-v["A"]),
                           "finance_matched_small":v["B"]-v["A_match"],
                           "finance_matched_wide":v["D"]-v["C_match"],
                           "coverage_small":v["A_match"]-v["A"],"coverage_wide":v["C_match"]-v["C"]}
    data = serialize({"accounts":results,"factorial_cagr":factor,"coverage":coverage,
                      "target_nav":CAPITAL*D("1.5")**9})
    (output/"METRICS.json").write_bytes(data)
    (output/"RECEIPT.json").write_bytes(serialize({"arms":tuple(arms),"frozen":frozen,"universe":proof,
        "account_sha256":hashes,"metrics_sha256":hashlib.sha256(data).hexdigest(),
        "ledgers_sha256":ledger_hash.hexdigest(),"smh_account_sha256":smh_receipts}))
    for k,v in results["25c_10s"].items():
        if k!="historical_c3":
            print(k,round(v["cagr"]*100,3),round(v["mdd"]*100,3),round(v["end_nav"],2),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=LOCAL/TASK/"main")
    parser.add_argument("--audit",action="store_true")
    parser.add_argument("--followup",action="store_true")
    options=parser.parse_args()
    if options.audit:
        audit(options.output,scenarios=COMMON_COSTS)
    else:
        run(options.output,options.followup)
