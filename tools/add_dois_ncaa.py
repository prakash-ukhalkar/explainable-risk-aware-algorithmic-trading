# -*- coding: utf-8 -*-
"""Appends verified DOIs to each REFS entry in build_ncaa_submission.py.
Entries with no genuine DOI (confirmed absent from CrossRef earlier this
session: ke2017, lundberg2017, pedregosa2011, abadi2016) are left untouched.
chaudhary2025 already carries its arXiv identifier and is left as is.
"""
import re
from pathlib import Path

PATH = Path("tools/build_ncaa_submission.py")

DOIS = {
    "bailey2014": "10.1090/noti1105",
    "white2000": "10.1111/1468-0262.00152",
    "hansen2005": "10.1198/073500105000000063",
    "politis1994": "10.1080/01621459.1994.10476870",
    "hochreiter1997": "10.1162/neco.1997.9.8.1735",
    "aggarwal2023": "10.1109/SIBF60067.2023.10379947",
    "giantsidi2025": "10.1016/j.iref.2025.104719",
    "chen2016": "10.1145/2939672.2939785",
    "agah2026": "10.1016/j.eswa.2026.131365",
    "bhuiyan2025": "10.1016/j.array.2025.100390",
    "cai2025": "10.54254/2753-8818/2025.ch22310",
    "mtetwa2024": "10.1109/icABCD62167.2024.10645264",
    "ghadiri2025": "10.1016/j.asoc.2025.113029",
    "ma2026": "10.1016/j.asoc.2025.114269",
    "massahi2024": "10.1016/j.eswa.2023.121711",
    "yang2020": "10.1145/3383455.3422540",
    "zou2024": "10.1016/j.eswa.2023.122801",
    "fama1970": "10.1111/j.1540-6261.1970.tb00518.x",
    "brock1992": "10.1111/j.1540-6261.1992.tb04681.x",
    "lomamayskywang2000": "10.1111/0022-1082.00265",
    "breiman2020": "10.1007/978-3-030-62008-0_35",
    "geurts2006": "10.1007/s10994-006-6226-1",
    "moghaddam2016": "10.1016/j.jefas.2016.07.002",
    "adegboye2023": "10.1007/s10462-022-10307-0",
    "alaminosfg2024": "10.1016/j.engappai.2023.107713",
    "alaminospu2024": "10.1016/j.patcog.2023.110139",
    "losingh2023": "10.1080/14697688.2023.2203844",
    "park2024": "10.1109/ACCESS.2024.3361035",
}

text = PATH.read_text(encoding="utf-8")
lines = text.split("\n")
patched = 0
missing = []

for i, line in enumerate(lines):
    m = re.match(r'^"([a-z0-9_]+)":\s*"(.*)",\s*$', line)
    if not m:
        continue
    key, body = m.group(1), m.group(2)
    if key not in DOIS:
        continue
    if "doi.org" in body:
        continue  # already has one
    doi = DOIS[key]
    new_body = body.rstrip() + f". https://doi.org/{doi}"
    lines[i] = f'"{key}": "{new_body}",'
    patched += 1

for key in DOIS:
    if f'"{key}":' not in text:
        missing.append(key)

PATH.write_text("\n".join(lines), encoding="utf-8")
print(f"Patched {patched} entries with DOIs.")
if missing:
    print("WARNING, keys not found in file:", missing)
