"""200 INVENTED books (25 treaties, 100 lines each) on real company names. What does a simple sum by name miss?"""
import csv, json, random, re
from collections import defaultdict
from check import *
N = [tuple(r.values()) for r in csv.DictReader(open("data/names.csv", encoding="utf-8"))]
TH = 20
SWAP = {"LIMITED": "Ltd", "LTD": "Limited", "INC": "Incorporated", "CORP": "Corporation", "COMPANY": "Co", "CORPORATION": "Corp"}

def write(n, r):
    k = r.random()
    if k < .40: return n
    if k < .60: return n.upper()
    if k < .72: return " ".join(SWAP.get(re.sub(r"\W", "", w).upper(), w) for w in n.split())
    if k < .82: return n.replace("&", "and").replace(",", "").replace(".", "")
    if k < .92:                                                         # one letter lost
        i = r.randrange(1, max(2, len(n) - 1)); return n[:i] + n[i + 1:]
    return n[:22].strip()                                               # cut by an old system

def book(r):
    T = {f"T{i:02}": dict(attachment=r.choice([5, 10, 20]), limit=r.choice([10, 20, 30]), share=r.choice([.1, .15, .2, .25])) for i in range(25)}
    big = r.sample(N, 60); L = []
    for t in T:
        for n, c in r.sample(big, 15) + r.sample(N, 85):
            lim = r.choice([10, 15, 25, 50, 75, 100]) if (n, c) in big else r.choice([5, 10, 10, 15, 25])
            bad = r.random() < .01
            L.append(dict(treaty=t, insured=write(n, r), country=c, policy_limit=lim / 1000 if bad else lim, true=(n, c), lim=lim, bad=bad))
    return T, L

S = defaultdict(int)
for s in range(200):
    r = random.Random(s); T, L = book(r)
    true = defaultdict(float)
    for l in L: true[l["true"]] += cost(l["lim"], T[l["treaty"]])
    over = {k for k, v in true.items() if v > TH}; S["over"] += len(over)
    who = {}
    for l in L: who.setdefault((clean(l["insured"]), l["country"]), set()).add(l["true"])
    raw_who = {(l["insured"], l["country"]): l["true"] for l in L}
    raw = accumulate(L, T, name=lambda x: x)
    S["raw"] += len(over & {raw_who[k] for k, v in raw.items() if v > TH})
    tot = accumulate(L, T); hit = [k for k, v in tot.items() if v > TH]
    got = {x for k in hit for x in who[k]} & over; S["clean"] += len(got)
    S["clean_false"] += sum(not (who[k] & over) for k in hit)
    groups = to_confirm(tot, TH); good = 0
    for g, c, _ in groups:
        same = set.intersection(*(who[(n, c)] for n in g)); good += bool(same); got |= same & over
    S["groups"] += len(groups); S["groups_right"] += good; S["confirmed"] += len(got)
    d = unit_doubts(L, T); S["bad"] += sum(l["bad"] for l in L); S["bad_found"] += sum(l["bad"] for l in d); S["bad_false"] += sum(not l["bad"] for l in d)
R = dict(S, books=200, raw_pct=round(100 * S["raw"] / S["over"], 1), clean_pct=round(100 * S["clean"] / S["over"], 1), confirmed_pct=round(100 * S["confirmed"] / S["over"], 1),
         over_per_book=S["over"] / 200, groups_per_book=S["groups"] / 200, groups_right_pct=round(100 * S["groups_right"] / max(1, S["groups"]), 1), units_pct=round(100 * S["bad_found"] / S["bad"], 1))
json.dump(R, open("results.json", "w"), indent=1); print(json.dumps(R, indent=1))
