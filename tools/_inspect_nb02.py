import json
from pathlib import Path
nb = json.loads(Path('notebooks/02_data_cleaning_alignment.ipynb').read_text(encoding='utf-8'))
for i, c in enumerate(nb['cells']):
    ct = c['cell_type']
    src = c['source'] if isinstance(c['source'], str) else ''
    print(f"[{i:02d}] {ct[:4]} | {src[:90].replace(chr(10),' ')}")
