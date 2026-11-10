"""Test reallocation of verified settled trend-exit proceeds under the frozen A_q policy."""
import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path

from CODE.preopen_batch import LIMIT_BAND, affordable_at_limit, cost
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT
from tools.replay_c2_portfolio_optimization import audit, paired_bridge
from tools.replay_pit_return_discovery import COMMON_COSTS, input_data, make_policy, summary, tape
from tools.replay_portfolio_discovery import fixed_calendar
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize

TASK = "us-c2-strong-holdings-capital-reallocation-20261110"
PREVIOUS = "us-c2-pit-stock-universe-return-discovery-20261110"
ARMS = ("OFF","ON","SMH")
MAIN = "25c_10s"
ZERO, ONE = D(0), D(1)


@dataclass
class CashLot:
    source: str
    due: date
    amount: D


class ExitFunds:
    def __init__(self):
        self.lots = []

    def add(self, source, due, amount):
        if amount <= ZERO or any(lot.source==source for lot in self.lots):
            raise ValueError("invalid exit cash lot")
        self.lots.append(CashLot(source,due,amount))

    def confirmed(self, day):
        return sum((lot.amount for lot in self.lots if lot.due<=day),ZERO)

    def take(self, day, amount):
        if amount<ZERO or amount>self.confirmed(day):
            raise ValueError("cannot spend unsettled exit cash")
        source_allocations = []
        for lot in self.lots:
            if lot.due>day or amount==ZERO:
                continue
            used = min(amount,lot.amount)
            source_allocations.append((lot.source,used))
            lot.amount -= used
            amount -= used
        self.lots = [lot for lot in self.lots if lot.amount]
        return source_allocations

    def reset(self):
        expired = [(lot.source,lot.amount) for lot in self.lots]
        self.lots.clear()
        return expired


def allowed_quantity(current_value, sector_value, nav, limit, budget, commission):
    room = min(nav/2-current_value,nav*2/3-sector_value)
    shares = int(max(ZERO,room)/limit)
    return affordable_at_limit(shares,limit,budget,commission)


class Reallocation:
    def __init__(self,panel,groups,commission):
        self.panel,self.groups,self.commission = panel,groups,commission
        self.funds = ExitFunds()
        self.exits, self.previous, self.extra = set(),set(),{}
        self.entry = None
        self.trace = {}

    def qualified(self,s,info):
        i,mark = info["i"],info["marks"][s]
        bars = self.panel[s]
        if s not in info["trends"] or s in info["issuer_block"] or mark<5:
            return None
        change = mark/bars[i-127].close-1
        if change<=ZERO or sum((b.close*b.volume for b in bars[i-20:i]),ZERO)<200_000_000:
            return None
        return change

    def plan(self,day,info,positions,desired,weights,nav,buying_power,refresh):
        chosen = set(weights)
        expired = self.funds.reset() if refresh else []
        if refresh:
            self.exits.clear()
        else:
            self.exits.update(self.previous-chosen)
            self.exits.difference_update(chosen)
        self.previous = chosen
        if refresh or info["cap"]!=ONE:
            self.extra.clear()
        self.extra = {s:q for s,q in self.extra.items() if s in chosen}
        target = {s:q+self.extra.get(s,0) for s,q in desired.items()}
        pre_clipped = self.funds.take(day,max(ZERO,self.funds.confirmed(day)-buying_power))
        confirmed = self.funds.confirmed(day)
        self.trace = {"confirmed_before":confirmed,"quarter_expired":expired,"preopen_cash_clipped":pre_clipped,
                      "exit_intents":sorted(self.exits),"credits":[],"spent":[],"boost":None}
        self.entry = None
        if info["cap"]!=ONE or confirmed==ZERO:
            return target
        marks = info["marks"]
        reservation = ZERO
        for symbol,quantity in target.items():
            remaining = quantity-positions.get(symbol,0)
            if remaining>0:
                reservation += cost(remaining,marks[symbol]*(ONE+LIMIT_BAND),self.commission)
        budget = min(confirmed,max(ZERO,buying_power-reservation))
        scores = {s:self.qualified(s,info) for s in sorted(chosen)
                  if positions.get(s,0)>0 and positions[s]>=target[s]}
        for s, score in sorted(((s,v) for s,v in scores.items() if v is not None),key=lambda item:(-item[1],item[0])):
            sector = self.groups[s]
            sector_value = sum((q*marks[t] for t,q in positions.items() if self.groups.get(t)==sector),ZERO)
            limit = marks[s]*(ONE+LIMIT_BAND)
            shares = allowed_quantity(positions[s]*marks[s],sector_value,nav,limit,budget,self.commission)
            if not shares:
                continue
            target[s] = positions[s]+shares
            self.entry = s
            self.trace["boost"] = {"symbol":s,"shares":shares,"preopen_budget":budget,
                                   "base_buy_reserve":reservation,"limit":limit,"signal":score}
            break
        return target

    def observe(self,day,tickets,fills,buying_power):
        boost = self.trace["boost"]
        for fill in fills:
            s,shares = fill["symbol"],fill["shares"]
            if shares<0 and s in self.exits:
                net = fill["gross_net_of_fees"]
                due = fill["bank_due"]
                if due<=day:
                    raise ValueError("trend-exit proceeds must post after execution")
                self.funds.add(fill["id"],due,net)
                self.trace["credits"].append({"id":fill["id"],"symbol":s,"net":net,"due":due})
            if shares>0 and s==self.entry:
                paid = shares*fill["price"]+fill["fee"]
                if paid>boost["preopen_budget"] or shares>boost["shares"]:
                    raise ValueError("reallocation exceeded frozen funded order")
                self.extra[s] = self.extra.get(s,0)+shares
                self.trace["spent"].append({"id":fill["id"],"symbol":s,"shares":shares,
                                           "amount":paid,"sources":self.funds.take(day,paid)})
        if boost:
            boost["sent"] = any(t.symbol==boost["symbol"] and t.shares>0 for t in tickets)
        self.trace["bank_cash_clipped"] = self.funds.take(day,max(ZERO,self.funds.confirmed(day)-buying_power))
        self.trace["confirmed_after"] = self.funds.confirmed(day)
        self.trace["pending_after"] = sum((lot.amount for lot in self.funds.lots if lot.due>day),ZERO)
        return self.trace


