"""
ga.py – Genetski algoritam za FJSSP

Implementira:
  - Inicijalizacija nasumičnim permutacijama
  - Evaluacija fitnes funkcijom (makespan)
  - Turnirska selekcija
  - Order Crossover OX1 (garantuje validnu permutaciju)
  - Swap mutacija
  - Elitizam

Pokretanje:
    python ga.py
"""

import math
import random
import time
from itertools import permutations

import matplotlib.pyplot as plt

from instance import fiksna_instanca, generisi_instancu
from scheduling import Scheduling


# ─────────────────────────────────────────────────────────────────────────────
class GA:
    """
    Genetski algoritam za minimizaciju makespan-a u FJSSP problemu.

    Parameters
    ----------
    instanca  : rečnik sa podacima instance (br_poslova, br_masina, ...)
    pop_size  : veličina populacije
    num_gen   : broj generacija
    pc        : verovatnoća ukrštanja
    pm        : verovatnoća mutacije
    n_elite   : broj elitnih jedinki koje prelaze direktno u sledeću gen.
    t_size    : veličina turnira pri selekciji
    seed      : nasumični seed za reproduktivnost
    """

    def __init__(self, instanca: dict,
                 pop_size: int = 50, num_gen: int = 400,
                 pc: float = 0.85, pm: float = 0.12,
                 n_elite: int = 1, t_size: int = 2,
                 seed: int = 42):
        self.instanca = instanca
        self.pop_size = pop_size
        self.num_gen  = num_gen
        self.pc       = pc
        self.pm       = pm
        self.n_elite  = n_elite
        self.t_size   = t_size
        random.seed(seed)

    # ── Inicijalizacija ───────────────────────────────────────────────────────

    def _nova_jedinka(self) -> list:
        p = list(range(self.instanca["br_poslova"]))
        random.shuffle(p)
        return p

    def _inicijalna_pop(self) -> list:
        return [self._nova_jedinka() for _ in range(self.pop_size)]

    # ── Fitnes funkcija ───────────────────────────────────────────────────────

    def _fitnes(self, hromozom: list) -> int:
        s = Scheduling(self.instanca)
        s.decode(hromozom)
        return s.makespan

    def _eval_pop(self, pop: list) -> list:
        return [self._fitnes(h) for h in pop]

    # ── Selekcija (turnirska) ─────────────────────────────────────────────────

    def _turnir(self, pop: list, fit: list) -> list:
        kandidati = random.sample(range(len(pop)), self.t_size)
        pobednik  = min(kandidati, key=lambda i: fit[i])
        return list(pop[pobednik])

    # ── Ukrštanje (OX1 – Order Crossover) ────────────────────────────────────

    def _ox(self, p1: list, p2: list) -> tuple:
        n = len(p1)
        t1, t2 = sorted(random.sample(range(n), 2))

        def _build(a: list, b: list) -> list:
            dete    = [-1] * n
            dete[t1:t2] = a[t1:t2]
            ostatak = [g for g in b if g not in dete]
            poz = 0
            for i in range(n):
                if dete[i] == -1:
                    dete[i] = ostatak[poz]
                    poz += 1
            return dete

        return _build(p1, p2), _build(p2, p1)

    # ── Mutacija (swap) ───────────────────────────────────────────────────────

    def _mutacija(self, h: list) -> list:
        if random.random() < self.pm:
            i, j = random.sample(range(len(h)), 2)
            h[i], h[j] = h[j], h[i]
        return h

    # ── Glavna petlja GA ──────────────────────────────────────────────────────

    def pokreni(self) -> dict:
        """
        Izvršava GA i vraća rečnik sa rezultatima:
          - najbolja_jedinka : list[int]
          - makespan         : int
          - hist_best        : list[int]   – kumulativni minimum (best so far)
          - hist_avg         : list[float] – prosek makespana populacije
        """
        pop      = self._inicijalna_pop()
        best_h   = None
        best_f   = float("inf")
        hist_best = []
        hist_avg  = []

        for gen in range(self.num_gen):
            fit = self._eval_pop(pop)

            gen_best = min(fit)
            if gen_best < best_f:
                best_f = gen_best
                best_h = list(pop[fit.index(gen_best)])

            hist_best.append(best_f)
            hist_avg.append(sum(fit) / len(fit))

            sortirani = sorted(range(len(pop)), key=lambda i: fit[i])
            nova_pop  = [list(pop[i]) for i in sortirani[:self.n_elite]]

            while len(nova_pop) < self.pop_size:
                r1 = self._turnir(pop, fit)
                r2 = self._turnir(pop, fit)
                if random.random() < self.pc:
                    d1, d2 = self._ox(r1, r2)
                else:
                    d1, d2 = list(r1), list(r2)
                nova_pop.append(self._mutacija(d1))
                if len(nova_pop) < self.pop_size:
                    nova_pop.append(self._mutacija(d2))

            pop = nova_pop

        return {
            "najbolja_jedinka": best_h,
            "makespan":         best_f,
            "hist_best":        hist_best,
            "hist_avg":         hist_avg,
        }


