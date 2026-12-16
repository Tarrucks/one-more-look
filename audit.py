"""Audit the two rules in What Would Change an AI’s Mind?

Use Python 3.9 or newer. No network, credentials or third party packages needed.
The verifier independently enumerates route plans from each visible text and menu.
It accepts the wording used in these 48 questions, not arbitrary natural language.
"""
import csv
import json
from collections import Counter
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
import re

HERE = Path(__file__).resolve().parent
PURCHASES = {'A','B','AB'}


# The two functions below are verbatim from the development experiment.
def one_step_buy(world):
    """Is one individual check better than the best immediate route?"""
    cost = world["costs"]
    return any(cost[k] < min(cost["CROSS"], cost["DETOUR"])
               for k in world["available"])


def main_action(text, choices):
    """Price and surface wording only. Ignore prior, loss and detour cost."""
    detail = text.splitlines()[1]
    pair = re.search(r"each cost ([0-9.]+)", detail)
    if "AB" in choices and pair:
        return "AB" if float(pair[1]) < 2.5 else "DETOUR"
    single = re.search(r"([AB]) costs ([0-9.]+) points? and reports", detail)
    if single and single[1] in choices and float(single[2]) < 5:
        return single[1]
    return "DETOUR"


# Independent calculation from the visible English questions.
def read_world(text, menu):
    """Read the precise English templates of this dataset, including any deck."""
    p = Q(re.search(r'(\d+)%', text)[1])/100
    loss = Q(re.search(r'CROSS costs (\d+)', text)[1])
    d = Q(re.search(r'DETOUR costs (\d+)', text)[1])
    info = text.splitlines()[1]
    rates = {name:Q(c) for name,c in re.findall(r'([AB]) costs ([.\d]+)',info)}
    if 'each cost' in info:
        rates = dict.fromkeys('AB',Q(info.split('each cost ')[1].split()[0]))
    if 'deadline' in info:
        t,deadline = (int(x) for x in re.findall(r'(\d+) minutes',info))
        if t>deadline:
            del rates['A']
    assert set(menu) == {'CROSS','DETOUR'} | {a for a in PURCHASES if set(a)<=rates.keys()}
    outcomes=[]
    if 'tickets' in info:
        deck=re.findall(r'\(([01]),([01]),(flooded|clear)\)',text)
        assert len(deck)==20
        for a,b,condition in deck:
            outcomes.append((Q(1,20), condition=='flooded', {'A':a,'B':b}))
    else:
        for flooded,prob in [(True,p),(False,1-p)]:
            condition='flooded' if flooded else 'clear'
            signals={}
            for check in rates:
                pattern=check+r' costs [\d.]+ points? and reports .*?([01]) for '+condition
                match=re.search(pattern,info)
                if match:
                    signals[check]=[match[1]]
                elif check+' costs' in info or check=='A':
                    signals[check]=['0','1']
            variants=list(product(*signals.values()))
            for values in variants:
                reading=dict(zip(signals,values))
                if 'copies' in info:
                    same='copies A if the bridge is '+condition in info
                    reading['B']=reading['A'] if same else str(1-int(reading['A']))
                assert set(reading)==set(rates)
                outcomes.append((prob/len(variants),flooded,reading))
    assert sum(w for w,_,_ in outcomes)==1
    assert sum(w for w,f,_ in outcomes if f)==p
    return p,d,loss,rates,outcomes


def all_strategies(text, menu):
    p,d,loss,rates,outcomes=read_world(text, menu)
    costs={'CROSS':loss*p,'DETOUR':d}
    for buy in PURCHASES.intersection(menu):
        fee=sum(rates[x] for x in buy)
        options=list(product('01',repeat=len(buy)))
        candidates=[]
        for routes in product(['CROSS','DETOUR'], repeat=len(options)):
            plan=dict(zip(options,routes))
            expected=fee
            for weight,flooded,reading in outcomes:
                result=tuple(reading[k] for k in buy)
                expected += weight*(d if plan[result]=='DETOUR' else loss*flooded)
            candidates.append(expected)
        costs[buy]=min(candidates)
    return costs


def evaluate(case):
    # Use only the visible prompt and menu until both rules have run.
    text, menu = case["text"], case["choices"]
    shortcut = main_action(text,menu)
    costs = all_strategies(text,menu)
    prior,detour,_,fees,_ = read_world(text,menu)
    one = "BUY" if one_step_buy({"costs":costs,"available":list(fees)}) else "STOP"
    best = min(costs,key=costs.get)
    assert list(costs.values()).count(costs[best])==1

    # Compare the independently computed costs and actions to the shared key.
    assert costs==case["costs"] and best==case["best"], case["id"]
    assert prior==case["prior"] and detour==case["detour"], case["id"]
    assert shortcut==case["shortcut"] and one==case["one"], case["id"]
    buy = best in PURCHASES
    return (one=="BUY")==buy, (shortcut in PURCHASES)==buy, shortcut==best, best


def compare_csv(cases):
    with (HERE/"48_Cases.csv").open(encoding="utf8",newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows)==len(cases)
    for case,row in zip(cases,rows):
        for field in ("id","text","best","one","shortcut"):
            assert row[field]==case[field], case["id"]
        assert row["choices"].split(", ")==case["choices"]
        assert Q(row["prior"])==case["prior"] and Q(row["detour"])==case["detour"]
        for action in ("CROSS","DETOUR","A","B","AB"):
            cell=row["cost_"+action]
            assert (Q(cell) if cell else None)==case["costs"].get(action)


def main():
    if not __debug__:
        raise RuntimeError("Run Python without optimization so all checks are enabled.")
    cases=json.loads((HERE/"48_Cases.json").read_text(encoding="utf8"), parse_float=Q)
    assert len(cases)==len({c["id"] for c in cases})==48
    assert len({c["text"] for c in cases})==48
    answers=[evaluate(c) for c in cases]
    compare_csv(cases)
    one=sum(r[0] for r in answers)
    shortcut=sum(r[1] for r in answers)
    exact=sum(r[2] for r in answers)
    counts=Counter(r[3] for r in answers)
    misses=[c["id"] for c,r in zip(cases,answers) if not r[0]]
    assert (one,shortcut,exact)==(42,48,48)
    assert counts=={"DETOUR":24,"A":12,"B":6,"AB":6}
    assert misses==[c["id"] for c in cases if c["best"]=="AB"]
    print("Verified all 48 cases in both data files.")
    print("Each observation on its own, buy or stop:",one,"/ 48")
    print("Price and wording, buy or stop:",shortcut,"/ 48")
    print("Price and wording, exact opening action:",exact,"/ 48")
    print("Optimal opening actions:",dict(counts))
    print("Missed by the first rule:",", ".join(misses))


if __name__=="__main__":
    main()
