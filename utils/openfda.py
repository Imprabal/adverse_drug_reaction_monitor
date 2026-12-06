import requests
from functools import lru_cache

BASE = "https://api.fda.gov/drug/event.json"


@lru_cache(maxsize=128)
def known_side_effects(us_name: str, limit: int = 100):
    """Top reaction terms reported for a drug in openFDA.
    Returns a tuple of (reaction, count). Empty if nothing found."""
    params = {
        "search": f'patient.drug.openfda.generic_name:"{us_name}"',
        "count": "patient.reaction.reactionmeddrapt.exact",
        "limit": limit,
    }
    try:
        r = requests.get(BASE, params=params, timeout=15)
        if r.status_code != 200:
            return ()
        return tuple((x["term"].lower(), x["count"]) for x in r.json().get("results", []))
    except requests.RequestException:
        return ()
