# 💊 ADR Monitor — Adverse Drug Reaction Monitoring & Signal Detection

> **Informational tool only.** Not a substitute for medical advice, diagnosis, or treatment. In an emergency, contact a doctor or call **112**. Demo baseline data is simulated.

**ADR Monitor** is a multi-page **Streamlit** pharmacovigilance web application that lets patients and clinicians report medicine side effects, visualize reporting trends across drugs, cities, and age groups, and detect statistically unusual drug–symptom patterns using **Proportional Reporting Ratio (PRR)** validated against the live **US FDA openFDA** database.

---

## ✨ Key Features

- **📝 Side-Effect Reporting (`pages/1_Report.py`)**
  - Maps **25 Indian brand names** (e.g., `Dolo 650`, `Crocin`, `Montair`, `Glycomet`, `Telma`) to their generic names (`paracetamol`, `montelukast`, `metformin`, `telmisartan`) and **US FDA equivalents** (`paracetamol` → `acetaminophen`).
  - Stores one row per symptom in **SQLite** (`data/adr.db`) using parameterized queries.
  - Instantly checks submitted symptoms against the top 100 MedDRA reaction terms in **openFDA** and triggers an urgent warning for `Severe` reactions.
- **📊 Interactive Dashboard (`pages/2_Dashboard.py`)**
  - Combines live SQLite reports with simulated baseline data (`data/simulated_reports.csv`).
  - Sidebar filters by **Drug**, **City**, **Age Group** (`0-17`, `18-30`, `31-45`, `46-60`, `60+`), and **Severity**.
  - Interactive **Plotly** charts: KPI metrics, reports by drug/symptom/age/city, weekly time-series trends, and **Drug × City** / **Drug × Symptom** heatmaps.
- **🚨 Statistical Signal Detection (`pages/3_Signals.py`)**
  - Computes **PRR**, **95% Confidence Interval lower bound**, and **Pearson $\chi^2$** for every drug–symptom pair.
  - Configurable sidebar thresholds (`Minimum cases`, `PRR threshold`) implementing **Evans criteria**.
  - Cross-references flagged signals against **openFDA** (`Known` vs `⚠️ Possible new signal`) with 24-hour caching and an interactive **per-signal drill-down** by city, age group, and week.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    User["User (Patient / Clinician)"] -->|"Submits form"| Report["pages/1_Report.py"]
    Report -->|"Brand lookup"| Map["utils/mapping.py + brand_generic.csv"]
    Report -->|"INSERT (parameterized SQL)"| DB["utils/db.py (SQLite data/adr.db)"]
    Gen["generate_data.py"] -->|"Generates 1,493 demo rows"| Sim["data/simulated_reports.csv"]
    DB --> Loader["utils/data.py (load_all)"]
    Sim --> Loader
    Loader -->|"Filtered DataFrame"| Dash["pages/2_Dashboard.py"]
    Loader -->|"Drug-symptom pairs"| Signals["utils/signals.py (compute_prr)"]
    Signals --> SigPage["pages/3_Signals.py"]
    SigPage -->|"Cached reaction lookup"| FDA["utils/openfda.py (openFDA API)"]
    Report -->|"Instant reaction check"| FDA
```

---

## 🔬 Signal Detection Workflow

```mermaid
flowchart TD
    A["Load Simulated + Live Reports (utils/data.py)"] --> B["Group by Drug and Symptom"]
    B --> C{"Cases >= min_cases?"}
    C -- "No" --> D["Ignore Pair"]
    C -- "Yes" --> E["Build 2x2 Table (a, b, c, d)"]
    E --> F{"Any cell b, c, d <= 0?"}
    F -- "Yes" --> G["Apply Haldane Correction (+0.5)"]
    F -- "No" --> H["Use Raw Counts"]
    G --> I["Compute PRR, 95% CI Lower, Chi-Square"]
    H --> I
    I --> J{"PRR >= threshold AND Chi2 >= 4 AND PRR_lower > 1?"}
    J -- "No" --> K["Not a Statistical Signal"]
    J -- "Yes" --> L["Query openFDA Top 100 Reactions"]
    L --> M{"Symptom in openFDA list?"}
    M -- "Yes" --> N["Status: Known"]
    M -- "No (or empty API)" --> O["Status: Possible New Signal / No Reference Data"]
```

---

## 📁 Project Structure

```text
adr-monitor/
├── app.py                     # Home page & app entry point
├── generate_data.py           # Generates data/simulated_reports.csv with 3 planted signals
├── requirements.txt           # Pinned Python dependencies
├── .gitignore                 # Excludes venv/, __pycache__/, *.pyc, data/adr.db
├── data/
│   ├── brand_generic.csv      # 25 brand -> generic -> US name mappings
│   ├── simulated_reports.csv  # Generated demo dataset (1,493 symptom entries)
│   └── adr.db                 # SQLite database for live reports (created at runtime)
├── pages/
│   ├── 1_Report.py            # Side-effect submission form + openFDA check
│   ├── 2_Dashboard.py         # Filters, KPIs, trends & heatmaps
│   └── 3_Signals.py           # PRR signal detection, openFDA comparison & drill-down
└── utils/
    ├── __init__.py            # Package marker
    ├── data.py                # Merges simulated CSV + live SQLite & bins age groups
    ├── db.py                  # SQLite connection, schema init, insert & query helpers
    ├── mapping.py             # Brand-to-generic & US-name lookup utilities
    ├── openfda.py             # Cached client for https://api.fda.gov/drug/event.json
    └── signals.py             # PRR, 95% CI lower bound, and Chi-square calculation
