# Exposure clash check

A reinsurer covers the same company through several treaties without always seeing it: every cedent writes the name in its own way. This script adds up what one company could cost over the whole book if one event hits every treaty at once, and lists what a person has to confirm.

    python check.py treaties_example.csv lines_example.csv 20

    Same company? To confirm, because together they pass the threshold:
        26.0  EXAMPLE CHEMCALS  /  EXAMPLE CHEMICALS (US)
    Wrong unit? To ask the cedent:
      CAS-03  Demo Rail Ltd  0.05

What it does:
1. cost of a line = share x min(max(policy limit - attachment, 0), layer limit);
2. adds the lines by cleaned name (legal form, accents, punctuation) and country;
3. proposes close spellings only when together they pass the threshold. It never merges them alone, and Fund II is never Fund III;
4. flags policy limits more than 100 times below the attachment point, often a wrong unit.

## Trial

200 **invented** books of 25 treaties and 2,500 lines, on 2,562 real company names (GLEIF open data). 60 % of the names are rewritten: capitals, legal form, one letter lost, name cut at 22 characters. Threshold 20 million, about 16 companies above it per book.

| Method | Companies above the threshold found |
|---|---|
| Sum by name as written | 42.1 % |
| Cleaned name | 67.9 % |
| Cleaned name + groups confirmed by a person | 92.5 % |

There are about 4 groups to confirm per book, and 98.1 % of them are right. 96.2 % of the limits written in the wrong unit are flagged, with no false alarm in these books.

## Limits

- The books, the layers and the spelling mistakes are invented. Real bordereaux are messier: subsidiaries, trade names, currencies.
- Subsidiaries of one group are not linked. GLEIF publishes parent links: that would be the next step.
- "One event hits every treaty for the full limit" is the worst case, not a probability.

`python trial.py` gives the figures again, `pytest` runs the 4 tests. Needs `rapidfuzz`. `fetch_names.py` downloads the names again.
