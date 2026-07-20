"""
run_all.py – Pokreće sve eksperimente i čuva rezultate u folder OUT

Struktura eksperimenata (Tabela 1):
  Exp 1:  6P / 4M  – BF brz (~0.01s)
  Exp 2:  8P / 4M  – BF prihvatljiv (~0.6s)
  Exp 3:  9P / 4M  – BF spor ali izvodljiv (~6s)
  Exp 4: 10P / 4M  – BF spor ali izvodljiv (~60s)
  Exp 5: 12P / 4M  – Greška memorije (479M permutacija)

Pokretanje:
    python run_all.py
"""

import math
import os
import time

import matplotlib.pyplot as plt

from instance import generisi_instancu
from ga import GA, brute_force, nacrtaj_slika4, nacrtaj_slika5
from scheduling import Scheduling

# ── Folder za rezultate ───────────────────────────────────────────────────────
OUT = "rezultati_final"
os.makedirs(OUT, exist_ok=True)
print(f"Rezultati se čuvaju u: {OUT}/\n")

# ── Definicija eksperimenata ──────────────────────────────────────────────────
EKSPERIMENTI = [
    {
        "instanca": generisi_instancu(6,  4, seed=22),
        "pop_size": 5, "num_gen":  1000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 42,
    },
    {
        "instanca": generisi_instancu(8,  4, seed=12),
        "pop_size": 5, "num_gen":  1000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 7,
    },
    {
        "instanca": generisi_instancu(9,  4, seed=18),
        "pop_size": 5, "num_gen":  1000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 21,
    },
    {
        "instanca": generisi_instancu(10, 4, seed=9),
        "pop_size": 5, "num_gen":  1000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 21,
    },
    {
        "instanca": generisi_instancu(12, 4, seed=26),
        "pop_size": 5, "num_gen": 10000, "pc": 0.85, "pm": 0.12,
        "n_elite": 1, "t_size": 2, "seed": 21,
    },
]

# BF se pokreće za sve eksperimente osim 12P (greška memorije)
BF_MEMORY_LIMIT = 11   # >= ovo → greška memorije


# ── Pomoćne funkcije ──────────────────────────────────────────────────────────

def nacrtaj_tabela2(hist_best, br_exp, naslov, put):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(hist_best, color="green", linewidth=1.5)
    ax.set_title(naslov)
    ax.set_xlabel("Iteracija")
    ax.set_ylabel("Vrednost fitnessa")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(put, dpi=150)
    plt.close()
    print(f"  → {put}")


def nacrtaj_poredjenje(svi_rez, put):
    fig, ax = plt.subplots(figsize=(11, 5))
    boje = ["royalblue", "darkorange", "forestgreen", "crimson", "purple"]
    for r in svi_rez:
        ax.plot(r["hist_best"], color=boje[r["br_exp"] - 1], linewidth=1.5,
                label=f"Exp {r['br_exp']} ({r['br_p']}P/{r['br_m']}M)")
    ax.set_title("Poređenje konvergencije svih eksperimenata")
    ax.set_xlabel("Generacija")
    ax.set_ylabel("Makespan")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(put, dpi=150)
    plt.close()
    print(f"  → {put}")


# ── Eksperimenti ──────────────────────────────────────────────────────────────
print("=" * 68)
print("  TABELA 1 + TABELA 2 – eksperimentalni rezultati")
print("=" * 68)

svi_rez = []

for idx, params in enumerate(EKSPERIMENTI, start=1):
    instanca = params["instanca"]
    kw       = {k: v for k, v in params.items() if k != "instanca"}
    br_p     = instanca["br_poslova"]
    br_m     = instanca["br_masina"]
    n_perm   = math.factorial(br_p)

    print(f"\nEksperiment {idx}: {br_p}P / {br_m}M  |  "
          f"pop={kw['pop_size']}, gen={kw['num_gen']}")

    # GA
    ga   = GA(instanca=instanca, **kw)
    t0   = time.perf_counter()
    rez  = ga.pokreni()
    t_ga = time.perf_counter() - t0
    print(f"  [GA]  f.c. = {rez['makespan']}  |  t = {t_ga:.4f}s")

    # Brute-force
    if br_p >= BF_MEMORY_LIMIT:
        # Previše permutacija – greška memorije
        bf_f, t_bf   = None, None
        bf_fc_str    = "Greška memorije"
        bf_t_str     = "/"
        razlika_str  = "/"
        print(f"  [BF]  Greška memorije – {n_perm:,} permutacija ne staje u RAM")
    else:
        t0_bf = time.perf_counter()
        _, bf_f = brute_force(instanca)
        t_bf   = time.perf_counter() - t0_bf
        bf_fc_str   = str(bf_f)
        bf_t_str    = f"{t_bf:.4f}"
        razlika     = rez["makespan"] - bf_f
        razlika_str = "OPTIMALNO" if razlika == 0 else f"+{razlika}"
        print(f"  [BF]  f.c. = {bf_f}  |  t = {t_bf:.4f}s  |  {razlika_str}")

    rez.update({
        "br_exp": idx, "br_p": br_p, "br_m": br_m,
        "pop_size": kw["pop_size"], "num_gen": kw["num_gen"],
        "t_ga": t_ga, "bf_f": bf_f, "t_bf": t_bf,
        "bf_fc_str": bf_fc_str, "bf_t_str": bf_t_str,
        "n_perm": n_perm,
    })
    svi_rez.append(rez)

    nacrtaj_tabela2(rez["hist_best"], idx, f"Eksperiment {idx}",
                    os.path.join(OUT, f"tabela2_exp{idx}.png"))