def funding_metrics(rows, panel, groups, index):
    totals = Counter()
    donors, recipients = Counter(),Counter()
    peak_sector, max_pending, max_confirmed = ZERO,ZERO,ZERO
    for row in rows:
        day = row["day"]
        values = Counter()
        for s,q in row["positions"].items():
            values[groups.get(s,s)] += q*panel[s][index[day]].close/row["nav"]
        peak_sector = max(peak_sector,max(values.values(),default=ZERO))
        trace = row.get("allocation")
        if not trace:
            continue
        max_pending = max(max_pending,trace["pending_after"])
        max_confirmed = max(max_confirmed,trace["confirmed_before"])
        totals["planned"] += trace["boost"] is not None
        totals["sent"] += bool(trace["boost"] and trace["boost"]["sent"])
        totals["filled"] += len(trace["spent"])
        totals["source_fills"] += len(trace["credits"])
        for credit in trace["credits"]:
            donors[credit["symbol"]] += credit["net"]
        for spend in trace["spent"]:
            recipients[spend["symbol"]] += spend["amount"]
        for key in ("quarter_expired","preopen_cash_clipped","bank_cash_clipped"):
            totals[key] += sum((v for _,v in trace[key]),ZERO)
    return {"counts":dict(totals),"source_net_sales":dict(donors),"recipient_cost":dict(recipients),
            "total_source_net_sales":sum(donors.values(),ZERO),"total_recipient_cost":sum(recipients.values(),ZERO),
            "peak_unsettled_tagged":max_pending,"peak_confirmed_tagged":max_confirmed,"peak_sector_weight":peak_sector}


def run(output):
    original,args,frozen,small,activation,proof,old_context = input_data()
    sessions,panel,_,_,_,_,_,groups,_ = args
    index = {day:i for i,day in enumerate(sessions)}
    context,_ = tape(args,small,activation,old_context,5)
    args = (*args[:6],context,*args[7:])
    quarterly = fixed_calendar(sessions,"quarter")
    source = json.loads((ROOT/"RESULTS"/PREVIOUS/"SOURCES.json").read_bytes())["followup"]
    output.mkdir(parents=True,exist_ok=True)
    results, hashes = {},{}
    ledger_hash = hashlib.sha256()
    with (output/"LEDGERS.jsonl").open("wb") as stream:
        for fee in COMMON_COSTS:
            scenario = SCENARIOS[fee]
            def candidate(allocation=None):
                return replay("prototype",scenario,*args,policy=make_policy(False,"price",small,groups),
                              rebalance_calendar=quarterly,allocation=allocation)
            off = candidate()
            smh = replay("SMH",scenario,*original)
            for label,rows,expect in (
                ("A_q",off,source["account_sha256"][fee]["A_q"]),
                ("SMH",smh,source["smh_account_sha256"][fee]),
            ):
                data = serialize({"name":label,"scenario":fee,"daily":rows})
                if hashlib.sha256(data).hexdigest()!=expect:
                    raise ValueError(f"original {label} replay identity changed")
            on = candidate(Reallocation(panel,groups,scenario[0]))
            if any((a["day"],a["selected"],a["targets"]) != (b["day"],b["selected"],b["targets"])
                   for a,b in zip(off,on,strict=True)):
                raise ValueError("allocation changed the matched base policy")
            results[fee],hashes[fee] = {},{}
            for name,rows in (("OFF",off),("ON",on),("SMH",smh)):
                results[fee][name] = {**summary(rows,groups,panel,index),"funding":funding_metrics(rows,panel,groups,index)}
                encoded = serialize({"name":name,"scenario":fee,"daily":rows})
                stream.write(encoded)
                ledger_hash.update(encoded)
                hashes[fee][name] = hashlib.sha256(encoded).hexdigest()
            results[fee]["paired"] = paired_bridge(on,off,panel,index)
            print(fee,*(f"{arm} {results[fee][arm]['cagr']:.3%}" for arm in ARMS),flush=True)
    payload = serialize({"accounts":results,"target_nav":CAPITAL*D("1.5")**9})
    (output/"METRICS.json").write_bytes(payload)
    (output/"RECEIPT.json").write_bytes(serialize({"arms":ARMS,"frozen":frozen,
        "account_sha256":hashes,"metrics_sha256":hashlib.sha256(payload).hexdigest(),
        "ledgers_sha256":ledger_hash.hexdigest(),"baseline_aq_parity":len(COMMON_COSTS),
        "baseline_smh_parity":len(COMMON_COSTS),"universe":proof}))


