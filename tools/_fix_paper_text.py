"""One-shot script to fix inaccurate DL dominance claims in generate_paper_docx.py"""
with open('scripts/generate_paper_docx.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Abstract – replace inaccurate "DL models excel" claim
old1 = (
    '    "reveals pronounced heterogeneity: DL models excel in high-volatility combined "\n'
    '    "regimes (GRU on Nifty 50 Bull-High-Volatility: Sharpe 10.06), while "\n'
    '    "ML tree models dominate Bear and Sideways regimes. SHAP analysis identifies "'
)
new1 = (
    '    "reveals pronounced heterogeneity: both ML and DL models achieve elevated "\n'
    '    "within-regime Sharpe in high-volatility states (SENSEX LR Bear-High-Volatility: "\n'
    '    "10.26; Nifty\u202050 GRU Bull-High-Volatility: 10.06); ML tree models also "\n'
    '    "dominate Bear and Sideways trend regimes. SHAP analysis identifies "'
)
if old1 in content:
    content = content.replace(old1, new1, 1)
    print("Abstract fix applied.")
else:
    print("WARNING: Abstract old string NOT found.")

# Fix 2: Conclusion – update DL claim
old2 = (
    '    "evaluation design, and cost awareness. DL sequence models emerge as most "\n'
    '    "valuable during high-volatility combined market regimes rather than as universal "\n'
    '    "replacements for simpler ML approaches."'
)
new2 = (
    '    "evaluation design, and cost awareness. Both DL and ML models show elevated "\n'
    '    "within-regime performance in high-volatility states, with ML classifiers "\n'
    '    "achieving the highest non-thin regime Sharpe (SENSEX LR: 10.259), reinforcing "\n'
    '    "adaptive model selection over blanket family preferences."'
)
if old2 in content:
    content = content.replace(old2, new2, 1)
    print("Conclusion fix applied.")
else:
    print("WARNING: Conclusion old string NOT found.")

with open('scripts/generate_paper_docx.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("Done.")
