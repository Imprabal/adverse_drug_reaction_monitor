import math
import pandas as pd


def compute_prr(df: pd.DataFrame, min_cases: int = 3) -> pd.DataFrame:
    """Proportional Reporting Ratio for every drug-symptom pair.

            symptom   other symptoms
    drug        a          b
    others      c          d

    PRR = [a/(a+b)] / [c/(c+d)]
    """
    cols = ["generic_name", "symptom", "cases", "prr", "prr_lower", "chi2"]
    if df.empty:
        return pd.DataFrame(columns=cols)

    total = len(df)
    drug_tot = df.groupby("generic_name").size()
    sym_tot = df.groupby("symptom").size()
    pairs = df.groupby(["generic_name", "symptom"]).size().reset_index(name="a")

    out = []
    for _, r in pairs.iterrows():
        a = float(r["a"])
        if a < min_cases:
            continue
        b = float(drug_tot[r["generic_name"]] - a)
        c = float(sym_tot[r["symptom"]] - a)
        d = float(total - a - b - c)
        if min(b, c, d) <= 0:                      # Haldane correction
            a2, b2, c2, d2 = a + .5, b + .5, c + .5, d + .5
        else:
            a2, b2, c2, d2 = a, b, c, d

        prr = (a2 / (a2 + b2)) / (c2 / (c2 + d2))
        se = math.sqrt(1 / a2 - 1 / (a2 + b2) + 1 / c2 - 1 / (c2 + d2))
        lower = math.exp(math.log(prr) - 1.96 * se)
        n = a2 + b2 + c2 + d2
        den = (a2 + b2) * (c2 + d2) * (a2 + c2) * (b2 + d2)
        chi2 = n * (a2 * d2 - b2 * c2) ** 2 / den if den else 0.0

        out.append({"generic_name": r["generic_name"], "symptom": r["symptom"],
                    "cases": int(a), "prr": round(prr, 2),
                    "prr_lower": round(lower, 2), "chi2": round(chi2, 1)})

    return (pd.DataFrame(out, columns=cols)
            .sort_values("prr", ascending=False).reset_index(drop=True))