def audit_funding(output):
    audit(output,scenarios=COMMON_COSTS)
    source_counts = {}
    with (output/"LEDGERS.jsonl").open("rb") as stream:
        for line in stream:
            account = json.loads(line)
            if account["name"]!="ON":
                continue
            lots, previous, selected, exits, prior_quarter = {},{},set(),set(),None
            counts = Counter()
            for row in account["daily"]:
                d = date.fromisoformat(row["day"])
                q = (d.year,(d.month-1)//3)
                current = set(row["selected"])
                source = row["allocation"]
                due_total = lambda: sum((amount for due,amount in lots.values() if due<=row["day"]),ZERO)
                def remove(changes,*,confirmed=True):
                    for order,raw in changes:
                        due,remaining = lots[order]
                        amount = D(raw)
                        if not ZERO<amount<=remaining or (confirmed and due>row["day"]):
                            raise ValueError("saved funding used invalid or unsettled proceeds")
                        if amount==remaining:
                            del lots[order]
                        else:
                            lots[order] = due,remaining-amount
                if q!=prior_quarter:
                    remove(source["quarter_expired"],confirmed=False)
                    if lots:
                        raise ValueError("quarter reset retained old allocations")
                    exits.clear()
                else:
                    exits.update(selected-current)
                    exits.difference_update(current)
                    if source["quarter_expired"]:
                        raise ValueError("unexpected cash expiry inside the quarter")
                if exits!=set(source["exit_intents"]):
                    raise ValueError("cash-source exits did not match the signal tape")
                remove(source["preopen_cash_clipped"])
                before = D(source["confirmed_before"])
                if before!=due_total() or before>D(row["opening_buying_power"]):
                    raise ValueError("saved opening exit credit did not reconcile")
                fills = {x["id"]:x for x in row["executions"]}
                for credit in source["credits"]:
                    order = credit["id"]
                    fill = fills[order]
                    if (order in lots or fill["shares"]>=0 or fill["symbol"] not in exits or
                            fill["bank_due"]!=credit["due"] or credit["due"]<=row["day"] or
                            D(fill["gross_net_of_fees"])!=D(credit["net"])):
                        raise ValueError("saved funding credit was not a valid exit sale")
                    lots[order] = credit["due"],D(credit["net"])
                    counts["exit_source_fills"] += 1
                boost = source["boost"]
                if boost:
                    s = boost["symbol"]
                    if (q==prior_quarter and D(row["g_cap"])==ONE and previous.get(s,0)>0
                            and s in current and s not in row["issuer_add_blocks"]):
                        if boost["sent"]:
                            orders = [t for t in row["tickets"] if t["symbol"]==s]
                            if len(orders)!=1 or orders[0]["shares"]!=boost["shares"]:
                                raise ValueError("saved extra order changed after planning")
                    else:
                        raise ValueError("extra order violated prior holdings, G or I")
                if len(source["spent"])>1:
                    raise ValueError("more than one cash-funded recipient in one batch")
                for item in source["spent"]:
                    fill = fills[item["id"]]
                    amount = D(item["amount"])
                    if (fill["shares"]<=0 or fill["shares"]!=item["shares"] or fill["symbol"]!=boost["symbol"] or
                            amount!=D(fill["price"])*fill["shares"]+D(fill["fee"]) or
                            amount!=sum(D(v) for _,v in item["sources"]) or amount>D(boost["preopen_budget"])):
                        raise ValueError("saved extra fill funding or price mismatched")
                    remove(item["sources"])
                    counts["funded_fills"] += 1
                remove(source["bank_cash_clipped"])
                pending = sum((amount for due,amount in lots.values() if due>row["day"]),ZERO)
                if (D(source["confirmed_after"])!=due_total() or D(source["pending_after"])!=pending
                        or due_total()>D(row["buying_power"])):
                    raise ValueError("saved closing exit credit did not reconcile")
                prior_quarter, selected, previous = q,current,row["positions"]
            source_counts[account["scenario"]] = dict(counts)
    if set(source_counts)!=set(COMMON_COSTS):
        raise ValueError("missing saved ON funding evidence")
    path = output/"AUDIT.json"
    evidence = json.loads(path.read_bytes())
    evidence["funding_reconciliation"] = source_counts
    path.write_bytes(serialize(evidence))
    print(json.dumps(evidence,sort_keys=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=LOCAL/TASK)
    parser.add_argument("--audit",action="store_true")
    opts=parser.parse_args()
    if opts.audit:
        audit_funding(opts.output)
    else:
        run(opts.output)
