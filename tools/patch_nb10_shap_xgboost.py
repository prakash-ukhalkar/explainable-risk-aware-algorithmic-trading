"""Patch Notebook 10's import cell with a SHAP/XGBoost TreeExplainer
compatibility fix (base_score bracketed-string parsing bug in xgboost>=2.0).

Run once: python tools/patch_nb10_shap_xgboost.py
"""
import json
from pathlib import Path

NB_PATH = Path("notebooks/10_xai_and_final_results.ipynb")

OLD_BLOCK = [
    "try:\n",
    "    import shap\n",
    "    SHAP_AVAILABLE = True\n",
    "except ImportError:\n",
    "    SHAP_AVAILABLE = False\n",
]

NEW_BLOCK = [
    "try:\n",
    "    import shap\n",
    "    SHAP_AVAILABLE = True\n",
    "\n",
    "    # -- XGBoost/SHAP TreeExplainer compatibility patch --\n",
    "    # xgboost >= 2.0 serializes `base_score` inside the UBJSON model dump as a\n",
    "    # bracketed vector string (e.g. \"[5E-1]\") rather than a plain float. SHAP's\n",
    "    # XGBTreeModelLoader calls float() on this value directly and raises\n",
    "    # ValueError: could not convert string to float: '[5E-1]'.\n",
    "    # This patch strips the brackets before SHAP parses the model, restoring\n",
    "    # true Shapley-value support for XGBoost models (previously only native\n",
    "    # gain-based feature_importances_ could be used as a fallback).\n",
    "    if XGB_AVAILABLE:\n",
    "        import shap.explainers._tree as _shap_tree_module\n",
    "\n",
    "        _orig_decode_ubjson = _shap_tree_module.decode_ubjson_buffer\n",
    "\n",
    "        def _patched_decode_ubjson(fd):\n",
    "            jmodel = _orig_decode_ubjson(fd)\n",
    "            try:\n",
    "                lmp = jmodel[\"learner\"][\"learner_model_param\"]\n",
    "                bs = lmp.get(\"base_score\")\n",
    "                if isinstance(bs, str) and bs.strip().startswith(\"[\"):\n",
    "                    lmp[\"base_score\"] = bs.strip(\"[]\")\n",
    "            except (KeyError, TypeError):\n",
    "                pass\n",
    "            return jmodel\n",
    "\n",
    "        _shap_tree_module.decode_ubjson_buffer = _patched_decode_ubjson\n",
    "except ImportError:\n",
    "    SHAP_AVAILABLE = False\n",
]


def main():
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    patched = False
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = cell["source"]
        if any("_shap_tree_module" in line for line in src):
            print("Patch already present. No changes made.")
            return
        n = len(OLD_BLOCK)
        for i in range(len(src) - n + 1):
            if src[i:i + n] == OLD_BLOCK:
                cell["source"] = src[:i] + NEW_BLOCK + src[i + n:]
                patched = True
                break
        if patched:
            break

    if not patched:
        raise RuntimeError("Could not find the exact shap-import block to patch; inspect the notebook manually.")

    NB_PATH.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Patched notebook 10 import cell with SHAP/XGBoost compatibility fix.")


if __name__ == "__main__":
    main()
