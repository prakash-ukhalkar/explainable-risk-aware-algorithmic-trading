"""
clear_nb_outputs.py  —  Clears all cell outputs from all notebooks.
This ensures no stale execution results (old dates etc.) are shown.
Run from project root: python tools/clear_nb_outputs.py
"""
import json
from pathlib import Path

NB_DIR = Path(__file__).parent.parent / "notebooks"

for nb_path in sorted(NB_DIR.glob("*.ipynb")):
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    changed = False
    for cell in nb["cells"]:
        if cell["cell_type"] == "code":
            if cell.get("outputs") or cell.get("execution_count") is not None:
                cell["outputs"] = []
                cell["execution_count"] = None
                changed = True
    if changed:
        nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"  Cleared: {nb_path.name}")
    else:
        print(f"  Clean  : {nb_path.name}")

print("\nAll notebook outputs cleared. Re-run notebooks to regenerate with new dates.")
