"""
scheduling.py – Dekodiranje hromozoma i vizualizacija (Gantov dijagram)

Scheduling prima instancu kao rečnik, što omogućava rad sa
instancama različitih veličina bez izmene koda.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


class Item:
    """Čuva vremenski raspored jedne mašine ili jednog posla."""

    def __init__(self):
        self.start   = []
        self.end     = []
        self.partner = []
        self.last_ot = 0

    def dodaj(self, start: int, end: int, partner: int) -> None:
        self.start.append(start)
        self.end.append(end)
        self.partner.append(partner)
        self.last_ot = end


class Scheduling:
    """
    Dekodira permutaciju poslova (hromozom) u konkretan raspored
    za FJSSP instancu prosleđenu kao rečnik.
    """

    def __init__(self, instanca: dict):
        self.instanca = instanca
        br_p = instanca["br_poslova"]
        br_m = instanca["br_masina"]
        self.jobs     = [Item() for _ in range(br_p)]
        self.machines = [Item() for _ in range(br_m)]
        self.makespan = 0

    def decode(self, hromozom: list) -> None:
        """
        Gradi raspored na osnovu prioritetnog redosleda poslova.

        Parameters
        ----------
        hromozom : list[int]
            Permutacija poslova rangiranah po prioritetu obrade.
        """
        inst           = self.instanca
        masine_posla   = inst["masine_posla"]
        processing_time = inst["processing_time"]
        transport      = inst["transport"]

        max_op = max(len(ops) for ops in masine_posla)

        for op_i in range(max_op):
            for job in hromozom:
                ops = masine_posla[job]
                if op_i >= len(ops):
                    continue

                masina   = ops[op_i]
                trajanje = processing_time[masina][job]
                start    = max(self.jobs[job].last_ot,
                               self.machines[masina].last_ot)
                end      = start + trajanje

                t = transport[masina][ops[op_i + 1]] if op_i < len(ops) - 1 else 0

                self.jobs[job].dodaj(start, end, masina)
                self.jobs[job].last_ot = end + t

                self.machines[masina].dodaj(start, end, job)
                self.machines[masina].last_ot = end

                if end > self.makespan:
                    self.makespan = end

    def gantt(self, naslov: str = "Gantov dijagram",
              putanja: str = "gantt.png") -> None:
        """Crta i čuva Gantov dijagram rasporeda (Slika 6)."""
        br_p = self.instanca["br_poslova"]
        br_m = self.instanca["br_masina"]
        boje = plt.cm.tab20.colors

        fig, ax = plt.subplots(figsize=(13, 0.9 * br_m + 1.5))

        for m_idx, m in enumerate(self.machines):
            for k in range(len(m.start)):
                s, e, job = m.start[k], m.end[k], m.partner[k]
                ax.barh(m_idx, e - s, left=s,
                        color=boje[job % len(boje)],
                        edgecolor="black", linewidth=0.5, height=0.6)
                ax.text((s + e) / 2, m_idx, f"J{job}",
                        ha="center", va="center",
                        fontsize=8, color="white", fontweight="bold")

        legende = [
            mpatches.Patch(color=boje[j % len(boje)], label=f"Posao {j}")
            for j in range(br_p)
        ]
        ax.legend(handles=legende, bbox_to_anchor=(1.01, 1),
                  loc="upper left", fontsize=8)
        ax.set_yticks(range(br_m))
        ax.set_yticklabels([f"Mašina {m}" for m in range(br_m)])
        ax.set_xlabel("Vreme (j.v.)")
        ax.set_title(naslov)
        plt.tight_layout()
        plt.savefig(putanja, dpi=150)
        plt.close()
        print(f"  → Gantov dijagram sačuvan: {putanja}")