# ── Tabela 1 ispis ────────────────────────────────────────────────────────────
sep = "─" * 105
header = (f"\n  {'Eks':>3}  {'Mašine':>6}  {'Poslova':>7}  {'Jed,Gen':>10}  "
          f"{'GA f.c.':>8}  {'GA t(s)':>8}  "
          f"{'BF perm.':>14}  {'BF f.c.':>16}  {'BF t(s)':>12}")
rows = []
for r in svi_rez:
    rows.append(
        f"  {r['br_exp']:>3}  {r['br_m']:>6}  {r['br_p']:>7}  "
        f"{r['pop_size']:>3},{r['num_gen']:>6}  "
        f"{r['makespan']:>8}  {r['t_ga']:>8.4f}  "
        f"{r['n_perm']:>14,}  {r['bf_fc_str']:>16}  {r['bf_t_str']:>12}"
    )

tabela_txt = "\nTabela 1. Rezultati testiranja GA i algoritma grube sile\n"
tabela_txt += sep + "\n" + header + "\n" + sep + "\n"
tabela_txt += "\n".join(rows) + "\n" + sep + "\n"
tabela_txt += "\n* Greška memorije: list(permutations(range(12))) zahteva ~50 GB RAM\n"

print("\n" + tabela_txt)
with open(os.path.join(OUT, "tabela1.txt"), "w", encoding="utf-8") as f:
    f.write(tabela_txt)
print(f"  → {OUT}/tabela1.txt")

nacrtaj_poredjenje(svi_rez, os.path.join(OUT, "poredjenje_eksperimenata.png"))

# ── Pokazni primer ────────────────────────────────────────────────────────────
print(f"\n{'=' * 68}")
print("  POKAZNI PRIMER – 50 poslova / 10 mašina")
print("  pop=5, gen=500, n_elite=1, t_size=2, pm=10%")
print("=" * 68)

inst_pokaz = generisi_instancu(50, 10, seed=23)
ga_pokaz   = GA(instanca=inst_pokaz, pop_size=5, num_gen=500,
                pc=0.85, pm=0.10, n_elite=1, t_size=2, seed=7)
t0 = time.perf_counter()
rez_pokaz  = ga_pokaz.pokreni()
t_pokaz    = time.perf_counter() - t0

print(f"\n  Makespan = {rez_pokaz['makespan']}  |  Vreme: {t_pokaz:.4f}s")
print(f"  Poboljšanje: {rez_pokaz['hist_best'][0]} → {rez_pokaz['makespan']} "
      f"({(rez_pokaz['hist_best'][0]-rez_pokaz['makespan'])/rez_pokaz['hist_best'][0]*100:.1f}%)\n")

nacrtaj_slika4(rez_pokaz["hist_best"], putanja=os.path.join(OUT, "slika4_min.png"))
nacrtaj_slika5(rez_pokaz["hist_avg"],  putanja=os.path.join(OUT, "slika5_avg.png"))

sch = Scheduling(inst_pokaz)
sch.decode(rez_pokaz["najbolja_jedinka"])
sch.gantt(
    naslov=f"Najbonja jedinka (rešenje) – makespan = {rez_pokaz['makespan']}",
    putanja=os.path.join(OUT, "slika6_gantt.png"),
)

# ── Sažetak ───────────────────────────────────────────────────────────────────
print(f"\n{'=' * 68}")
print(f"  Generisano u '{OUT}/':")
for f in sorted(os.listdir(OUT)):
    size = os.path.getsize(os.path.join(OUT, f))
    print(f"    {f:<40} ({size/1024:.0f} KB)")
print("=" * 68)
