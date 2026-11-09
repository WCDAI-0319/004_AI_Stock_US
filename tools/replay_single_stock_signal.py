"""Point-in-time 2017/2018 single-stock ablation with frozen 2019+ validation."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from itertools import combinations
from math import sqrt
from pathlib import Path
from statistics import fmean, pstdev, stdev
import sys

from CODE.gim_satellite_inputs import HISTORY, cohort, financial_records, select_financial
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, build_panel, load_prices
from tools.replay_forward_pool import COSTS, audit_settlement, last_execution_day, percentile, select, trade_audit, position_audit
from tools.replay_fubon_buying_power import BrokerExecution
from tools.replay_g_downside_gate import daily_economics
from tools.replay_g_etf_priority import prepare
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, metrics, quarter_inputs, replay
from tools.replay_gim_timing import ARCHIVE, PRIOR, inputs
from tools.replay_joint_extrema import drawdown
from tools.replay_v3_batch import encode

TASK = "us-c1-single-stock-return-signal-2017-2018-20261110"
WORK = LOCAL / TASK
HORIZONS = (5,10,20)
COLUMNS = {"MEAN":(), "MOM":(0,1), "FUND":(2,3), "COMBO":(0,1,2,3)}
START = date(2019,1,1)
BUDGET = D(".15")


def phase(day):
    return 2017 if day.year==2017 else 2018 if day.year==2018 else 2019 if 2019<=day.year<=2025 else None


def solve(matrix, vector):
    size=len(vector)
    augmented=[list(row)+[b] for row,b in zip(matrix,vector,strict=True)]
    for i in range(size):
        k=max(range(i,size),key=lambda j:abs(augmented[j][i]))
        augmented[k],augmented[i]=augmented[i],augmented[k]
        a=augmented[i][i]
        augmented[i]=[v/a for v in augmented[i]]
        for j in range(size):
            if j!=i:
                factor=augmented[j][i]
                augmented[j]=[v-factor*x for v,x in zip(augmented[j],augmented[i],strict=True)]
    return [row[-1] for row in augmented]


def fit(rows, columns):
    y=[r["return"] for r in rows]
    center=fmean(y)
    vectors=[[r["x"][i] for r in rows] for i in columns]
    means=[fmean(v) for v in vectors]
    scales=[pstdev(v) or 1 for v in vectors]
    z=[[(x-m)/s for x in v] for v,m,s in zip(vectors,means,scales,strict=True)]
    matrix=[[sum(a*b for a,b in zip(u,v,strict=True))+(10 if i==j else 0)
             for j,v in enumerate(z)] for i,u in enumerate(z)]
    rhs=[sum(a*(b-center) for a,b in zip(v,y,strict=True)) for v in z]
    return {"columns":columns,"mean":means,"scale":scales,"beta":solve(matrix,rhs),
            "intercept":center,"training_rows":len(rows)}


def predict(model, x):
    return model["intercept"]+sum(b*(x[i]-m)/s for i,m,s,b in
        zip(model["columns"],model["mean"],model["scale"],model["beta"],strict=True))


def daily_inputs(sessions,panel,group,records):
    data={}
    start=next(i for i,d in enumerate(sessions) if d.year==2017)
    for i in range(start,len(sessions)):
        day=sessions[i]
        data[day]={}
        for s in group:
            marks=panel[s][i-21:i]
            adv=sum(b.close*b.volume for b in marks[1:])/20
            previous=[float(b.close/a.close-ONE) for a,b in zip(marks,marks[1:])]
            fact=select_financial(records[s],day)
            common=fact is not None and "growth" in fact and "margin" in fact
            if fact and fact["filed"]>=day:
                raise ValueError("Filing was not available")
            data[day][s]={"x":(float(marks[-1].close/marks[0].close-ONE),pstdev(previous),
                                float(fact["growth"]) if common else None,float(fact["margin"]) if common else None),
                          "admitted":adv>=10_000_000,"common":common,"adv20":adv,
                          "filed":fact["filed"] if fact else None,"accession":fact["accession"] if fact else None,
                          "as_of_close":sessions[i-1]}
    return data,start


def make_rows(sessions,panel,data,horizon,start):
    for i in range(start,len(sessions)):
        day=sessions[i]
        end=sessions[i+horizon] if i+horizon<len(sessions) else None
        valid=end is not None and phase(day)==phase(end)
        for s,values in data[day].items():
            y=float(panel[s][i+horizon].opening/panel[s][i].opening-ONE) if valid else None
            yield {"ticker":s,"day":day,"end":end if valid else None,"return":y,
                   "grid":(i-start)%horizon==0,**values}


def groups_by_day(rows):
    groups=defaultdict(list)
    for row in rows:
        groups[row["day"]].append(row)
    return groups


def forecast_score(rows,model,radius):
    groups=groups_by_day(rows)
    daily=[]
    for day,block in groups.items():
        scores={r["ticker"]:predict(model,r["x"]) for r in block}
        error=[abs(scores[r["ticker"]]-r["return"]) for r in block]
        top=sorted(block,key=lambda r:(-scores[r["ticker"]],r["ticker"]))[:max(1,len(block)//2)]
        comparables=list(combinations(block,2))
        concordance=[]
        for a,b in comparables:
            ds=scores[a["ticker"]]-scores[b["ticker"]]
            dy=a["return"]-b["return"]
            concordance.append(.5 if ds==0 or dy==0 else float(ds*dy>0))
        daily.append({"day":day,"n":len(block),"absolute":fmean(error),
                      "mse":fmean(e*e for e in error),
                      "direction":fmean((scores[r["ticker"]]>0)==(r["return"]>0) for r in block),
                      "interval":fmean(e<=radius for e in error) if radius is not None else None,
                      "top_excess":fmean(r["return"] for r in top)-fmean(r["return"] for r in block),
                      "concordance":fmean(concordance) if concordance else None})
    def summary(block):
        result={"rows":sum(x["n"] for x in block),"dates":len(block)}
        for key in ("absolute","mse","direction","interval","top_excess","concordance"):
            values=[x[key] for x in block if x[key] is not None]
            if values:
                result[key]=fmean(values)
        return result
    return {"full":summary(daily),"2019_2021":summary([r for r in daily if 2019<=r["day"].year<=2021]),
            "2022_2025":summary([r for r in daily if 2022<=r["day"].year<=2025]),"daily":daily}


def difference_interval(left,right):
    diffs=[b["absolute"]-a["absolute"] for a,b in zip(left["daily"],right["daily"],strict=True)]
    blocks=[fmean(diffs[i:i+4]) for i in range(0,len(diffs)-3,4)]
    if len(blocks)<2:
        return None
    center=fmean(blocks)
    delta=1.96*stdev(blocks)/sqrt(len(blocks))
    return [center-delta,center+delta]


def study_forecasts(sessions,panel,data,start,h):
    rows=list(make_rows(sessions,panel,data,h,start))
    samples=[r for r in rows if r["grid"] and r["return"] is not None and r["common"] and r["admitted"]]
    learn=[r for r in samples if r["day"].year==2017]
    calibrate=[r for r in samples if r["day"].year==2018]
    validate=[r for r in samples if r["day"].year>=2019]
    validation,models,output={}, {}, {}
    for name,columns in COLUMNS.items():
        initial=fit(learn,columns)
        radius=percentile([abs(r["return"]-predict(initial,r["x"])) for r in calibrate],.90)
        model=fit(learn+calibrate,columns)
        scores=forecast_score(validate,model,radius)
        validation[name]={"2018":forecast_score(calibrate,initial,radius)["full"],"test":scores,
                          "initial_model":initial,"fixed_model":model,"radius90_2018":radius}
        models[name]=model
    for name in COLUMNS:
        test=validation[name]["test"]
        base=validation["MEAN"]["test"]
        test["mae_improvement_ci95"]=difference_interval(test,base)
        for key in ("full","2019_2021","2022_2025"):
            test[key]["r2_vs_mean"]=1-test[key]["mse"]/base[key]["mse"]
    wider=[r for r in rows if r["grid"] and r["return"] is not None and r["admitted"] and r["day"]>=START]
    wide=forecast_score(wider,models["MOM"],validation["MOM"]["radius90_2018"])
    wide.pop("daily")
    for row in rows:
        vals={}
        for name,model in models.items():
            if row["admitted"] and (row["common"] or name=="MOM") and row["day"].year>=2018:
                historical_validation=row["day"].year==2018
                prediction=predict(validation[name]["initial_model"] if historical_validation else model,row["x"])
                q=validation[name]["radius90_2018"]
                vals[name]={"return":prediction,"multiple":1+prediction,
                            "interval":None if historical_validation else [prediction-q,prediction+q]}
        day=str(row["day"])
        output.setdefault(day,{})[row["ticker"]]={"prediction":vals,"end":row["end"],"realized":row["return"],
            "as_of_close":row["as_of_close"],"filed":row["filed"],"accession":row["accession"],
            "financial_coverage":"PIT" if row["common"] else "UNKNOWN","liquidity_pass":row["admitted"]}
    return validation,wide,output,models,{"train2017":len(learn),"calibration2018":len(calibrate),
                                         "common_test":len(validate),"wide_test":len(wider)}


def schedule(study,data,predictions,group,clock,h,arm,end):
    selected,targets,intent=(),{},{}
    for i,day in enumerate(study):
        cap=clock[day][0]
        before=selected
        available={s for s,r in data[day].items() if r["admitted"] and r["common"]}
        if day<=end:
            selected=tuple(s for s in selected if s in available)
            if i%h==0:
                scores={s:predictions[str(day)][s]["prediction"][arm]["return"] for s in available} if arm!="EQUAL" else {}
                selected=select(scores,(),3,group,lambda _:0,threshold=False)[0] if arm!="EQUAL" else tuple(sorted(available))
            removed=sorted(set(before)-set(selected))
            added=sorted(set(selected)-set(before))
            if removed or added:
                record=[]
                for s in added:
                    old=next((o for o in removed if group[o]==group[s]),None) or (removed[0] if removed else None)
                    if old:
                        removed.remove(old)
                    record.append({"old":old,"new":s,"reason":"FORCED_REPLACEMENT" if old and old not in available else
                                   "RANK_SWAP" if old else "CASH_ENTRY"})
                record.extend({"old":s,"new":None,"reason":"INELIGIBLE_EXIT" if s not in available else "EXIT_TO_CASH"}
                              for s in removed)
                intent[str(day)]=record
        counts=Counter(group[s] for s in selected)
        sector_n=len(counts)
        weight={s:BUDGET/sector_n/counts[group[s]] if arm=="EQUAL" else D(".05") for s in selected}
        targets[day]={"QQQ":D(".70")*cap,**{s:v*cap for s,v in weight.items()}}
    return targets,intent


def account_metrics(case,reference,economics):
    daily=case["daily"]
    annual={}
    for year in range(2019,2026):
        rows=[r for r in daily if r["day"].year==year]
        days=[r["day"] for r in rows]
        start=economics[days[0]]["opening_nav"]
        annual[year]={"end_nav":rows[-1]["nav"],"return":rows[-1]["nav"]/start-ONE,
                      **drawdown(days,[r["nav"] for r in rows],start),
                      "commission":sum(economics[d]["commission"] for d in days),
                      "slippage":sum(economics[d]["slippage"] for d in days)}
    stats={k:metrics(daily,reference["daily"],a,b) for k,(a,b) in {
        "full":(2019,2025),"2019_2021":(2019,2021),"2022_2025":(2022,2025)}.items()}
    mean_nav=sum(r["nav"] for r in daily)/len(daily)
    return {**stats,"annual":annual,"end_nav":daily[-1]["nav"],"tickets":case["tickets"],
            "fees":case["fees"],"slippage":case["slippage"],
            "exposure":sum(r["exposure"] for r in daily)/len(daily),
            "turnover_annual":sum(v["notional"] for v in economics.values())/mean_nav/7,
            "shortage_days":case["pending_buy"]}


def run(out):
    sessions,_,clock,bank,frozen,_,_=prepare()
    existing,panel,_,pool,_,_,prior,_=inputs()
    if sessions!=existing:
        raise ValueError("Stock and execution calendars differ")
    audit=Path(HISTORY)/"q1-2017/PROXY_2017Q1_CANDIDATE_AUDIT.csv"
    sample=cohort(audit,Path(HISTORY)/"SEC_SIC_OBSERVATIONS.csv")
    group={s:sector for sector,members in pool.items() for s in members if s not in {"GE","EXC"}}
    records={r["symbol"]:financial_records(PRIOR/f"CIK{r['issuer_cik']}.json")
             for sector in sample for r in sample[sector] if r["symbol"] in group}
    _,added=build_panel(load_prices(ARCHIVE,{"SPY":"20160104","SMH":"20160104"}),{"SPY":"20160104","SMH":"20160104"})
    panel={s:panel[s] for s in ("QQQ","XLK","XLI","XLU",*sorted(group))}
    panel.update(added)
    data,start=daily_inputs(sessions,panel,group,records)
    output,verification,coverage={}, {}, {}
    for h in HORIZONS:
        scores,wide,forecast,_,counts=study_forecasts(sessions,panel,data,start,h)
        verification[h]={"common":scores,"wide_momentum":wide}
        output[h]=forecast
        coverage[h]=counts
    preferred=min(HORIZONS,key=lambda h:(verification[h]["common"]["COMBO"]["2018"]["absolute"]/
                                          verification[h]["common"]["MEAN"]["2018"]["absolute"],h))
    study=tuple(d for d in sessions if d>=START)
    active={d:clock[d] for d in study}
    neutral=dict.fromkeys(study,(ONE,False))
    quarters=quarter_inputs(study,{})
    index={day:i for i,day in enumerate(sessions)}
    study_panel={s:[panel[s][index[d]] for d in study] for s in panel}
    cutoff=last_execution_day(sessions,bank)
    all_accounts,paired={},{}
    out.mkdir(parents=True,exist_ok=True)
    (out/"PREDICTIONS.json").write_bytes(encode(output))
    hashes={"PREDICTIONS.json":digest(out/"PREDICTIONS.json")}
    for commission,slip in COSTS:
        cost=f"{commission}c_{slip}s"
        def make(label,path,weights,targets=None):
            return replay(study,study_panel,quarters,{},path,label,slip,False,
                          execution=BrokerExecution(study,bank,"B_PHASE",commission_bps=commission),
                          weight_builder=lambda *_:weights,
                          weight_schedule=None if targets is None else lambda d,_:dict.fromkeys(study_panel,ZERO)|targets[d],
                          execution_end=cutoff)
        base={"QQQ":D(".70"),**dict.fromkeys(("XLK","XLI","XLU"),D(".10"))}
        batch={"A0":make("A0",neutral,base),"QQQ":make("QQQ",neutral,{"QQQ":ONE}),
               "SPY":make("SPY",neutral,{"SPY":ONE}),"SMH":make("QQQ",neutral,{"SMH":ONE})}
        trade_data,swaps={},{}
        for h in HORIZONS:
            for arm in (*COLUMNS,"EQUAL"):
                key=f"{h}/{arm}"
                targets,intents=schedule(study,data,output[h],group,active,h,arm,cutoff)
                book=make(key,active,base,targets)
                pair=trade_audit(book,intents,panel,index,sessions,h)
                comparable=[r["net_advantage"] for r in pair if r["reason"]=="RANK_SWAP" and r["net_advantage"] is not None]
                detail,fills=position_audit(book,intents,panel,index)
                trade_data[key]={"pairs":pair,"fills":fills}
                swaps[key]={"n":len(comparable),"mean":sum(comparable)/len(comparable) if comparable else None,
                            "win":D(sum(v>0 for v in comparable))/len(comparable) if comparable else None,**detail}
                batch[key]=book
        all_accounts[cost]={}
        for key,book in batch.items():
            economics=daily_economics(book,panel,sessions,index,commission)
            row=account_metrics(book,batch["SPY"],economics)
            row["settlement"]=audit_settlement(book,BrokerExecution(study,bank,"B_PHASE").book,index)
            all_accounts[cost][key]=row
        for filename,content in ((f"LEDGERS_{cost}.json",batch),(f"TRADES_{cost}.json",trade_data)):
            (out/filename).write_bytes(encode(content))
            hashes[filename]=digest(out/filename)
        paired[cost]=swaps
        print(cost,len(batch),flush=True)
    decisions={}
    for h in HORIZONS:
        for name in ("MOM","FUND","COMBO"):
            test=verification[h]["common"][name]["test"]
            base=verification[h]["common"]["MEAN"]["test"]
            pred=all(test[k]["absolute"]<base[k]["absolute"] for k in ("full","2019_2021","2022_2025"))
            trade=all((r:=all_accounts[cost][f"{h}/{name}"]["full"])["cagr"]>(e:=all_accounts[cost][f"{h}/EQUAL"]["full"])["cagr"]
                      and r["mdd"]>=e["mdd"] for cost in ("25c_10s","50c_10s"))
            decisions[f"{h}/{name}"]={"forecast":pred,"trade":trade}
    result={"prediction":verification,"coverage":coverage,"preferred_horizon_2018":preferred,
            "accounts":all_accounts,"swaps":paired,"decisions":decisions,"source_sha256":prior["input_sha256"],
            "frozen":frozen,"pool":group,"local_sha256":hashes,"sessions":len(study),"holdout":"2026_SEALED"}
    (out/"METRICS.json").write_bytes(encode(result))


if __name__=="__main__":
    output=Path(sys.argv[1]).resolve()
    if not output.is_relative_to(WORK):
        raise ValueError("Use an ignored research output directory")
    run(output)
