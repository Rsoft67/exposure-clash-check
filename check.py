"""One company, several treaties: how much could one event cost us in total?

Usage: python check.py treaties.csv lines.csv [threshold in millions]
treaties.csv: treaty, attachment, limit, share          (excess of loss, per insured, millions)
lines.csv:    treaty, insured, country, policy_limit    (millions)
The files are only read. Close spellings are never merged alone: a person confirms them.
"""
import csv, re, sys
from collections import defaultdict
from rapidfuzz import fuzz

LEGAL = {"LTD", "LIMITED", "INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LLC", "LP", "LLP", "PLC", "GMBH", "AG", "SA",
         "SARL", "SAS", "SASU", "SRL", "SPA", "BV", "NV", "KG", "SL", "SLU", "SCI", "KK", "THE", "ULC", "LTEE", "SOCIEDAD", "LIMITADA",
         "SOCIETE", "ANONYME", "KABUSHIKI", "KAISHA", "UG", "MBH", "UNIPERSONAL", "EURL", "SNC", "SAGL", "SOCIETA", "RESPONSABILITA"}
SORT = re.compile(r"^(\d+|[IVX]+)$")


def clean(name):
    s = name.upper().replace("&", " AND ").replace(".", "").replace("'", "")
    w = re.sub(r"[^A-Z0-9]+", " ", s).split()
    return " ".join([x for x in w if x not in LEGAL] or w)


def close(a, b):
    """Probably the same company? A different number (Fund II, Fund III) is always another company."""
    if [x for x in a.split() if SORT.match(x)] != [x for x in b.split() if SORT.match(x)]:
        return False
    short, long = sorted((a, b), key=len)
    if len(short) >= 14 and long.startswith(short):      # name cut by an old system
        return True
    return len(short) >= 6 and fuzz.ratio(a, b) >= 90


def cost(limit, t):
    """What we pay if the whole policy limit is lost."""
    return t["share"] * min(max(limit - t["attachment"], 0), t["limit"])


def accumulate(lines, treaties, name=clean):
    tot = defaultdict(float)
    for l in lines:
        tot[(name(l["insured"]), l["country"])] += cost(l["policy_limit"], treaties[l["treaty"]])
    return tot


def to_confirm(tot, threshold):
    """Groups of close names of the same country that pass the threshold only when put together."""
    by, out = defaultdict(list), []
    for (n, c), v in tot.items():
        if v > 0: by[c].append(n)
    for c, names in by.items():
        left = sorted(names)
        while left:
            group = [left.pop(0)]
            for g in group:                              # the group grows while names are close to one of its names
                near = [x for x in left if close(g, x)]
                group += near
                left = [x for x in left if x not in near]
            values = [tot[(g, c)] for g in group]
            if len(group) > 1 and sum(values) > threshold and max(values) <= threshold:
                out.append((group, c, sum(values)))
    return sorted(out, key=lambda x: -x[2])


def unit_doubts(lines, treaties):
    """A policy more than 100 times smaller than the point where the treaty starts: written in the wrong unit?"""
    return [l for l in lines if l["policy_limit"] * 100 < treaties[l["treaty"]]["attachment"]]


def read(tf, lf):
    T = {r["treaty"]: {k: float(r[k]) for k in ("attachment", "limit", "share")} for r in csv.DictReader(open(tf, encoding="utf-8"))}
    L = [dict(r, policy_limit=float(r["policy_limit"])) for r in csv.DictReader(open(lf, encoding="utf-8"))]
    return T, L


if __name__ == "__main__":
    T, L = read(*sys.argv[1:3]); th = float(sys.argv[3]) if len(sys.argv) > 3 else 20
    tot = accumulate(L, T)
    print(f"Above {th:g} million if one event hits every treaty:")
    for (n, c), v in sorted(tot.items(), key=lambda x: -x[1]):
        if v > th: print(f"  {v:6.1f}  {n} ({c})")
    print("Same company? To confirm, because together they pass the threshold:")
    for g, c, v in to_confirm(tot, th): print(f"  {v:6.1f}  {'  /  '.join(g)} ({c})")
    print("Wrong unit? To ask the cedent:")
    for l in unit_doubts(L, T): print(f"  {l['treaty']}  {l['insured']}  {l['policy_limit']:g}")