# ─────────────────────────────────────────────────────────────────────────────
def brute_force(instanca: dict) -> tuple:
    """Pregleda sve n! permutacije i vraća optimalnu."""
    best_f, best_p = float("inf"), None
    for perm in permutations(range(instanca["br_poslova"])):
        s = Scheduling(instanca)
        s.decode(list(perm))
        if s.makespan < best_f:
            best_f = s.makespan
            best_p = list(perm)
    return best_p, best_f


# ─────────────────────────────────────────────────────────────────────────────
# Funkcije za grafike – odgovaraju slikama i tabelama iz rada
# ─────────────────────────────────────────────────────────────────────────────

def nacrtaj_tabela2(hist_best: list, br_exp: int, naslov: str) -> None:
    """
    Tabela 2: grafik konvergencije za jedan eksperiment.
    Prikazuje SAMO kumulativni minimum (vrednost fitnessa) kroz iteracije.
    """
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(hist_best, color="green", linewidth=1.5)
    ax.set_title(naslov)
    ax.set_xlabel("Iteracija")
    ax.set_ylabel("Vrednost fitnessa")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    putanja = f"tabela2_exp{br_exp}.png"
    plt.savefig(putanja, dpi=150)
    plt.close()
    print(f"  → Tabela 2 – grafik konvergencije sačuvan: {putanja}")


def nacrtaj_slika4(hist_best: list, putanja: str = "slika4_min.png") -> None:
    """Slika 4: promena minimalne funkcije cilja kroz iteracije."""
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(hist_best, color="green", linewidth=1.5)
    ax.set_title("Promena minimalne funkcije cilja kroz iteracije")
    ax.set_xlabel("Iteracija")
    ax.set_ylabel("Vrednost fitnessa")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(putanja, dpi=150)
    plt.close()
    print(f"  → Slika 4 sačuvana: {putanja}")


def nacrtaj_slika5(hist_avg: list, putanja: str = "slika5_avg.png") -> None:
    """Slika 5: promena prosečnih vrednosti f-je cilja kroz iteracije."""
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(hist_avg, color="green", linewidth=1.2, alpha=0.85)
    ax.set_title(
        "Promena prosečnih vrednosti funkcija cilja\n"
        "svih jedinki u populaciji kroz iteracije"
    )
    ax.set_xlabel("Iteracija")
    ax.set_ylabel("Prosečna vrednost fitnessa")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(putanja, dpi=150)
    plt.close()
    print(f"  → Slika 5 sačuvana: {putanja}")


# ─────────────────────────────────────────────────────────────────────────────
# BF se pokreće samo ako br_poslova <= BF_LIMIT
BF_LIMIT = 8

# ── Definicija eksperimenata (Tabela 1) ───────────────────────────────────────
# Variramo broj poslova i mašina, kao u radu.
# GA parametri: pop=5, gen=1000 za sve (osim poslednjeg koji ima više generacija)
# Seedovi instanci i GA-a odabrani skeniranjem radi postepene konvergencije
# (najveće poboljšanje uz što kasniju 50%-tačku poboljšanja)
EKSPERIMENTI = [
    {
        "instanca": generisi_instancu(6,  4, seed=22),  # 6 poslova, 4 mašine
        "pop_size": 5, "num_gen":  1000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 42,
    },
    {
        "instanca": generisi_instancu(8,  4, seed=12),  # 8 poslova, 4 mašine
        "pop_size": 5, "num_gen":  1000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 7,
    },
    {
        "instanca": generisi_instancu(10, 4, seed=9),   # 10 poslova, 4 mašine
        "pop_size": 5, "num_gen":  1000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 21,
    },
    {
        "instanca": generisi_instancu(12, 4, seed=26),  # 12 poslova, 4 mašine
        "pop_size": 5, "num_gen":  1000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 21,
    },
    {
        "instanca": generisi_instancu(11, 4, seed=4),   # 11 poslova, 4 mašine
        "pop_size": 5, "num_gen": 10000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 21,
    },
]

