import json, re
from pathlib import Path
nb = json.loads(Path('notebooks/03_feature_engineering.ipynb').read_text(encoding='utf-8'))
text = ' '.join(c['source'] if isinstance(c['source'],str) else '' for c in nb['cells'])

checks = {
    'correct title':            'Notebook 03: Feature Engineering' in text,
    'author badge':             'Prakash%20Ukhalkar' in text,
    'correct pipeline':         '04_target_creation.ipynb' in text,
    'validate_feature_input':   'validate_feature_input' in text,
    'add_return_features':      'add_return_features' in text,
    'add_trend_features':       'add_trend_features' in text,
    'add_momentum_features':    'add_momentum_features' in text,
    'add_volatility_features':  'add_volatility_features' in text,
    'add_bollinger_features':   'add_bollinger_features' in text,
    'add_candle_range_features':'add_candle_range_features' in text,
    'add_volume_features':      'add_volume_features' in text,
    'add_lag_features':         'add_lag_features' in text,
    'engineer_features':        'engineer_features' in text,
    'Volume_Features_Available':'Volume_Features_Available' in text,
    'ATR_14':                   'ATR_14' in text,
    'BB_Position_20':           'BB_Position_20' in text,
    'inf replacement':          'replace' in text and 'inf' in text,
    'no GDELT':                 'GDELT' not in text,
    'no FinBERT':               'FinBERT' not in text,
    'no seaborn':               'seaborn' not in text,
    'correct START_DATE':       '2016-04-01' in text,
    '24 cells':                 len(nb['cells']) == 24,
}
for k, v in checks.items():
    status = 'PASS' if v else 'FAIL'
    print(status + '  ' + k)
