"""runner.py – resumable izvršavanje svih eksperimenata.

Pokretanje:  python3 runner.py <exp> <max_sekundi>
Svaki završen run se odmah upisuje u rezultati/<exp>.jsonl;
ponovno pokretanje preskače završene run-ove.
"""
import json
import os
import sys
import time
from itertools import permutations
from multiprocessing import Pool

from common import (generisi_instancu, ucitaj_jsplib, jedan_run,
                    random_search)
from scheduling import Scheduling

SEEDS10 = list(range(10))
SEEDS5 = list(range(5))

I12 = generisi_instancu(12, 4, seed=26)
I50 = generisi_instancu(50, 10, seed=23)


def taskovi(exp):
    """Vraća listu (kljuc, spec) za dati eksperiment."""
    t = []
    if exp == "a":
        for ime, inst, budzet in [("I12", I12, 30000), ("I50", I50, 15000)]:
            for pop in [5, 10, 20, 30, 50, 100]:
                gen = budzet // pop
                for s in SEEDS10:
                    t.append((f"a|{ime}|{pop}|{s}",
                              dict(vrsta="ga", inst_ime=ime, pop=pop, gen=gen,
                                   pc=0.85, pm=0.12, ne=1, ts=2, seed=s,
                                   hist=(s == 0))))
    elif exp == "b2":
        for pc in [0.6, 0.7, 0.85, 0.95]:
            for pm in [0.05, 0.12, 0.2, 0.4]:
                for s in SEEDS10:
                    t.append((f"b2|{pc}|{pm}|{s}",
                              dict(vrsta="ga", inst_ime="I50", pop=30,
                                   gen=500, pc=pc, pm=pm, ne=1, ts=2,
                                   seed=s)))
    elif exp == "c2":
        for ts in [2, 3, 5, 8]:
            for ne in [0, 1, 3]:
                for s in SEEDS10:
                    t.append((f"c2|{ts}|{ne}|{s}",
                              dict(vrsta="ga", inst_ime="I50", pop=30,
                                   gen=500, pc=0.85, pm=0.12, ne=ne, ts=ts,
                                   seed=s)))
    elif exp == "d":
        for ime, gen in [("I12", 1000), ("I50", 500)]:
            for u in ["ox", "pmx"]:
                for m in ["swap", "insert", "inverzija"]:
                    for s in SEEDS10:
                        t.append((f"d|{ime}|{u}|{m}|{s}",
                                  dict(vrsta="ga", inst_ime=ime, pop=30,
                                       gen=gen, pc=0.85, pm=0.12, ne=1, ts=2,
                                       seed=s, ukrstanje=u, mutacija=m)))
    elif exp == "e":
        for ime, gen in [("ft06", 1000), ("la01", 1000), ("la02", 1000),
                         ("la06", 1000), ("ft10", 2000)]:
            for s in SEEDS10:
                t.append((f"e|{ime}|{s}",
                          dict(vrsta="ga", inst_ime=ime, pop=30, gen=gen,
                               pc=0.85, pm=0.12, ne=1, ts=2, seed=s)))
        t.append(("e|ft06|iscrpno", dict(vrsta="iscrpno", inst_ime="ft06")))
    elif exp == "f":
        for n in [20, 30, 50, 75, 100]:
            for s in SEEDS5:
                t.append((f"f|ga|{n}|{s}",
                          dict(vrsta="ga", inst_ime=f"N{n}", pop=30, gen=1000,
                               pc=0.85, pm=0.12, ne=1, ts=2, seed=s)))
                t.append((f"f|rs|{n}|{s}",
                          dict(vrsta="rs", inst_ime=f"N{n}", budzet=30000,
                               seed=s)))
    return t


def instanca_za(ime):
    if ime == "I12":
        return I12
    if ime == "I50":
        return I50
    if ime.startswith("N"):
        n = int(ime[1:])
        return generisi_instancu(n, 10, seed=100 + n)
    return ucitaj_jsplib(f"benchmarks/{ime}.txt")


def _izvrsi(par):
    kljuc, spec = par
    inst = instanca_za(spec["inst_ime"])
    if spec["vrsta"] == "rs":
        t0 = time.perf_counter()
        best = random_search(inst, spec["budzet"], seed=spec["seed"])
        return kljuc, {"makespan": best,
                       "vreme": time.perf_counter() - t0}
    if spec["vrsta"] == "iscrpno":
        best = float("inf")
        for p in permutations(range(inst["br_poslova"])):
            s = Scheduling(inst)
            s.decode(list(p))
            best = min(best, s.makespan)
        return kljuc, {"makespan": best}
    r = jedan_run(inst, spec["pop"], spec["gen"], spec["pc"], spec["pm"],
                  spec["ne"], spec["ts"], spec["seed"],
                  ukrstanje=spec.get("ukrstanje", "ox"),
                  mutacija=spec.get("mutacija", "swap"),
                  vrati_hist=spec.get("hist", False))
    return kljuc, r


if __name__ == "__main__":
    exp = sys.argv[1]
    max_s = float(sys.argv[2]) if len(sys.argv) > 2 else 35
    put = f"rezultati/{exp}.jsonl"
    os.makedirs("rezultati", exist_ok=True)

    done = set()
    if os.path.exists(put):
        with open(put) as f:
            for l in f:
                if l.strip():
                    done.add(json.loads(l)["kljuc"])

    preostali = [(k, s) for k, s in taskovi(exp) if k not in done]
    print(f"exp {exp}: {len(done)} done, {len(preostali)} preostalo")
    if not preostali:
        print("GOTOVO")
        sys.exit(0)

    t_start = time.time()
    f_out = open(put, "a")
    with Pool(4) as pool:
        u_toku = []
        idx = 0
        zavrseno = 0
        while idx < len(preostali) or u_toku:
            while (len(u_toku) < 4 and idx < len(preostali)
                   and time.time() - t_start < max_s):
                u_toku.append(pool.apply_async(_izvrsi, (preostali[idx],)))
                idx += 1
            if not u_toku:
                break
            res = u_toku.pop(0).get()
            kljuc, r = res
            spec = dict(taskovi(exp))[kljuc]
            zapis = {"kljuc": kljuc, "spec": {k: v for k, v in spec.items()},
                     **r}
            f_out.write(json.dumps(zapis) + "\n")
            f_out.flush()
            zavrseno += 1
    f_out.close()
    ostalo = len(preostali) - zavrseno
    print(f"urađeno {zavrseno}, ostalo {ostalo}")
    print("GOTOVO" if ostalo == 0 else "NASTAVI")
