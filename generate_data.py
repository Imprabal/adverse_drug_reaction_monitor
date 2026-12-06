"""Creates data/simulated_reports.csv (one row per symptom).
Baseline reports follow each drug's typical side effects, then three
unusual patterns are planted so the signal detector has something to find."""
import random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

random.seed(42)
Path("data").mkdir(exist_ok=True)
NOW = datetime.now()

CITIES = ["Lucknow", "Delhi", "Mumbai", "Kolkata",
          "Chennai", "Bengaluru", "Patna", "Jaipur"]
GLOBAL_POOL = ["nausea", "headache", "dizziness", "fatigue", "rash", "abdominal pain"]

# brand: (generic, dose, typical symptoms)
PROFILES = {
    "Dolo 650": ("paracetamol", "650 mg", ["nausea", "rash", "pruritus", "vomiting", "headache"]),
    "Crocin": ("paracetamol", "500 mg", ["nausea", "rash", "pruritus", "vomiting", "headache"]),
    "Glycomet": ("metformin", "500 mg", ["diarrhoea", "nausea", "abdominal pain", "vomiting", "fatigue"]),
    "Azithral": ("azithromycin", "500 mg", ["diarrhoea", "nausea", "abdominal pain", "vomiting", "rash"]),
    "Pan 40": ("pantoprazole", "40 mg", ["headache", "diarrhoea", "nausea", "abdominal pain", "dizziness"]),
    "Ecosprin": ("aspirin", "75 mg", ["nausea", "abdominal pain", "dizziness", "rash", "vomiting"]),
    "Telma": ("telmisartan", "40 mg", ["dizziness", "fatigue", "headache", "diarrhoea"]),
    "Amlong": ("amlodipine", "5 mg", ["oedema peripheral", "headache", "dizziness", "fatigue", "palpitations"]),
    "Atorva": ("atorvastatin", "10 mg", ["myalgia", "nausea", "headache", "diarrhoea", "fatigue"]),
    "Cetzine": ("cetirizine", "10 mg", ["somnolence", "headache", "dry mouth", "fatigue", "dizziness"]),
    "Montair": ("montelukast", "10 mg", ["headache", "abdominal pain", "nausea", "diarrhoea", "fatigue"]),
    "Voveran": ("diclofenac", "50 mg", ["nausea", "abdominal pain", "dizziness", "rash", "headache"]),
    "Brufen": ("ibuprofen", "400 mg", ["nausea", "abdominal pain", "dizziness", "headache", "vomiting"]),
    "Augmentin": ("amoxicillin", "625 mg", ["diarrhoea", "nausea", "rash", "vomiting", "pruritus"]),
    "Ciplox": ("ciprofloxacin", "500 mg", ["nausea", "diarrhoea", "headache", "dizziness", "insomnia"]),
    "Thyronorm": ("levothyroxine", "50 mcg", ["palpitations", "insomnia", "headache", "fatigue", "weight decreased"]),
}

rows = []


def add(brand, symptoms, city=None, age=None, recent=False):
    generic, dose, _ = PROFILES[brand]
    city = city or random.choice(CITIES)
    age = age or max(5, min(90, int(random.gauss(42, 16))))
    days = random.randint(0, 25) if recent else random.randint(0, 90)
    when = NOW - timedelta(days=days, hours=random.randint(0, 23),
                           minutes=random.randint(0, 59))
    severity = random.choices(["Mild", "Moderate", "Severe"], [60, 30, 10])[0]
    gender = random.choice(["Male", "Female"])
    for s in symptoms:
        rows.append({
            "created_at": when.strftime("%Y-%m-%d %H:%M:%S"),
            "brand_name": brand, "generic_name": generic, "dose": dose,
            "age": age, "gender": gender, "location": city,
            "symptom": s, "severity": severity,
        })


# 1) Baseline: 750 normal reports
for _ in range(750):
    brand = random.choice(list(PROFILES))
    typical = PROFILES[brand][2]
    picked = set()
    for _ in range(random.randint(1, 3)):
        pool = typical if random.random() < 0.8 else GLOBAL_POOL
        picked.add(random.choice(pool))
    add(brand, list(picked))

# 2) Planted signals: (brand, symptom, cities, (age_min, age_max), n_reports)
PLANTED = [
    ("Montair", "palpitations", ["Delhi", "Mumbai"], (15, 35), 45),
    ("Glycomet", "alopecia", None, (45, 65), 35),
    ("Telma", "cough", ["Patna", "Lucknow"], (40, 70), 40),
]
for brand, symptom, cities, (lo, hi), n in PLANTED:
    for _ in range(n):
        add(brand, [symptom],
            city=random.choice(cities) if cities else None,
            age=random.randint(lo, hi), recent=True)

df = pd.DataFrame(rows).sample(frac=1, random_state=1).reset_index(drop=True)
df.to_csv("data/simulated_reports.csv", index=False)
print(f"Saved {len(df)} symptom entries to data/simulated_reports.csv")
print(df["generic_name"].value_counts().head(5))
