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

## AI σύμβουλος (Google Gemini)

Κάτω από τα αποτελέσματα υπάρχει ο **AI advisor**:
- **Explain this site**: εξηγεί σε απλή γλώσσα αν αξίζει το σημείο και γιατί.
- **Ask the advisor**: ελεύθερες ερωτήσεις (απαντά και στα ελληνικά).
- **Add AI summary to the PDF**: σύντομη περίληψη στην αρχή της αναφοράς.

Ο σύμβουλος βλέπει **μόνο** τα νούμερα που υπολόγισε η εφαρμογή και δεν κάνει δικούς του υπολογισμούς.

Για να ενεργοποιηθεί, βάλε το κλειδί στο Streamlit → **Settings → Secrets**:

```toml
GEMINI_API_KEY = "..."
```

Τοπικά, στο αρχείο `.streamlit/secrets.toml`, που **δεν** ανεβαίνει στο GitHub. Χωρίς κλειδί η εφαρμογή δουλεύει κανονικά, απλώς χωρίς τον σύμβουλο. Προαιρετικά, το `GEMINI_MODEL` ορίζει άλλο μοντέλο.

## Πηγές των νούμερων (`devices.json`)
- **Κόστη:** JRC, *Ocean Energy in the EU – Status report* (JRC144366): σημερινό CAPEX 6,4 εκ. €/MW και OPEX 0,5 εκ. €/MW τον χρόνο για ενέργεια κυμάτων. Μελλοντικό CAPEX περίπου 3.500 €/kW έως το 2050. Στην εφαρμογή διαλέγεις «Today» ή «Future».
- **Πλωτήρες κυματοθραύστη:** Eco Wave Power, λιμάνι Jaffa (Μεσόγειος), 100 kW από 10 πλωτήρες, άρα 10 kW ο καθένας. Η απόδοση ~50% είναι δήλωση της εταιρείας.
- **Ταλαντευόμενη στήλη νερού (OWC):** δοκιμή του UniWave200 στο King Island, απόδοση ~45% για κύματα πάνω από 1 m (Ticona Rollano et al., 2025).
- **Χωρίς πηγή ακόμα (assumption):** το πλάτος σύλληψης και το εύρος κυμάτων λειτουργίας κάθε συσκευής, και όλα τα νούμερα της γενικής σημαδούρας (point absorber). Η εφαρμογή δείχνει τις πηγές στο «Sources of the device and cost figures».

Το WaveScout δίνει αρχική εκτίμηση (pre-feasibility) και όχι τελική μελέτη μηχανικού.

## Ομάδα
- Κωνσταντίνα Αλεξανδροπούλου – Μηχανικών Πληροφορικής & Υπολογιστών, ΠΑΔΑ

## Άδεια
MIT
