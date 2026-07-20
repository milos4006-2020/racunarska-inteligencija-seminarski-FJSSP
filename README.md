# Primena genetskih algoritama u rešavanju problema terminiranja tehnoloških procesa (FJSSP)

Ovaj projekat je realizovan u okviru kursa Računarska inteligencija na Mašinskom fakultetu u Beogradu.
Cilj projekta je implementacija i analiza algoritama za rešavanje **Problema Terminiranja Tehnoloških Procesa** (eng. _Flexible Job Shop Scheduling Problem_, FJSSP).

---

## O Projektu

FJSSP je optimizacioni problem gde je cilj pronaći redosled obrade poslova koji minimizuje **makespan** – ukupno vreme od početka prve do završetka poslednje operacije. Svaki posao prolazi kroz uređen niz mašina, a između uzastopnih operacija jednog posla postoji vreme transporta koje zavisi od para mašina.

U okviru projekta implementirana su dva glavna pristupa:

1. **Egzaktno rešenje**: Algoritam potpune pretrage (Brute-force) koji garantuje pronalaženje optimalnog rešenja.
2. **Heurističko rešenje**: Genetski algoritam (GA) koji pronalazi približno optimalna rešenja u znatno kraćem vremenskom roku.

---

## Struktura Projekta

Projekat je organizovan na sledeći način:

- `ga.py`: Implementacija genetskog algoritma, brute-force algoritma i funkcija za generisanje grafika.
- `scheduling.py`: Logika dekodiranja hromozoma u raspored i izračunavanje makespan-a. Sadrži i crtanje Gantovog dijagrama.
- `instance.py`: Definicija fiksne instance (6 poslova, 4 mašine) i generator nasumičnih instanci.
- `run_all.py`: Skripta za pokretanje svih eksperimenata i čuvanje rezultata.
- `dokumentacija/`: Folder koji sadrži pisani rad u PDF formatu.
  - `Seminarski_rad.pdf` – kompletni pisani seminarski rad
- `rezultati/`: Folder koji sadrži grafike i tabele dobijene eksperimentima.
  - `slika1_hromozom.png` – prikaz strukture hromozoma
  - `slika2_ukrstanje.png` – ilustracija OX1 ukrštanja
  - `slika3_mutacija.png` – ilustracija swap mutacije
  - `slika4_min.png` – grafik minimalnog makespan-a po generacijama
  - `slika5_avg.png` – grafik prosečnog makespan-a po generacijama
  - `slika6_gantt.png` – Gantov dijagram najboljeg rešenja
  - `tabela1.txt` – tabelarni prikaz rezultata eksperimenata
  - `tabela2_exp1.png` – `tabela2_exp5.png` – detaljni rezultati po eksperimentima

---

## Korišćeni Algoritmi

### 1. Brute-force (`ga.py` – funkcija `brute_force`)

Ovaj algoritam sistematski proverava sve moguće permutacije redosleda poslova kako bi pronašao globalni optimum. Zbog svoje faktorijalne složenosti, praktičan je samo za instance sa manjim brojem poslova (do ~10).

### 2. Genetski Algoritam (`ga.py` – klasa `GA`)

Naš genetski algoritam koristi sledeće komponente:

- **Hromozom**: Permutacija poslova koja definiše prioritet obrade – posao koji se nalazi ranije u permutaciji ima veći prioritet pri dodeli mašina.
- **Selekcija**: Turnirska selekcija.
- **Ukrštanje (Crossover)**: **Order Crossover (OX1)** koji garantuje validnu permutaciju.
- **Mutacija**: **Swap** mutacija – zamena dva nasumično odabrana posla u permutaciji.
- **Elitizam**: Najbolje jedinke se automatski prenose u sledeću generaciju.

---

## Ulazni Podaci i Konfiguracija

### Fiksna instanca (`instance.py`)

Fajl `instance.py` sadrži unapred definisanu instancu sa **6 poslova** i **4 mašine** koja se koristi kao pokazni primer. Vrednosti se menjaju direktnim uređivanjem matrica:

- `PROCESSING_TIME[masina][posao]` – vreme obrade posla `j` na mašini `m`
- `TRANSPORT[od][do]` – vreme transporta između dve mašine
- `MASINE_POSLA[posao]` – uređen niz mašina kroz koje posao mora proći (redosled operacija)

**Primer** – promena vremena obrade posla 0 na mašini 1 sa 7 na 5:
```python
PROCESSING_TIME = [
    [12,  8, 15,  6, 10, 14],   # Mašina 0
    [ 5,  9, 11, 13,  5,  8],   # Mašina 1  ← promenjena vrednost
    ...
]
```

### Nasumične instance (`instance.py` – funkcija `generisi_instancu`)

Za eksperimente se koriste nasumično generisane instance. Parametri se prosleđuju direktno:

```python
instanca = generisi_instancu(br_poslova=10, br_masina=4, seed=42)
```

- `br_poslova` – broj poslova koji se raspoređuju
- `br_masina` – broj raspoloživih mašina
- `seed` – seed za reproduktivnost rezultata (isti seed uvek daje istu instancu)

### Parametri eksperimenata (`ga.py` – lista `EKSPERIMENTI`)

Eksperimenti koji se pokreću definisani su u listi `EKSPERIMENTI` u `ga.py`. Svaki unos u listi je jedan eksperiment:

```python
{
    "instanca": generisi_instancu(10, 4, seed=9),  # instanca problema
    "pop_size": 5,      # veličina populacije
    "num_gen":  1000,   # broj generacija
    "pc":       0.85,   # verovatnoća ukrštanja
    "pm":       0.12,   # verovatnoća mutacije
    "n_elite":  1,      # broj elitnih jedinki
    "t_size":   2,      # veličina turnira
    "seed":     21,     # seed GA-a
}
```

Novi eksperiment se dodaje dodavanjem novog rečnika u listu. Brute-force se automatski preskače za instance sa više od `BF_LIMIT = 8` poslova jer broj permutacija postaje previsok.

---

## Kako Pokrenuti

1. **Instalirati zavisnosti**:
   ```bash
   pip install matplotlib
   ```
2. **Pokretanje svih eksperimenata**: Skripta automatski testira sve definisane konfiguracije GA, poredi ih sa brute-force rešenjem tamo gde je izvodljivo, i čuva grafike konvergencije.
   ```bash
   python run_all.py
   ```
3. **Pokretanje samo GA** (sa fiksnom instancom i graficima):
   ```bash
   python ga.py
   ```

Detaljna analiza rezultata i poređenje performansi se nalazi u pratećoj dokumentaciji (`dokumentacija/Seminarski_rad.pdf`).

---

## Autori

- Vladimir Stanković 4002/2019
- Miloš Miletić 4006/2020
