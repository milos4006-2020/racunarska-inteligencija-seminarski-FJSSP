"""common.py – zajednička infrastruktura za eksperimente dopune rada.

Koristi ORIGINALNI kod (ga.py, scheduling.py, instance.py) bez izmena.
Dodaje: alternativne operatore (PMX, inverzija, umetanje), čitanje
JSPLIB benchmark instanci, random search baseline.
"""
import json
import random
import time

from ga import GA
from scheduling import Scheduling
from instance import generisi_instancu


# ── JSPLIB parser ────────────────────────────────────────────────────────────
def ucitaj_jsplib(putanja: str) -> dict:
    """Čita standardnu JSSP instancu (JSPLIB format) u format rečnika
    koji koristi originalni kod. Transportna vremena su 0 (standardni JSSP)."""
    with open(putanja) as f:
        linije = [l.split() for l in f if l.strip() and not l.startswith("#")]
    n, m = int(linije[0][0]), int(linije[0][1])
    processing_time = [[0] * n for _ in range(m)]
    masine_posla = []
    for j in range(n):
        toks = list(map(int, linije[1 + j]))
        redosled = []
        for k in range(m):
            masina, traj = toks[2 * k], toks[2 * k + 1]
            redosled.append(masina)
            processing_time[masina][j] = traj
        masine_posla.append(redosled)
    transport = [[0] * m for _ in range(m)]
    return {"br_poslova": n, "br_masina": m,
            "processing_time": processing_time,
            "transport": transport, "masine_posla": masine_posla}


# ── GA sa izmenljivim operatorima (nasleđuje originalnu klasu) ───────────────
class GAVarijanta(GA):
    """Ista logika kao originalni GA, samo sa izborom operatora
    ukrštanja (ox|pmx) i mutacije (swap|insert|inverzija)."""

    def __init__(self, *args, ukrstanje: str = "ox",
                 mutacija: str = "swap", **kwargs):
        super().__init__(*args, **kwargs)
        self.vrsta_ukrstanja = ukrstanje
        self.vrsta_mutacije = mutacija

    # PMX – Partially Mapped Crossover
    def _pmx(self, p1, p2):
        n = len(p1)
        t1, t2 = sorted(random.sample(range(n), 2))

        def _build(a, b):
            dete = [-1] * n
            dete[t1:t2] = a[t1:t2]
            for i in range(t1, t2):
                g = b[i]
                if g in dete[t1:t2]:
                    continue
                poz = i
                while t1 <= poz < t2:
                    poz = b.index(a[poz])
                dete[poz] = g
            for i in range(n):
                if dete[i] == -1:
                    dete[i] = b[i]
            return dete

        return _build(p1, p2), _build(p2, p1)

    def _ox_dispatch(self, p1, p2):
        if self.vrsta_ukrstanja == "pmx":
            return self._pmx(p1, p2)
        return GA._ox(self, p1, p2)

    _ox = _ox_dispatch  # originalna petlja poziva self._ox

    def _mutacija(self, h):
        if random.random() < self.pm:
            if self.vrsta_mutacije == "insert":
                i, j = random.sample(range(len(h)), 2)
                g = h.pop(i)
                h.insert(j, g)
            elif self.vrsta_mutacije == "inverzija":
                i, j = sorted(random.sample(range(len(h)), 2))
                h[i:j + 1] = reversed(h[i:j + 1])
            else:  # swap – originalni operator
                i, j = random.sample(range(len(h)), 2)
                h[i], h[j] = h[j], h[i]
        return h


# ── Random search baseline ───────────────────────────────────────────────────
def random_search(instanca: dict, broj_evaluacija: int, seed: int = 0):
    rng = random.Random(seed)
    n = instanca["br_poslova"]
    best = float("inf")
    for _ in range(broj_evaluacija):
        p = list(range(n))
        rng.shuffle(p)
        s = Scheduling(instanca)
        s.decode(p)
        if s.makespan < best:
            best = s.makespan
    return best


# ── Pokretanje jednog GA run-a ───────────────────────────────────────────────
def jedan_run(instanca, pop_size, num_gen, pc, pm, n_elite, t_size, seed,
              ukrstanje="ox", mutacija="swap", vrati_hist=False):
    ga = GAVarijanta(instanca=instanca, pop_size=pop_size, num_gen=num_gen,
                     pc=pc, pm=pm, n_elite=n_elite, t_size=t_size, seed=seed,
                     ukrstanje=ukrstanje, mutacija=mutacija)
    t0 = time.perf_counter()
    rez = ga.pokreni()
    t = time.perf_counter() - t0
    out = {"makespan": rez["makespan"], "vreme": t}
    if vrati_hist:
        out["hist_best"] = rez["hist_best"]
    return out


def sacuvaj(putanja, obj):
    with open(putanja, "w") as f:
        json.dump(obj, f, indent=1)
    print(f"  → {putanja}")
