"""grafici.py – slike za dopunu rada."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def ucitaj(exp):
    runs = []
    with open(f"rezultati/{exp}.jsonl") as f:
        for l in f:
            if l.strip():
                runs.append(json.loads(l))
    return runs


# ── Slika 7: konvergencija po broju evaluacija za razlicite pop_size ─────────
runs_a = ucitaj("a")
fig, ax = plt.subplots(figsize=(9, 4.5))
boje = {5: "crimson", 30: "royalblue", 100: "forestgreen"}
for r in runs_a:
    s = r["spec"]
    if (s["inst_ime"] == "I50" and s["seed"] == 0
            and s["pop"] in boje and "hist_best" in r):
        pop, gen = s["pop"], s["gen"]
        evals = [(g + 1) * pop for g in range(gen)]
        ax.plot(evals, r["hist_best"], color=boje[pop], linewidth=1.4,
                label=f"pop = {pop}, gen = {gen}")
ax.set_xlabel("Broj evaluacija funkcije cilja")
ax.set_ylabel("Najbolji makespan")
ax.set_title("Konvergencija GA pri istom budžetu evaluacija (50P/10M)")
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("rezultati/slika7_popsize.png", dpi=150)
plt.close()
print("→ slika7_popsize.png")

# ── Slika 8: skaliranje – vreme i odstupanje od donje granice ────────────────
runs_f = ucitaj("f")
LB = {20: 1851, 30: 2549, 50: 4687, 75: 6455, 100: 8069}
import statistics as st
from collections import defaultdict
g = defaultdict(list)
for r in runs_f:
    n = int(r["spec"]["inst_ime"][1:])
    g[(n, r["spec"]["vrsta"])].append(r)

ns = sorted(LB)
t_mean = [st.mean([x["vreme"] for x in g[(n, "ga")]]) for n in ns]
gap_ga = [(st.mean([x["makespan"] for x in g[(n, "ga")]]) - LB[n]) / LB[n] * 100
          for n in ns]
gap_rs = [(st.mean([x["makespan"] for x in g[(n, "rs")]]) - LB[n]) / LB[n] * 100
          for n in ns]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
ax1.plot(ns, t_mean, "o-", color="royalblue", linewidth=1.6)
ax1.set_xlabel("Broj poslova (10 mašina)")
ax1.set_ylabel("Prosečno vreme izvršavanja (s)")
ax1.set_title("Vreme izvršavanja GA\n(budžet 30 000 evaluacija)")
ax1.grid(True, alpha=0.3)

ax2.plot(ns, gap_ga, "o-", color="royalblue", linewidth=1.6, label="GA")
ax2.plot(ns, gap_rs, "s--", color="crimson", linewidth=1.4,
         label="Nasumična pretraga")
ax2.set_xlabel("Broj poslova (10 mašina)")
ax2.set_ylabel("Odstupanje od donje granice (%)")
ax2.set_title("Kvalitet rešenja u odnosu na\ndonju granicu (bottleneck mašina)")
ax2.legend()
ax2.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("rezultati/slika8_skaliranje.png", dpi=150)
plt.close()
print("→ slika8_skaliranje.png")
