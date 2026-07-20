"""
instance.py – Podaci za FJSSP instancu i generator nasumičnih instanci

Fiksna instanca: 6 poslova, 4 mašine (koristi se kao pokazni primer).
Nasumične instance se generišu za eksperimentalnu tabelu.
"""

import random as _rnd

# ── Fiksna instanca: 6 poslova, 4 mašine ─────────────────────────────────────

BR_POSLOVA = 6
BR_MASINA  = 4

# Vreme obrade: PROCESSING_TIME[masina][posao]
PROCESSING_TIME = [
    [12,  8, 15,  6, 10, 14],   # Mašina 0
    [ 7,  9, 11, 13,  5,  8],   # Mašina 1
    [10,  6,  9,  8, 12,  7],   # Mašina 2
    [ 5, 11,  7, 10,  9,  6],   # Mašina 3
]

# Vreme transporta između mašina: TRANSPORT[od][do]
TRANSPORT = [
    [0, 2, 3, 1],
    [2, 0, 2, 3],
    [3, 2, 0, 2],
    [1, 3, 2, 0],
]

# Redosled mašina za svaki posao: MASINE_POSLA[posao] = [m1, m2, ...]
MASINE_POSLA = [
    [0, 2, 3],      # Posao 0: Mašina 0 → 2 → 3
    [1, 0, 3],      # Posao 1: Mašina 1 → 0 → 3
    [2, 1],         # Posao 2: Mašina 2 → 1
    [0, 1, 2, 3],   # Posao 3: Mašina 0 → 1 → 2 → 3
    [3, 2, 0],      # Posao 4: Mašina 3 → 2 → 0
    [1, 3],         # Posao 5: Mašina 1 → 3
]


def fiksna_instanca() -> dict:
    """Vraća fiksnu instancu (6 poslova, 4 mašine) kao rečnik."""
    return {
        "br_poslova":      BR_POSLOVA,
        "br_masina":       BR_MASINA,
        "processing_time": [list(r) for r in PROCESSING_TIME],
        "transport":       [list(r) for r in TRANSPORT],
        "masine_posla":    [list(ops) for ops in MASINE_POSLA],
    }


def generisi_instancu(br_poslova: int, br_masina: int, seed: int = 0) -> dict:
    """
    Generiše nasumičnu FJSSP instancu zadatih dimenzija.

    Vremena obrade : uniformno [1, 150]  – širi opseg stvara bottleneck mašine
    Vremena transporta : uniformno [15, 70] – visok transport čini redosled bitnim
    Redosled mašina po poslu : svaki posao prolazi kroz SVE mašine (permutacija)
    """
    rng = _rnd.Random(seed)

    processing_time = [
        [rng.randint(1, 150) for _ in range(br_poslova)]
        for _ in range(br_masina)
    ]

    transport = [
        [0 if i == j else rng.randint(15, 70) for j in range(br_masina)]
        for i in range(br_masina)
    ]

    masine_posla = [
        rng.sample(range(br_masina), br_masina)
        for _ in range(br_poslova)
    ]

    return {
        "br_poslova":      br_poslova,
        "br_masina":       br_masina,
        "processing_time": processing_time,
        "transport":       transport,
        "masine_posla":    masine_posla,
    }
