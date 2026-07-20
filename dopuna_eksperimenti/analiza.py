"""analiza.py – sažeci svih eksperimenata iz JSONL zapisa."""
import json
import statistics as st
import sys
from collections import defaultdict


def ucitaj(exp):
    runs = []
    with open(f"rezultati/{exp}.jsonl") as f:
        for l in f:
            if l.strip():
                runs.append(json.loads(l))
    return runs


def grupisi(runs, kljuc_fn):
    g = defaultdict(list)
    for r in runs:
        g[kljuc_fn(r)].append(r)
    return g


def stat(vals):
    return (f"best={min(vals):>6}  mean={st.mean(vals):>9.1f}  "
            f"std={st.stdev(vals) if len(vals) > 1 else 0:>7.1f}  "
            f"worst={max(vals):>6}")


if __name__ == "__main__":
    exp = sys.argv[1]
    runs = ucitaj(exp)

    if exp == "a":
        g = grupisi(runs, lambda r: (r["spec"]["inst_ime"], r["spec"]["pop"]))
        for (ime, pop), rs in sorted(g.items()):
            vals = [r["makespan"] for r in rs]
            t = st.mean([r["vreme"] for r in rs])
            print(f"{ime} pop={pop:>3} gen={rs[0]['spec']['gen']:>5}  "
                  f"{stat(vals)}  t={t:.2f}s")
    elif exp in ("b", "b2"):
        g = grupisi(runs, lambda r: (r["spec"]["pc"], r["spec"]["pm"]))
        for (pc, pm), rs in sorted(g.items()):
            vals = [r["makespan"] for r in rs]
            print(f"pc={pc:.2f} pm={pm:.2f}  {stat(vals)}")
    elif exp in ("c", "c2"):
        g = grupisi(runs, lambda r: (r["spec"]["ts"], r["spec"]["ne"]))
        for (ts, ne), rs in sorted(g.items()):
            vals = [r["makespan"] for r in rs]
            print(f"t_size={ts} n_elite={ne}  {stat(vals)}")
    elif exp == "d":
        g = grupisi(runs, lambda r: (r["spec"]["inst_ime"],
                                     r["spec"]["ukrstanje"],
                                     r["spec"]["mutacija"]))
        for (ime, u, m), rs in sorted(g.items()):
            vals = [r["makespan"] for r in rs]
            print(f"{ime} {u:>3}+{m:<9}  {stat(vals)}")
    elif exp == "e":
        OPT = {"ft06": 55, "la01": 666, "la02": 655, "la06": 926,
               "ft10": 930}
        g = grupisi(runs, lambda r: r["spec"]["inst_ime"])
        for ime, rs in sorted(g.items()):
            ga = [r for r in rs if r["spec"]["vrsta"] == "ga"]
            isc = [r for r in rs if r["spec"]["vrsta"] == "iscrpno"]
            if ga:
                vals = [r["makespan"] for r in ga]
                opt = OPT[ime]
                t = st.mean([r["vreme"] for r in ga])
                print(f"{ime}: opt={opt}  best={min(vals)} "
                      f"({(min(vals)-opt)/opt*100:+.1f}%)  "
                      f"mean={st.mean(vals):.1f} "
                      f"({(st.mean(vals)-opt)/opt*100:+.1f}%)  "
                      f"std={st.stdev(vals):.1f}  t={t:.2f}s")
            if isc:
                print(f"{ime}: ISCRPNO (720 perm) best kodiranja = "
                      f"{isc[0]['makespan']}")
    elif exp == "f":
        g = grupisi(runs, lambda r: (int(r["spec"]["inst_ime"][1:]),
                                     r["spec"]["vrsta"]))
        for (n, v), rs in sorted(g.items()):
            vals = [r["makespan"] for r in rs]
            t = st.mean([r.get("vreme", 0) for r in rs])
            print(f"n={n:>3} {v}  {stat(vals)}  t={t:.2f}s")