```

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.10+** (tested on Python 3.14)
- Internet access for live **openFDA** API lookups (`api.fda.gov`)

### 1. Clone & Create a Virtual Environment

**Linux / macOS:**
```bash
git clone https://github.com/Imprabal/adverse_drug_reaction_monitor.git
cd adr-monitor
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/Imprabal/adverse_drug_reaction_monitor.git
cd adr-monitor
python -m venv venv
venv\Scripts\activate
```
> If PowerShell blocks script activation, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and activate again.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate Simulated Demo Data (Optional / Recommended)
Creates `data/simulated_reports.csv` (750 baseline reports + 3 planted signal clusters = ~1,493 symptom entries):
```bash
python generate_data.py
```

### 4. Run the Application
```bash
streamlit run app.py
```
Open your browser at **http://localhost:8501** and use the left sidebar to switch between **Report**, **Dashboard**, and **Signals**.

### Quick Verification Commands
Test the openFDA integration:
```bash
python -c "from utils.openfda import known_side_effects as k; print(k('acetaminophen')[:5])"
```
Test PRR signal detection:
```bash
python -c "from utils.data import load_all; from utils.signals import compute_prr; r = compute_prr(load_all(), 5); print(r[(r.prr>=2)&(r.chi2>=4)].head(10))"
```

---

## 📐 Statistical Methodology (`utils/signals.py`)

For each `(generic_name, symptom)` pair with at least `min_cases` reports, a 2×2 contingency table is constructed:

| | Target Symptom | Other Symptoms |
| :--- | :---: | :---: |
| **Target Drug** | $a$ | $b$ |
| **All Other Drugs** | $c$ | $d$ |

- **Proportional Reporting Ratio (PRR):**
  $$\text{PRR} = \frac{a / (a + b)}{c / (c + d)}$$
- **Haldane Correction:** If $\min(b, c, d) \le 0$, `0.5` is added to all four cells ($a, b, c, d$) to prevent division by zero.
- **95% Confidence Interval (Lower Bound):**
  $$\text{PRR}_{\text{lower}} = \exp\left(\ln(\text{PRR}) - 1.96 \sqrt{\frac{1}{a} - \frac{1}{a+b} + \frac{1}{c} - \frac{1}{c+d}}\right)$$
- **Pearson $\chi^2$:**
  $$\chi^2 = \frac{N(ad - bc)^2}{(a+b)(c+d)(a+c)(b+d)}$$
- **Signal Threshold (Evans Criteria):** Flagged when `cases >= min_cases`, `PRR >= prr_thr` (default `2.0`), `chi2 >= 4`, and `prr_lower > 1`.

---

## 🗄️ Database Schema (`data/adr.db`)

Table `reports` (initialized automatically by `utils/db.py:init_db()`):

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique row ID |
| `created_at` | `TEXT DEFAULT CURRENT_TIMESTAMP` | Submission timestamp |
| `brand_name` | `TEXT` | Selected brand name (e.g., `Dolo 650`) |
| `generic_name` | `TEXT` | Mapped generic name (e.g., `paracetamol`) |
| `dose` | `TEXT` | Dosage text entered by user |
| `age` | `INTEGER` | Patient age (`1–110`) |
| `gender` | `TEXT` | `Male`, `Female`, or `Other` |
| `location` | `TEXT` | City name |
| `symptom` | `TEXT` | Lowercase trimmed symptom (one row per symptom) |
| `severity` | `TEXT` | `Mild`, `Moderate`, or `Severe` |

---

## 🧪 Planted Demo Signals (`generate_data.py`)

To validate the PRR detector and Dashboard heatmaps, `generate_data.py` injects 3 localized/demographic patterns within the last 25 days:

| Brand (Generic) | Symptom | Target Cities | Age Range | Planted Reports |
| :--- | :--- | :--- | :---: | :---: |
| `Montair` (`montelukast`) | `palpitations` | Delhi, Mumbai | 15–35 | 45 |
| `Glycomet` (`metformin`) | `alopecia` | All cities | 45–65 | 35 |
| `Telma` (`telmisartan`) | `cough` | Patna, Lucknow | 40–70 | 40 |

---

## 🛠️ Tech Stack

| Package | Version | Role |
| :--- | :---: | :--- |
| `streamlit` | `1.68.0` | Multi-page web UI & `@st.cache_data` caching |
| `pandas` | `3.1.2` | Data loading, age binning, grouping & crosstabs |
| `plotly` | `7.2.0` | Interactive bar charts, line trends & heatmaps |
| `requests` | `2.34.2` | HTTP client for the openFDA Drug Event API |
| `sqlite3` | *(stdlib)* | Local relational storage for live reports |

---

## ⚠️ Known Limitations & Roadmap

- **Disproportionality $\ne$ Causation:** PRR highlights statistical correlation in spontaneous reports, not proven clinical causation.
- **Row-per-symptom granularity:** Multi-symptom reports create multiple rows without a shared `report_id`; adding a `report_id` column is recommended for patient-level deduplication.
- **Terminology alignment:** openFDA uses US MedDRA spellings (e.g., `diarrhea`), whereas the form includes `diarrhoea`. Adding synonym/spelling normalization or an LLM MedDRA mapper would improve matching.
- **Ephemeral cloud storage:** Local SQLite (`data/adr.db`) resets on ephemeral hosts (e.g., Streamlit Community Cloud); use managed PostgreSQL/Supabase for persistent production deployments.