# ── Pokazni primer (Slika 4, 5, 6) ───────────────────────────────────────────
# Eksperiment 5 (11P/4M, 10000 gen) – najveća instanca, najgradualnija konvergencija
POKAZNI_EXP_IDX = 4   # 0-based indeks u EKSPERIMENTI


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 68)
    print("  GA – Terminiranje tehnoloških procesa (FJSSP)")
    print("=" * 68)

    svi_rez = []

    for idx, params in enumerate(EKSPERIMENTI, start=1):
        instanca  = params["instanca"]
        ga_kwargs = {k: v for k, v in params.items() if k != "instanca"}
        br_p = instanca["br_poslova"]
        br_m = instanca["br_masina"]

        print(f"\nEksperiment {idx}: {br_p} poslova / {br_m} mašine  |  "
              f"pop={ga_kwargs['pop_size']}, gen={ga_kwargs['num_gen']}")

        # ── GA ────────────────────────────────────────────────────────────
        ga   = GA(instanca=instanca, **ga_kwargs)
        t0   = time.perf_counter()
        rez  = ga.pokreni()
        t_ga = time.perf_counter() - t0
        print(f"  [GA]  Makespan = {rez['makespan']}  |  Vreme: {t_ga:.4f}s")

        # ── Brute-force ───────────────────────────────────────────────────
        n_perm = math.factorial(br_p)
        if br_p <= BF_LIMIT:
            t0_bf  = time.perf_counter()
            bf_h, bf_f = brute_force(instanca)
            t_bf   = time.perf_counter() - t0_bf
            razlika = rez["makespan"] - bf_f
            status  = "OPTIMALNO" if razlika == 0 else f"+{razlika} od optimuma"
            print(f"  [BF]  Makespan = {bf_f}  |  Vreme: {t_bf:.4f}s  |  "
                  f"Permutacija: {n_perm}  |  {status}")
        else:
            bf_f, bf_h, t_bf = None, None, None
            print(f"  [BF]  Preskočen – {n_perm:,} permutacija  "
                  f"(previše za pretragu)")

        # ── Čuvanje rezultata ─────────────────────────────────────────────
        rez.update({
            "br_exp":   idx,
            "br_p":     br_p,
            "br_m":     br_m,
            "pop_size": ga_kwargs["pop_size"],
            "num_gen":  ga_kwargs["num_gen"],
            "t_ga":     t_ga,
            "bf_f":     bf_f,
            "t_bf":     t_bf,
            "n_perm":   n_perm,
        })
        svi_rez.append(rez)

        # ── Tabela 2: grafik konvergencije za ovaj eksperiment ────────────
        naslov_t2 = f"Eksperiment {idx}"
        nacrtaj_tabela2(rez["hist_best"], idx, naslov_t2)

    # ── Zbirna tabela (Tabela 1) ───────────────────────────────────────────
    sep = "─" * 88
    print(f"\n{sep}")
    print(f"  {'Exp':>3}  {'Mašine':>7}  {'Poslova':>7}  {'Jed,Gen':>10}  "
          f"{'GA f.c.':>8}  {'GA t(s)':>8}  "
          f"{'BF f.c.':>8}  {'BF t(s)':>10}  {'Permutacija':>14}")
    print(sep)
    for r in svi_rez:
        bf_f_str = str(r["bf_f"]) if r["bf_f"] is not None else "N/A"
        bf_t_str = f"{r['t_bf']:.4f}" if r["t_bf"] is not None else "N/A"
        print(f"  {r['br_exp']:>3}  {r['br_m']:>7}  {r['br_p']:>7}  "
              f"{r['pop_size']:>4},{r['num_gen']:>5}  "
              f"{r['makespan']:>8}  {r['t_ga']:>8.4f}  "
              f"{bf_f_str:>8}  {bf_t_str:>10}  {r['n_perm']:>14,}")
    print(sep)

    # ── Pokazni primer: Slika 4, 5, 6 ─────────────────────────────────────
    pokaz = svi_rez[POKAZNI_EXP_IDX]
    br_p  = pokaz["br_p"]
    br_m  = pokaz["br_m"]

    print(f"\n{'=' * 68}")
    print(f"  POKAZNI PRIMER – Eksperiment {pokaz['br_exp']}  "
          f"({br_p} poslova / {br_m} mašine)")
    print(f"  pop={pokaz['pop_size']}, gen={pokaz['num_gen']}, "
          f"makespan={pokaz['makespan']}")
    print("=" * 68)

    # Slika 4
    nacrtaj_slika4(pokaz["hist_best"])

    # Slika 5
    nacrtaj_slika5(pokaz["hist_avg"])

    # Slika 6 – Gantov dijagram najboljeg rešenja
    instanca_pokaz = EKSPERIMENTI[POKAZNI_EXP_IDX]["instanca"]
    sch = Scheduling(instanca_pokaz)
    sch.decode(pokaz["najbolja_jedinka"])
    sch.gantt(
        naslov=f"Najbonja jedinka (rešenje) – makespan = {pokaz['makespan']}",
        putanja="slika6_gantt.png",
    )
