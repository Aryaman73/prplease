"""Write public/data/highwage.json for the site's Next CEC Draw tab.

Inputs (this folder):
  highwage.tsv  - IRCC's 186 high-wage NOCs and tiers (canada.ca list published 2026-10-16)
  noc2021.tsv   - all 516 NOC 2021 unit groups, so a lookup can say "not listed" by name
  presets.json  - tier-share presets (presets.py, which reads invitee_tiers.py's output)
  cec_stock.json - modelled CEC candidates per CRS point at each pre-change CEC round (stockflow.py)
  ../../public/data/highwage.json - the previous output, to score new CEC draws against what it projected

Run: python3 -I research/high-wage/build_site_data.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "public", "data", "highwage.json")

tiers = {}
for line in open(os.path.join(HERE, "highwage.tsv")):
    code, tier, _ = line.rstrip("\n").split("\t")
    tiers[code] = tier

occupations = []
for line in open(os.path.join(HERE, "noc2021.tsv")):
    code, title = line.rstrip("\n").split("\t")
    occupations.append({"noc": code, "title": title, "tier": tiers.get(code)})

# Only the presets the dropdown offers; presets.py keeps the rest for comparison.
presets = [p for p in json.load(open(os.path.join(HERE, "presets.json"))) if p.pop("shown")]
for p in presets:
    p["shares"] = {k: round(v, 4) for k, v in p["shares"].items()}



def cutoff_for(values, start, size):
    """Lowest score at which the stock at or above it reaches `size` (as cutoffFor in model.ts)."""
    running = 0.0
    for i in range(len(values) - 1, -1, -1):
        running += values[i]
        if running >= size * (1 - 1e-9):
            return start + i
    return start


def score_draws(previous):
    """Track record: each post-change CEC draw against the projection published before it.

    The previous highwage.json holds the stock the site was projecting from. Any CEC draw
    held after that stock's date is scored against it at the draw's real size, then kept,
    so later refits never rewrite what the site said at the time.
    """
    track = list(previous.get("track", [])) if previous else []
    recal = (previous or {}).get("stockflow", {}).get("recalibration")
    if not recal:
        return track
    since = recal.get("stockDate") or recal["asOf"]
    seen = {t["number"] for t in track}
    draws = json.load(open(os.path.join(HERE, "..", "..", "public", "data", "draws.json")))["rounds"]
    headline = recal["stock"].get(f"central|{recal['defaultPreset']}") or next(iter(recal["stock"].values()))
    for r in sorted(draws, key=lambda r: r["date"]):
        if r["category"] != "cec" or not r["invitations"] or not r["crsCutoff"] or r["date"] <= since or r["number"] in seen:
            continue
        n = r["invitations"]
        every = [cutoff_for(v, recal["from"], n) for v in recal["stock"].values()]
        projected = cutoff_for(headline, recal["from"], n)
        track.append({"number": r["number"], "date": r["date"], "invitations": n, "actual": r["crsCutoff"],
                      "projected": projected, "low": min(every + [projected]), "high": max(every + [projected]),
                      "poolAsOf": recal["poolAsOf"]})
    return track


try:
    previous = json.load(open(OUT))
except (OSError, ValueError):
    previous = None

data = {
    "effective": "2026-11-03",
    "listPublished": "2026-10-16",
    "listUrl": "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/check-score/high-wage.html",
    # IRCC, "2026 changes to points for Canadian work experience and job offers":
    # the Labour Market Integration factor pays max(work-length + high-wage bonus, job offer).
    "changesUrl": "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/changes.html",
    "points": {
        "experience": {"2.0x": 70, "1.5x": 40, "1.3x": 20},
        "offer": {"2.0x": 100, "1.5x": 70, "1.3x": 50},
    },
    "occupations": occupations,
    "presets": presets,
    "defaultPreset": presets[0]["key"],
    "stockflow": json.load(open(os.path.join(HERE, "cec_stock.json"))),
    "track": score_draws(previous),
}
assert sum(1 for o in occupations if o["tier"]) == 186
# Indented for readable diffs, except the stock arrays, which go on one line each.
assert data["stockflow"].get("recalibration"), "no post-change pool snapshot: rerun stockflow.py"
arrays = {}
recal = data["stockflow"]["recalibration"]
groups = [b["stock"] for b in data["stockflow"]["bases"]] + [recal["stock"], recal["byTier"]]
if "snapshotStock" in recal:
    groups.append(recal)
for group in groups:
    for key, values in list(group.items()):
        if group is recal and key != "snapshotStock":
            continue
        token = f"@@{len(arrays)}@@"
        arrays[token] = json.dumps(values, separators=(",", ":"))
        group[key] = token
text = json.dumps(data, indent=1, ensure_ascii=False)
for token, compact in arrays.items():
    text = text.replace(f'"{token}"', compact)
open(OUT, "w").write(text + "\n")
print("wrote", os.path.relpath(OUT), len(occupations), "occupations,", len(presets), "presets")
