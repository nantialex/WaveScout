# 🌊 WaveScout

**Shows islands and ports in minutes where wave energy is worth it, using free ocean data.**

> Project for the **Start For Future (SFF) Pitch Festival 2026** · ΟΠΑ / ACEin

**🌐 Live app: https://wavescoutsff.streamlit.app/**

Click a point in the sea and WaveScout shows:
- mean wave power (kW per metre of wave front) and how it changes month by month
- how much energy a chosen wave device would produce per year
- investment and simple payback compared with the power cost it replaces (e.g. diesel on islands)
- a verdict (promising / borderline / weak) and a **PDF site report** to download

## Online (web app με link)
Το WaveScout είναι web app (Streamlit) και ανεβαίνει δωρεάν online:
1. Μπες στο [share.streamlit.io](https://share.streamlit.io) και συνδέσου με το GitHub.
2. **Create app** → repo `nantialex/WaveScout`, branch `main`, file `app.py` → **Deploy**.
3. Σε 2–3 λεπτά παίρνεις link της μορφής `https://<όνομα>.streamlit.app`, που ανοίγει από κάθε υπολογιστή και κινητό.

Στο `docs/` βρίσκονται το pitch deck και το λογότυπο.

## Εγκατάσταση & εκτέλεση (τοπικά)
Χρειάζεται Python 3.10 ή νεότερη.

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate      macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python prefetch.py        # μία φορά, με internet: αποθηκεύει τα δεδομένα των έτοιμων σημείων
streamlit run app.py
```

Ανοίγει στο http://localhost:8501.

### Για το demo στον διαγωνισμό
1. Τρέξε στο σπίτι το `python prefetch.py`, ώστε τα έτοιμα σημεία να δουλεύουν **χωρίς internet**.
2. Στην παρουσίαση άνοιξε πρώτα τη **νότια Κρήτη** και μετά τον **Πειραιά (κλειστός κόλπος)**. Η διαφορά δείχνει γιατί μετράει η επιλογή σημείου.
3. Άλλαξε συσκευή ή αριθμό συσκευών και δείξε πώς αλλάζει η απόσβεση.
4. Πάτα **Download site report (PDF)**.
5. Ο πίνακας «Compare the ready-made sites» στο κάτω μέρος συγκρίνει όλα τα σημεία μαζί.

Ο χάρτης χρειάζεται internet για να φορτώσει. Χωρίς internet διάλεξε σημείο από τη λίστα «Ready-made site» και ενεργοποίησε το **Offline mode**.

## Πώς υπολογίζει
| Βήμα | Αρχείο | Τι κάνει |
|---|---|---|
| Δεδομένα | `waves.py` | Ωριαίο ύψος (Hs) και περίοδος (T) κύματος για έναν χρόνο από το **Open-Meteo Marine API** (δωρεάν, χωρίς κλειδί), με αποθήκευση στο `data/cache/` |
| Ισχύς | `energy.py` | P = 0,49 × Hs² × T (kW/m): ο τύπος για βαθιά νερά, με τη μέση περίοδο ως προσέγγιση |
| Συσκευή | `energy.py`, `devices.json` | P × πλάτος σύλληψης × απόδοση, με όριο την ονομαστική ισχύ, μόνο όταν το ύψος κύματος είναι μέσα στο εύρος λειτουργίας της συσκευής |
| Οικονομικά | `energy.py` | Εξοικονόμηση = kWh × τιμή ρεύματος − κόστος λειτουργίας · απόσβεση = επένδυση ÷ εξοικονόμηση |
| Αναφορά | `report.py` | PDF μίας σελίδας με σύνοψη, ανάλυση ανά μήνα και μέθοδο |

## ⚠️ Πριν τον διαγωνισμό
- **Τα νούμερα των συσκευών στο `devices.json` είναι ενδεικτικά.** Αντικατέστησέ τα με τιμές από κατασκευαστή ή δημοσιευμένη μελέτη και γράψε την πηγή στο πεδίο `source`. Η πηγή τυπώνεται και στην αναφορά PDF.
- Σύγκρινε τη μέση ισχύ κύματος 2–3 σημείων με τις μελέτες για το Αιγαίο (π.χ. Lavidas & Venugopal, *Renewable Energy* 103, 2017). Αν βγαίνουν κοντά, το λες στο pitch.
- Η τιμή ρεύματος που αντικαθίσταται (π.χ. το κόστος του ντίζελ σε ένα νησί) αλλάζει πολύ την απόσβεση. Βάλε τιμή από πηγή.

Το WaveScout δίνει αρχική εκτίμηση (pre-feasibility) και όχι τελική μελέτη μηχανικού.

## Ομάδα
- Κωνσταντίνα Αλεξανδροπούλου – Μηχανικών Πληροφορικής & Υπολογιστών, ΠΑΔΑ

## Άδεια
MIT
