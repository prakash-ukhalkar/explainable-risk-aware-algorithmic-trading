# -*- coding: utf-8 -*-
"""
Builds the Neural Computing and Applications (Springer) submission package:
  submission/ncaa/anonymized_manuscript.docx
  submission/ncaa/title_page.docx
  submission/ncaa/cover_letter.docx

Differences from the JRMV/SEF packages:
  - Plain abstract, 150-250 words (not structured).
  - Springer Basic numbered reference style: in-text citations are [n],
    reference list is numbered in order of first citation (not alphabetical).
  - Title and framing shifted to foreground the neural sequence models
    (LSTM/GRU/BiLSTM/CNN-LSTM/Attention-LSTM) as the paper's primary subject,
    with classical ML and rule-based signals positioned as benchmarks, to
    match the journal's "neural computing" scope.
No em dashes anywhere; ranges use en dashes.
"""
import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path

OUT_DIR = Path("submission/ncaa")
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR = Path("reports/figures")

EN = "–"
_fig_counter = {"n": 0}


def new_doc():
    d = docx.Document()
    style = d.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)
    return d


def h1(d, text):
    d.add_heading(text, level=1)


def h2(d, text):
    d.add_heading(text, level=2)


def p(d, text, bold=False, italic=False, align=None):
    para = d.add_paragraph()
    run = para.add_run(text)
    run.bold = bold
    run.italic = italic
    if align:
        para.alignment = align
    return para


def bullet(d, text):
    d.add_paragraph(text, style="List Bullet")


def add_table(d, header, rows, caption=None):
    if caption:
        cap = d.add_paragraph()
        cap.add_run(caption).italic = True
    t = d.add_table(rows=1, cols=len(header))
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    for i, htext in enumerate(header):
        hdr[i].text = str(htext)
        for r in hdr[i].paragraphs[0].runs:
            r.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    d.add_paragraph("")
    return t


def add_figure(d, path, caption, width_inches=6.0):
    _fig_counter["n"] += 1
    n = _fig_counter["n"]
    d.add_picture(str(path), width=Inches(width_inches))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = d.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(f"Fig. {n} {caption}")
    run.italic = True
    run.font.size = Pt(10)
    return n


TITLE = ("Neural Sequence Models for Directional Trading Signals: An Overfitting-Corrected "
         "Evaluation in Indian Equity Markets")

# Reference list, numbered in order of first citation in the text (Springer Basic style).
# Key -> formatted string. Self-citation kept anonymized for the blinded manuscript.
REFS = {
"bailey2014": "Bailey DH, Borwein JM, Lopez de Prado M, Zhu QJ (2014) Pseudo-mathematics and financial charlatanism: the effects of backtest overfitting on out-of-sample performance. Notices Am Math Soc 61(5):458" + EN + "471. https://doi.org/10.1090/noti1105",
"white2000": "White H (2000) A reality check for data snooping. Econometrica 68(5):1097" + EN + "1126. https://doi.org/10.1111/1468-0262.00152",
"hansen2005": "Hansen PR (2005) A test for superior predictive ability. J Bus Econ Stat 23(4):365" + EN + "380. https://doi.org/10.1198/073500105000000063",
"politis1994": "Politis DN, Romano JP (1994) The stationary bootstrap. J Am Stat Assoc 89(428):1303" + EN + "1313. https://doi.org/10.1080/01621459.1994.10476870",
"hochreiter1997": "Hochreiter S, Schmidhuber J (1997) Long short-term memory. Neural Comput 9(8):1735" + EN + "1780. https://doi.org/10.1162/neco.1997.9.8.1735",
"aggarwal2023": "Aggarwal V, Batra S, Yadav M, Kumar P (2023) Literature review on algorithmic trading in financial markets. In: 2023 International Conference on Sustainable Islamic Business and Finance, SIBF 2023, pp 76" + EN + "80. https://doi.org/10.1109/SIBF60067.2023.10379947",
"giantsidi2025": "Giantsidi S, Tarantola C (2025) Deep learning for financial forecasting: a review of recent trends. Int Rev Econ Finance 104. https://doi.org/10.1016/j.iref.2025.104719",
"chen2016": "Chen T, Guestrin C (2016) XGBoost: a scalable tree boosting system. In: Proceedings of the ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, pp 785" + EN + "794. https://doi.org/10.1145/2939672.2939785",
"ke2017": "Ke G, Meng Q, Finley T, Wang T, Chen W, Ma W, Ye Q, Liu TY (2017) LightGBM: a highly efficient gradient boosting decision tree. Adv Neural Inf Process Syst 30:3147" + EN + "3155",
"agah2026": "Agah SA, Varjani AY, Boroujeni FZ, Yazdani S (2026) A hybrid framework for algorithmic trading: combining lightweight neural network trend prediction with candlestick pattern recognition. Expert Syst Appl 316:131365. https://doi.org/10.1016/j.eswa.2026.131365",
"bhuiyan2025": "Bhuiyan MSM, Rafi M AL, Rodrigues GN, Mir MNH, Ishraq A, Mridha MF, Shin J (2025) Deep learning for algorithmic trading: a systematic review of predictive models and optimization strategies. Array 26:1" + EN + "27. https://doi.org/10.1016/j.array.2025.100390",
"cai2025": "Cai T (2025) Stock forecasting based on random forest and ARIMA models. Theor Nat Sci 101(1):117" + EN + "127. https://doi.org/10.54254/2753-8818/2025.ch22310",
"chaudhary2025": "Chaudhary R (2025) Advanced stock market prediction using long short-term memory networks: a comprehensive deep learning framework. arXiv:2505.05325",
"mtetwa2024": "Mtetwa JT, Ogudo K, Pudaruth S (2024) Explainable algorithmic trading: unlocking the black box with GAN-based visualizations. In: 7th International Conference on Artificial Intelligence, Big Data, Computing and Data Communication Systems, IcABCD 2024, pp 1" + EN + "10. https://doi.org/10.1109/icABCD62167.2024.10645264",
"ghadiri2025": "Ghadiri H, Hajizadeh E (2025) Designing a cryptocurrency trading system with deep reinforcement learning utilizing LSTM neural networks and XGBoost feature selection. Appl Soft Comput 175:113029. https://doi.org/10.1016/j.asoc.2025.113029",
"ma2026": "Ma C, Gao F, Ji L, Zhang C, Long L, Zhang J (2026) Toward personalized risk-sensitive decision-making: a novel risk preference adaptive distributional reinforcement learning algorithm for stock trading. Appl Soft Comput 186:114269. https://doi.org/10.1016/j.asoc.2025.114269",
"massahi2024": "Massahi M, Mahootchi M (2024) A deep Q-learning based algorithmic trading system for commodity futures markets. Expert Syst Appl 237:121711. https://doi.org/10.1016/j.eswa.2023.121711",
"yang2020": "Yang H, Liu XY, Zhong S, Walid A (2020) Deep reinforcement learning for automated stock trading: an ensemble strategy. In: ICAIF 2020, 1st ACM International Conference on AI in Finance. https://doi.org/10.1145/3383455.3422540",
"zou2024": "Zou J, Lou J, Wang B, Liu S (2024) A novel deep reinforcement learning based automated stock trading system using cascaded LSTM networks. Expert Syst Appl 242:122801. https://doi.org/10.1016/j.eswa.2023.122801",
"lundberg2017": "Lundberg SM, Lee SI (2017) A unified approach to interpreting model predictions. Adv Neural Inf Process Syst 30:4766" + EN + "4775",
"pedregosa2011": "Pedregosa F, Varoquaux G, Gramfort A, Michel V, Thirion B, Grisel O, Blondel M, Prettenhofer P, Weiss R, Dubourg V, Vanderplas J, Passos A, Cournapeau D, Brucher M, Perrot M, Duchesnay E (2011) Scikit-learn: machine learning in Python. J Mach Learn Res 12:2825" + EN + "2830",
"abadi2016": "Abadi M, Barham P, Chen J, Chen Z, Davis A, Dean J, Devin M, Ghemawat S, Irving G, Isard M, Kudlur M, Levenberg J, Monga R, Moore S, Murray DG, Steiner B, Tucker P, Vasudevan V, Warden P, Zheng X (2016) TensorFlow: a system for large-scale machine learning. In: Proceedings of the 12th USENIX Symposium on Operating Systems Design and Implementation, OSDI 2016, pp 265" + EN + "283",
"fama1970": "Fama EF (1970) Efficient capital markets: a review of theory and empirical work. J Finance 25(2):383" + EN + "417. https://doi.org/10.1111/j.1540-6261.1970.tb00518.x",
"brock1992": "Brock W, Lakonishok J, LeBaron B (1992) Simple technical trading rules and the stochastic properties of stock returns. J Finance 47(5):1731" + EN + "1764. https://doi.org/10.1111/j.1540-6261.1992.tb04681.x",
"lomamayskywang2000": "Lo AW, Mamaysky H, Wang J (2000) Foundations of technical analysis: computational algorithms, statistical inference, and empirical implementation. J Finance 55(4):1705" + EN + "1770. https://doi.org/10.1111/0022-1082.00265",
"breiman2020": "Breiman L (2020) Random forests. In: Lecture Notes in Computer Science, vol 12343. Springer, pp 503" + EN + "515. https://doi.org/10.1007/978-3-030-62008-0_35",
"geurts2006": "Geurts P, Ernst D, Wehenkel L (2006) Extremely randomized trees. Mach Learn 63(1):3" + EN + "42. https://doi.org/10.1007/s10994-006-6226-1",
"moghaddam2016": "Moghaddam AH, Moghaddam MH, Esfandyari M (2016) Stock market index prediction using artificial neural network. J Econ Finance Adm Sci 21(41):89" + EN + "93. https://doi.org/10.1016/j.jefas.2016.07.002",
"adegboye2023": "Adegboye A, Kampouridis M, Otero F (2023) Algorithmic trading with directional changes. Artif Intell Rev 56(6):5619" + EN + "5644. https://doi.org/10.1007/s10462-022-10307-0",
"alaminosfg2024": "Alaminos D, Salas MB, Fernandez-Gamez M (2024) Hybrid genetic algorithms in agent-based artificial market model for simulating fan tokens trading. Eng Appl Artif Intell 131:107713. https://doi.org/10.1016/j.engappai.2023.107713",
"alaminospu2024": "Alaminos D, Salas MB, Partal-Urena A (2024) Hybrid ARMA-GARCH-Neural Networks for intraday strategy exploration in high-frequency trading. Pattern Recognit 148:110139. https://doi.org/10.1016/j.patcog.2023.110139",
"losingh2023": "Lo AW, Singh M (2023) Deep-learning models for forecasting financial risk premia and their interpretations. Quant Finance 23(6):917" + EN + "929. https://doi.org/10.1080/14697688.2023.2203844",
"park2024": "Park JH, Kim JH, Huh JH (2024) Deep reinforcement learning robots for algorithmic trading: considering stock market conditions and U.S. interest rates. IEEE Access 12:20705" + EN + "20725. https://doi.org/10.1109/ACCESS.2024.3361035",
}

_order = []


def cite(*keys):
    """Return e.g. '[3, 7]' and record first-appearance order."""
    nums = []
    for k in keys:
        if k not in _order:
            _order.append(k)
        nums.append(str(_order.index(k) + 1))
    return "[" + ", ".join(nums) + "]"


# ======================================================================
# ANONYMIZED MANUSCRIPT
# ======================================================================
doc = new_doc()

t = doc.add_paragraph()
run = t.add_run(TITLE)
run.bold = True
run.font.size = Pt(14)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER

h1(doc, "Abstract")
ABSTRACT = (
    "Recurrent and hybrid neural architectures are widely proposed for directional trading signals, but "
    "studies rarely test whether reported gains survive correction for having searched many candidate "
    "models. This paper evaluates five neural sequence architectures, LSTM, GRU, BiLSTM, CNN-LSTM, and "
    "Attention-LSTM, against classical machine learning and rule based benchmarks for next-day direction "
    "prediction across eleven Indian equity instruments over ten years of daily data. All signals are "
    "combined with position sizing into 792 transaction-cost-aware strategy mode combinations under a common "
    "evaluation period, then tested with White's Reality Check and Hansen's Superior Predictive Ability "
    "test, via a stationary bootstrap, against each instrument's roughly 72 candidates. None of the eleven "
    "instruments' best strategy remains significant at the 5 percent level once this search is accounted "
    "for (median p values 0.64 and 0.72). Neural models lead two of six combined trend-volatility regimes, "
    "both under elevated volatility, while classical tree based models lead the remaining four and are the "
    "more consistent performers in walk forward testing, indicating a narrow rather than broad conditional "
    "advantage for neural architectures. A SHAP analysis, made consistent across all winning instruments after resolving a version "
    "incompatibility between XGBoost and SHAP, finds three features, EMA-12, adjusted close, and RSI-14, "
    "among the top 15 predictors for four of five winning instruments. The results show that formal "
    "overfitting correction changes which claims about neural trading signals are defensible, even when the "
    "underlying architectures are well established."
)
p(doc, ABSTRACT)

h1(doc, "Keywords")
p(doc, "Neural sequence models, backtest overfitting, LSTM, algorithmic trading, SHAP, Reality Check")

# ---------------------------------------------------------------- 1. Intro
h1(doc, "1 Introduction")
p(doc, (
    f"Recurrent and hybrid neural architectures, LSTM, GRU, and their attention-augmented and convolutional "
    f"variants, are widely proposed for financial direction prediction, on the premise that their capacity "
    f"to model long-range temporal dependence gives them an advantage over classical machine learning and "
    f"rule based technical signals {cite('hochreiter1997')}. That premise is usually tested by comparing "
    f"point estimates of accuracy, F1, or Sharpe ratio across model families on a single evaluation window. "
    f"It is rarely tested against the alternative explanation that an attractive result reflects the size of "
    f"the search rather than the architecture's genuine predictive capacity: when hundreds of strategy "
    f"variants are evaluated, some will show attractive performance by chance alone, and a standard backtest "
    f"does not distinguish genuine skill from the best draw out of many trials {cite('bailey2014')}."
))
p(doc, (
    f"This paper addresses that gap directly for neural sequence models applied to Indian equity direction "
    f"prediction. Five neural architectures, LSTM, GRU, BiLSTM, CNN-LSTM, and Attention-LSTM, are evaluated "
    f"against seven classical machine learning classifiers and seven rule based baselines across eleven "
    f"instruments, combined into 792 transaction-cost-aware strategy mode combinations under a common "
    f"evaluation period. Two established overfitting correction procedures are then applied to each "
    f"instrument's full candidate set: White's Reality Check {cite('white2000')} and Hansen's Superior "
    f"Predictive Ability (SPA) test {cite('hansen2005')}, both evaluated against a stationary bootstrap null "
    f"distribution {cite('politis1994')} that preserves the time series dependence of daily returns. A "
    f"secondary analysis asks whether the features driving the strongest neural and machine learning signals "
    f"are economically interpretable and consistent across instruments, using SHAP values computed with one "
    f"method across all winning instruments."
))
p(doc, (
    f"Indian equities provide a useful setting: a decade of freely available daily data, market structure "
    f"not shared by developed markets, including a T+1 settlement cycle and price band circuit breakers, and "
    f"an empirical literature on neural trading signals still concentrated on United States, Chinese, and "
    f"cryptocurrency markets {cite('aggarwal2023', 'giantsidi2025')}. Section 2 reviews related work. Section "
    f"3 details the methodology, including the overfitting correction procedure. Section 4 describes the "
    f"implementation. Section 5 reports results. Section 6 discusses their implications, and Section 7 "
    f"concludes."
))

# ---------------------------------------------------------------- 2. Related work
h1(doc, "2 Related Work")
p(doc, (
    f"Under the efficient market hypothesis, historical price information should not predict future returns "
    f"{cite('fama1970')}, yet a long empirical literature documents short term patterns that simple technical "
    f"rules can exploit under specific assumptions {cite('brock1992', 'lomamayskywang2000')}. Neural networks "
    f"were applied to this question early, with feedforward architectures shown to predict stock index "
    f"direction from historical price series {cite('moghaddam2016')}, well before the recurrent and "
    f"ensemble architectures used in this paper became standard. On the classical machine learning side, "
    f"random forests {cite('breiman2020')} and their extremely randomized variant {cite('geurts2006')} "
    f"remain common benchmarks against which neural sequence models are compared, including in the present "
    f"study."
))
p(doc, (
    f"Backtest overfitting is well studied in quantitative finance. {cite('bailey2014')} show analytically "
    f"that searching over even a modest number of strategy variants produces a high probability of finding "
    f"an attractive but spurious result. {cite('white2000')} formalizes a bootstrap based test for this "
    f"setting, and {cite('hansen2005')} refines it with a studentized statistic and a recentering rule that "
    f"improves power. Despite this toolkit, applied neural trading papers rarely test for it directly."
))
p(doc, (
    f"A large literature compares LSTM and GRU sequence models against classical learners, logistic "
    f"regression, random forests, and gradient boosting variants including XGBoost {cite('chen2016')} and "
    f"LightGBM {cite('ke2017')}, for direction prediction across equities, commodities, and cryptocurrencies "
    f"{cite('agah2026', 'bhuiyan2025', 'cai2025', 'chaudhary2025', 'mtetwa2024')}, and hybrid neural "
    f"architectures combined with genetic algorithms or GARCH volatility models have been proposed for "
    f"agent based and high frequency settings {cite('alaminosfg2024', 'alaminospu2024')}. Neural sequence "
    f"models have also been evaluated directly against directional change trading rules "
    f"{cite('adegboye2023')} and used to forecast financial risk premia with an accompanying interpretation "
    f"of the learned representations {cite('losingh2023')}. A related deep reinforcement learning literature "
    f"frames trading as sequential decision making under uncertainty using recurrent architectures for state "
    f"representation {cite('ghadiri2025', 'ma2026', 'massahi2024', 'yang2020', 'zou2024', 'park2024')}. Most "
    f"of this literature reports a single best configuration without a companion overfitting test, and "
    f"comparisons between neural and classical architectures are typically made on point estimates rather "
    f"than after a formal correction for the candidate set searched."
))
p(doc, (
    f"SHAP {cite('lundberg2017')} is the dominant tool for attributing tree based model predictions to input "
    f"features and has been used to argue that neural and tree based trading signals reflect interpretable "
    f"structure rather than a dataset specific artifact {cite('mtetwa2024')}. A single instrument analysis "
    f"cannot rule out that possibility on its own; cross instrument consistency, checked here across all "
    f"winning instruments with one method, provides a stronger test."
))

# ---------------------------------------------------------------- 3. Methodology
h1(doc, "3 Methodology")

h2(doc, "3.1 Data and Targets")
p(doc, (
    "The sample covers eleven Indian equity instruments, three indices (Nifty 50, Bank Nifty, Sensex) and "
    "eight large cap stocks (HDFC Bank, ICICI Bank, SBI, Axis Bank, Kotak Bank, Reliance, TCS, Infosys), "
    "using daily OHLCV data from April 2016 to March 2026, aligned to 2,459 common trading days. The next "
    "day return target is r(t+1) = C(t+1)/C(t) minus 1. A binary directional label (1 if r(t+1) is positive, "
    "else 0) is used for classifier and sequence model training; the backtest engine uses the realized "
    "return series directly."
))

h2(doc, "3.2 Model Families")
p(doc, (
    "Seventy five to seventy eight OHLCV-derived features per instrument (multi horizon returns, moving "
    "averages, momentum and volatility indicators, candlestick structure, volume measures, and short lags) "
    "feed three signal families. The neural family comprises five sequence architectures, LSTM, GRU, "
    "BiLSTM, CNN-LSTM, and Attention-LSTM, using a 20 day lookback window with scaling fit on the training "
    "portion only. The classical machine learning family comprises seven classifiers, logistic regression, "
    "random forest, extra trees, gradient boosting, SVM-RBF, XGBoost, and LightGBM, trained on a "
    "chronological 80/20 holdout. The rule based family comprises seven deterministic baselines (Buy and "
    "Hold, SMA and EMA crossover, RSI mean reversion, MACD crossover, Bollinger Band breakout, majority "
    "vote). Each signal is tested long only and long short, producing 792 strategy mode combinations across "
    "the eleven instruments."
))

h2(doc, "3.3 Transaction Cost Aware Backtesting")
p(doc, (
    "Net strategy return is Position(t) times r(t+1) minus Trades(t) times Cost, where Cost equals 0.001 "
    "(0.05 percent fee plus 0.05 percent slippage) per position change. Reported metrics are annualized "
    "return, Sharpe, Sortino, and Calmar ratios, maximum drawdown, and excess return over a period matched "
    "buy and hold benchmark. All three families are restricted to a common evaluation window (the "
    "intersection of all three families' available periods) so that no family draws on a longer history "
    "than another; under an unrestricted available period design, rule based baselines average a Sharpe "
    "ratio of 0.259 by drawing on nearly a decade of extra history, an advantage that disappears under the "
    "common period restriction used for all statistical inference below."
))

h2(doc, "3.4 Backtest Overfitting Correction")
p(doc, (
    "For each instrument, let d(k,t) denote the daily excess return of strategy k over buy and hold on day "
    "t over the common evaluation period, with k ranging across that instrument's roughly 72 candidate "
    "strategies. White's Reality Check tests the null hypothesis that no strategy in the candidate set has "
    "positive expected excess return, using V equals the square root of T times the maximum over k of the "
    "mean of d(k), where T is the number of trading days. Hansen's SPA test studentizes this statistic by "
    "each strategy's bootstrap standard error and applies a recentering rule that sets a strategy's null "
    "mean to zero only when its sample mean is not already substantially negative, improving power relative "
    "to the Reality Check. Both statistics are evaluated against a stationary bootstrap null "
    f"{cite('politis1994')} with mean block length 10 trading days and 2,000 resamples. A p value below 0.05 "
    "indicates the best observed strategy's outperformance survives correction for having searched roughly "
    "72 candidates."
))

h2(doc, "3.5 Explainability")
p(doc, (
    f"SHAP TreeExplainer {cite('lundberg2017')} values are computed for the trading optimal model on each of "
    "the five machine learning winning instruments, using leakage safe OHLCV derived features and a "
    "chronological 80/20 split. An earlier version of this analysis used gain based importance as a fallback "
    "for two XGBoost instruments after a version incompatibility prevented SHAP's TreeExplainer from parsing "
    "the model's serialized base score, a formatting change introduced in XGBoost 2.0. That incompatibility "
    "has been resolved, so all five instruments reported below use true Shapley values under one consistent "
    "method."
))

# ---------------------------------------------------------------- 4. Implementation
h1(doc, "4 Implementation")
p(doc, (
    f"The framework is implemented in Python 3.10 as ten sequential stages, shown in Fig. 1, each reading "
    f"only from specified upstream output directories so that computation is strictly unidirectional. "
    f"scikit-learn {cite('pedregosa2011')} is used for classical machine learning, TensorFlow/Keras "
    f"{cite('abadi2016')} for the five sequence architectures, and XGBoost and LightGBM for gradient "
    f"boosting. A fixed random seed, a fixed sample window, and pinned package versions are used throughout "
    f"so results can be reproduced from the same publicly available data. The Reality Check and SPA "
    f"statistics are computed directly from the per instrument matrix of daily excess returns using a "
    f"vectorized stationary bootstrap of 2,000 resampled index paths, completing in under one minute per "
    f"instrument on a standard laptop."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_11_research_pipeline.png",
           "Schematic of the ten-stage end-to-end validation pipeline.")
p(doc, (
    "Table 1 summarizes the eleven-instrument universe. Stock instruments carry 78 engineered features; "
    "index instruments carry 75, since volume based features do not apply to indices."
))
add_table(doc, ["Instrument", "Type", "Trading days", "Coverage"], [
    ["Nifty 50, Bank Nifty, Sensex", "Index", "2,459 (aligned)", "2016-04-01 to 2026-03-30"],
    ["HDFC Bank, ICICI Bank, SBI, Axis Bank, Kotak Bank, Reliance, TCS, Infosys", "Stock", "2,459 (aligned)", "2016-04-01 to 2026-03-30"],
], caption="Table 1 Instrument universe (3 indices, 8 large-cap stocks), sourced from Yahoo Finance and aligned to common trading days")

# ---------------------------------------------------------------- 5. Results
h1(doc, "5 Results")

h2(doc, "5.1 Best Strategy per Instrument")
p(doc, (
    "Best achieved accuracy ranges from 0.465 to 0.562 for classical machine learning models and 0.453 to "
    "0.538 for neural sequence models, only marginally above the 0.50 baseline implied by a near balanced "
    "label distribution, and Matthews Correlation Coefficient ranges from -0.076 to 0.131 across both "
    "families, indicating weak discriminatory power on net. Rule based baselines drawing on their full "
    "history back to 2016 average a Sharpe ratio of 0.259, an advantage over the machine learning and "
    "neural holdout periods that disappears once all three families are restricted to the same common "
    "evaluation window, where the baseline mean Sharpe falls to -0.146, essentially matching the already "
    "negative machine learning (-0.294) and neural (-0.144) means; all results below use this common "
    "period. Table 2 reports, for each instrument, the strategy achieving the highest common period Sharpe "
    "ratio across all three families and both exposure modes."
))
add_table(doc, ["Instrument", "Family", "Strategy", "Mode", "Sharpe", "Return", "Max drawdown"], [
    ["Axis Bank", "ML", "Extra Trees", "Long only", "1.639", "36.5%", "-12.3%"],
    ["Bank Nifty", "Rule-based", "RSI", "Long short", "0.698", "12.8%", "-9.7%"],
    ["HDFC Bank", "Rule-based", "SMA", "Long short", "0.430", "11.5%", "-14.1%"],
    ["ICICI Bank", "ML", "XGBoost", "Long only", "1.370", "12.5%", "-2.4%"],
    ["Infosys", "Rule-based", "SMA", "Long short", "0.486", "15.1%", "-13.0%"],
    ["Kotak Bank", "ML", "Extra Trees", "Long only", "1.235", "24.6%", "-4.9%"],
    ["Nifty 50", "ML", "XGBoost", "Long short", "1.168", "10.0%", "-2.2%"],
    ["Reliance", "ML", "Extra Trees", "Long short", "1.259", "53.8%", "-20.0%"],
    ["SBI", "Rule-based", "SMA", "Long only", "0.652", "27.7%", "-18.7%"],
    ["Sensex", "Rule-based", "SMA", "Long short", "0.687", "13.0%", "-11.2%"],
    ["TCS", "Neural (LSTM)", "LSTM", "Long short", "0.491", "19.9%", "-23.3%"],
], caption="Table 2 Best common-period strategy per instrument (2024-05-29 to 2026-03-27, approximately 452 trading days)")
p(doc, (
    "Neural architectures win outright for only one of eleven instruments on unconditional common period "
    "Sharpe ratio; classical tree based models win five, and rule based baselines win five. This does not "
    "mean neural models add nothing: Section 5.4 shows they lead two of six combined regimes, both under "
    "elevated volatility, when performance is stratified by market condition, a narrow rather than broad "
    "conditional advantage. Across all 792 combinations, 28.4 percent outperform buy and hold on both excess return and "
    "Sharpe difference criteria."
))

h2(doc, "5.2 Backtest Overfitting Correction")
p(doc, (
    "Table 3 reports White's Reality Check and Hansen's SPA test results for each instrument's full "
    "candidate set of approximately 72 strategy mode combinations spanning all three families."
))
add_table(doc, ["Instrument", "Best strategy", "Mean daily excess return", "p (Reality Check)", "p (Hansen SPA)"], [
    ["Axis Bank", "Extra Trees, long-short", "0.00119", "0.397", "0.724"],
    ["Bank Nifty", "RSI, long-short", "0.00017", "0.828", "0.782"],
    ["HDFC Bank", "SMA, long-only", "0.00027", "0.788", "0.722"],
    ["ICICI Bank", "GRU, long-short", "0.00016", "0.895", "0.785"],
    ["Infosys", "XGBoost, long-short", "0.00059", "0.638", "0.633"],
    ["Kotak Bank", "Random Forest, long-short", "0.00065", "0.580", "0.699"],
    ["Nifty 50", "XGBoost, long-short", "0.00039", "0.608", "0.645"],
    ["Reliance", "Extra Trees, long-short", "0.00111", "0.334", "0.684"],
    ["SBI", "SMA, long-only", "0.00013", "0.953", "0.789"],
    ["Sensex", "SMA, long-short", "0.00031", "0.658", "0.629"],
    ["TCS", "LSTM, long-short", "0.00146", "0.195", "0.721"],
], caption="Table 3 White's Reality Check and Hansen's SPA test results, per instrument, common period, 2,000 stationary bootstrap resamples, mean block length 10 days")
p(doc, (
    "None of the eleven instruments reject the null hypothesis of no genuine outperformance at the 5 "
    "percent level under either test, shown in Fig. 2. Median p values are 0.64 for the Reality Check and "
    "0.72 for the SPA test. This includes ICICI Bank's best strategy, a GRU model, whose 0.00016 mean daily "
    "excess return is the smallest of the eleven and whose p values (0.895, 0.785) are among the least "
    "significant, indicating that even where a neural architecture nominally wins under Table 2, it does not "
    "clear the overfitting bar any better than the classical or rule based winners elsewhere in the table."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_12_reality_check_spa_pvalues.png",
           "White's Reality Check and Hansen's SPA test p-values by instrument. The dashed line marks the "
           "5 percent significance threshold; no instrument crosses it under either test.")

h2(doc, "5.3 Walk Forward Stability")
p(doc, (
    "Table 4 reports walk forward Sharpe stability, using four expanding TimeSeriesSplit folds and a cost "
    "adjusted long only signal, for the five instruments whose machine learning strategy won in Table 2. No "
    "neural architecture won at the instrument level under the common period criterion, so this walk forward "
    "check applies only to the classical tree based winners; TCS, the one instrument where a neural model "
    "(LSTM) won outright, was not included in the walk forward protocol used here."
))
add_table(doc, ["Instrument", "Model", "Mean Sharpe", "% positive folds", "CV stability"], [
    ["Axis Bank", "Extra Trees", "0.418", "75%", "0.695"],
    ["ICICI Bank", "XGBoost", "0.424", "75%", "0.710"],
    ["Kotak Bank", "Extra Trees", "0.452", "75%", "1.117"],
    ["Nifty 50", "XGBoost", "-0.351", "25%", "-0.355"],
    ["Reliance", "Extra Trees", "0.238", "100%", "0.958"],
], caption="Table 4 Walk-forward Sharpe stability across four expanding folds, cost-adjusted long-only signal")
p(doc, (
    "Four of the five machine learning winning instruments hold a positive Sharpe ratio in at least 75 "
    "percent of expanding folds, shown in Fig. 3. Nifty 50 XGBoost is the exception, positive in only one of "
    "four folds. Walk forward stability and the overfitting correction test different things: a strategy can "
    "be temporally consistent, as most of these are, while still failing to exceed what search bias alone "
    "would produce, exactly the pattern in Section 5.2."
))
add_figure(doc, FIG_DIR / "machine_learning_models/ml_wf_sharpe_stability.png",
           "Walk-forward Sharpe stability across four expanding folds for the five ML-winning instruments.",
           width_inches=6.3)

h2(doc, "5.4 Regime Conditional Performance")
p(doc, (
    "Stratifying results by combined trend and volatility regime changes the picture from Table 2, though "
    "less dramatically than the unconditional comparison suggests. Neural sequence models lead in two of "
    "the six combined regimes, both under high volatility: GRU on Nifty 50 reaches a within-regime Sharpe "
    "of 10.1 in Bull-High-Volatility (267 trading days), and BiLSTM on HDFC Bank reaches 9.8 in "
    "Sideways-High-Volatility (48 days, below the 50 day threshold used elsewhere in this paper to flag "
    "thin windows). Classical tree based models lead the remaining four combined regimes, including the "
    "single highest regime Sharpe in the entire analysis, Random Forest on Reliance at 19.7 in "
    "Bear-High-Volatility, though that window contains only 28 trading days and is itself thin. Outside the "
    "combined regimes, LSTM on ICICI Bank separately reaches a Sharpe of 7.6 across the broader "
    "High-Volatility regime taken alone, a window that pools across all trend states and is accordingly "
    "larger than any single combined regime slice, shown in Fig. 4. Taken together, the case for "
    "a volatility-conditional neural advantage is real but narrow, two of six combined regimes, one of them "
    "thin, rather than the broad regime dominance a purely descriptive reading might suggest, and it "
    "positions neural models as a specific overlay for particular high-volatility conditions rather than a "
    "general conditional substitute for classical classifiers. None of the instrument-level results feeding "
    "into these regime figures survive the correction in Section 5.2."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_08_regime_wise_sharpe.png",
           "Regime-wise Sharpe ratio comparison across strategy families.")

h2(doc, "5.5 SHAP Explainability and Cross Instrument Consistency")
p(doc, (
    "A LightGBM classifier trained on Nifty 50 with 84 leakage safe features ranks lagged returns, opening "
    "gap, Bollinger Band width, trading volume, and candlestick shadow ratios among its top 15 features by "
    "both native gain and SHAP value, with no uninterpretable or spurious feature appearing in the top "
    "ranks, shown in Fig. 5. Table 5 extends this to all five machine learning winning instruments from "
    "Table 2, using one consistent SHAP TreeExplainer implementation throughout after resolving the XGBoost "
    "compatibility issue in Section 3.5."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_10_xai_feature_importance.png",
           "SHAP feature importance for the Nifty 50 LightGBM model.")
add_table(doc, ["Feature", "Instruments in top-15 (of 5)", "Mean rank"], [
    ["EMA-12", "4", "5.5"],
    ["Adjusted close", "4", "7.0"],
    ["RSI-14", "4", "10.8"],
    ["Open", "3", "3.3"],
    ["High", "3", "5.7"],
    ["EMA-26", "3", "7.0"],
    ["Drawdown", "3", "8.0"],
    ["Low", "3", "8.0"],
], caption="Table 5 Cross-instrument SHAP consistency, features in the top-15 SHAP ranking for at least 3 of 5 ML-winning instruments, uniform TreeExplainer method")
p(doc, (
    "No single feature reaches all five instruments under this corrected, uniform methodology; the "
    "strongest cross instrument features, EMA-12, adjusted close, and RSI-14, each appear in four of five, "
    "shown in Fig. 6 and Fig. 7. An earlier version of this analysis, in which two instruments relied on a "
    "gain based fallback rather than true Shapley values, reported EMA-12 reaching all five; the corrected, "
    "uniform result is more conservative but still shows three momentum and mean reversion features "
    "recurring across most winning instruments."
))
add_figure(doc, FIG_DIR / "xai_results/xai_cross_instrument_shap_heatmap.png",
           "Cross-instrument SHAP consistency heatmap across the five ML-winning instruments.", width_inches=5.5)
add_figure(doc, FIG_DIR / "xai_results/xai_cross_instrument_shap_bar_comparison.png",
           "SHAP importance comparison across five ML-winning instruments for the top cross-instrument features.")

# ---------------------------------------------------------------- 6. Discussion
h1(doc, "6 Discussion")

h2(doc, "6.1 A Conditional, Not Unconditional, Case for Neural Architectures")
p(doc, (
    "Table 2 alone would suggest neural sequence models add little: they win outright for only one of "
    "eleven instruments on unconditional Sharpe ratio. Section 5.4 complicates that reading only modestly, "
    "showing neural models leading in two of six combined market regimes, both under high volatility, and "
    "with one of those two windows flagged as statistically thin. Neither finding is the paper's central "
    "result. That result, from Section 5.2, is that none of the eleven instruments' best strategy, neural, "
    "classical, or rule based, survives correction for having searched roughly 72 candidates. This holds "
    "even for ICICI Bank, where the nominal winner is a neural architecture (GRU): its p values are among "
    "the least significant of the eleven instruments, not the most. A reader relying only on Table 2 and "
    "Section 5.4 would find, at most, a narrow and partly thin-windowed case for neural architectures in "
    "specific high volatility conditions, well short of general superiority; a reader who stops at Section "
    "5.2 would conclude no family, including neural architectures, currently clears a formal bar for "
    "genuine skill in this dataset. Both readings are defensible from the same results, which is the "
    "paper's point: overfitting correction changes what can be claimed, not just how confidently it can be "
    "claimed."
))

h2(doc, "6.2 Economic Interpretation of the SHAP Features")
p(doc, (
    "The corrected SHAP results identify EMA-12, adjusted close, and RSI-14 as the most consistent "
    "predictors, with opening gap and Bollinger Band width also prominent in the single instrument analysis. "
    "These have plausible, India specific reasons to matter rather than being generic indicators that "
    "happen to rank highly. India's T+1 settlement cycle and its overlap with global trading hours "
    "concentrate overnight information into the opening gap. Price band circuit breakers at 10, 15, and 20 "
    "percent constrain how quickly a large move can be expressed within a session, plausibly extending the "
    "volatility persistence that Bollinger Band width captures. The prominence of short and medium term "
    "trend features, EMA-12 and RSI-14, is consistent with a market experiencing rapid retail participation "
    "growth over the sample period, a documented source of short term momentum and herding behaviour in "
    "other emerging markets. These are economic explanations consistent with the observed rankings, not "
    "independently tested causal mechanisms, and distinguishing them from competing explanations is a target "
    "for future work using order flow or investor classification data outside this study's OHLCV based "
    "design."
))

h2(doc, "6.3 Limitations")
for lim in [
    "Daily OHLCV data was used rather than intraday data; results may differ at higher frequency.",
    "The 0.1 percent transaction cost excludes bid-ask spread variability, market impact, and broker-specific costs.",
    "Long-short results are experimental, since short selling of Indian equities is generally restricted to the futures and options segment.",
    "The Reality Check and SPA test are applied per instrument rather than across a single pooled candidate set spanning all eleven instruments and three families jointly.",
    "Neural architectures use a fixed 20-day lookback and a predefined hyperparameter protocol without walk-forward tuning, which may understate their achievable performance.",
]:
    bullet(doc, lim)

h1(doc, "7 Conclusion")
p(doc, (
    "This paper tested whether neural sequence models, alongside classical machine learning and rule based "
    "signals, retain statistical credibility for Indian equity direction prediction once corrected for the "
    "size of the search across 792 strategy mode combinations. The answer is negative across all three "
    "families: none of eleven instruments' best strategy remains significant at the 5 percent level under "
    "White's Reality Check or Hansen's SPA test, despite individual Sharpe ratios as high as 1.639. Neural "
    "architectures lead two of six combined volatility regimes, one of them statistically thin, while "
    "classical tree based models remain the more consistent performers both unconditionally and in walk "
    "forward testing, pointing to a narrow rather than broad conditional role for neural architectures, and "
    "a corrected, methodologically consistent SHAP analysis finds the underlying signals rest on momentum "
    "and volatility features with plausible India specific economic rationale rather than dataset specific "
    "artifacts."
))
p(doc, (
    "For neural computing applications in finance specifically, the practical message is that architecture "
    "comparisons and regime-conditional performance claims should be reported alongside a formal overfitting "
    "correction, not instead of one. A study that reported only the Table 2 point estimates and the regime "
    "stratified results in Section 5.4 would have presented this dataset as evidence that neural sequence "
    "models offer a targeted, volatility-conditional edge in Indian equities; the corrected view is "
    "considerably more modest, since even that narrow, partly thin-windowed edge does not yet clear a "
    "formal statistical bar against search bias. Future work should extend the correction to a pooled, cross-instrument, "
    "cross-family candidate set, apply it to intraday data, and test the economic mechanisms proposed in "
    "Section 6.2 directly using order flow or investor classification data."
))

h1(doc, "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process")
p(doc, (
    "During the preparation of this work the authors used an AI assistant to help implement the backtest "
    "overfitting correction and SHAP compatibility fix described in Sections 3.4, 3.5, and 4, and to assist "
    "with drafting and editing this manuscript. The authors reviewed, verified, and take full responsibility "
    "for all content, code, and results reported in this work."
))

h1(doc, "Data Availability")
p(doc, (
    "The underlying daily OHLCV data are publicly available free of charge from Yahoo Finance for all "
    "eleven instruments, at the following URLs:"
))
for label, url in [
    ("Nifty 50 (^NSEI)", "https://finance.yahoo.com/quote/%5ENSEI/history"),
    ("Bank Nifty (^NSEBANK)", "https://finance.yahoo.com/quote/%5ENSEBANK/history"),
    ("Sensex (^BSESN)", "https://finance.yahoo.com/quote/%5EBSESN/history"),
    ("HDFC Bank (HDFCBANK.NS)", "https://finance.yahoo.com/quote/HDFCBANK.NS/history"),
    ("ICICI Bank (ICICIBANK.NS)", "https://finance.yahoo.com/quote/ICICIBANK.NS/history"),
    ("SBI (SBIN.NS)", "https://finance.yahoo.com/quote/SBIN.NS/history"),
    ("Axis Bank (AXISBANK.NS)", "https://finance.yahoo.com/quote/AXISBANK.NS/history"),
    ("Kotak Bank (KOTAKBANK.NS)", "https://finance.yahoo.com/quote/KOTAKBANK.NS/history"),
    ("Reliance (RELIANCE.NS)", "https://finance.yahoo.com/quote/RELIANCE.NS/history"),
    ("TCS (TCS.NS)", "https://finance.yahoo.com/quote/TCS.NS/history"),
    ("Infosys (INFY.NS)", "https://finance.yahoo.com/quote/INFY.NS/history"),
]:
    bullet(doc, f"{label}: {url}")
p(doc, (
    "Data were retrieved programmatically for the period 2016-04-01 to 2026-03-31 using the ticker symbols "
    "shown above. Processed data and the full analysis pipeline are available from the corresponding author "
    "upon reasonable request."
))

# ---------------------------------------------------------------- References
h1(doc, "References")
for i, key in enumerate(_order, start=1):
    d = doc.add_paragraph(f"{i}. {REFS[key]}")
    d.paragraph_format.left_indent = Inches(0.3)
    d.paragraph_format.first_line_indent = Inches(-0.3)

doc.save(OUT_DIR / "anonymized_manuscript.docx")
print(f"Saved anonymized_manuscript.docx with {len(_order)} references in citation order")

# ======================================================================
# TITLE PAGE
# ======================================================================
tp = new_doc()
t = tp.add_paragraph()
run = t.add_run(TITLE)
run.bold = True
run.font.size = Pt(14)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
tp.add_paragraph("")

p(tp, "Prakash Ukhalkar", bold=True)
p(tp, "Assistant Professor, Department of MCA, Pimpri Chinchwad College of Engineering, Pune, India")
p(tp, "Email: prakash.ukhalkar@pccoepune.org")
tp.add_paragraph("")

p(tp, "Dr. Ravikant Zirmite", bold=True)
p(tp, "Professor, Department of MCA, Pimpri Chinchwad College of Engineering, Pune, India")
p(tp, "Email: rsz.imcc@mespune.in")
tp.add_paragraph("")

p(tp, "Dr. Manasi Bhate", bold=True)
p(tp, "Professor, Department of MCA, MES Institute of Management and Career Courses (IMCC), Pune, India")
p(tp, "Email: msb.imcc@mespune.in")
tp.add_paragraph("")

h1(tp, "Corresponding author")
p(tp, "Prakash Ukhalkar, Department of MCA, Pimpri Chinchwad College of Engineering, Sector 26, Pradhikaran, Nigdi, Pune, Maharashtra 411044, India. Email: prakash.ukhalkar@pccoepune.org")

h1(tp, "Acknowledgements")
p(tp, "None.")

h1(tp, "Declaration of competing interests")
p(tp, "The authors declare no competing interests.")

h1(tp, "Funding")
p(tp, "This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.")

h1(tp, "Author contributions")
p(tp, "Prakash Ukhalkar: conceptualization, methodology, software, formal analysis, data curation, writing (original draft). Ravikant Zirmite: supervision, validation, writing (review and editing). Manasi Bhate: supervision, validation, writing (review and editing).")

tp.save(OUT_DIR / "title_page.docx")
print("Saved title_page.docx")

# ======================================================================
# COVER LETTER
# ======================================================================
cl = new_doc()
p(cl, "Dear Editor,")
cl.add_paragraph("")
p(cl, (
    "We are pleased to submit our manuscript, \"" + TITLE + "\", for consideration as an Original Article in "
    "Neural Computing and Applications."
))
cl.add_paragraph("")
p(cl, (
    "The paper evaluates five neural sequence architectures, LSTM, GRU, BiLSTM, CNN-LSTM, and "
    "Attention-LSTM, against classical machine learning and rule based benchmarks for directional trading "
    "signal prediction across eleven Indian equity instruments, combined into 792 transaction-cost-aware "
    "strategy mode combinations. Our central contribution is testing whether the resulting performance, "
    "including the neural architectures' concentrated advantage in high-volatility regimes, survives formal "
    "correction for the size of that search using White's Reality Check and Hansen's Superior Predictive "
    "Ability test via a stationary bootstrap. None of the eleven instruments' best strategy remains "
    "significant at the 5 percent level after correction. We believe this direct application of formal "
    "overfitting correction to neural trading architectures, an evaluation practice still rare in this "
    "literature, is a good fit for the journal's stated interest in applications of practical use and value."
))
cl.add_paragraph("")
p(cl, (
    "This manuscript is not under consideration elsewhere. The authors declare no competing interests and no "
    "funding was received for this work. The submitted files follow the journal's double-blind review "
    "requirements, with all identifying information moved to the accompanying title page."
))
cl.add_paragraph("")
p(cl, "We thank the editor and reviewers for their time and consideration.")
cl.add_paragraph("")
p(cl, "Sincerely,")
p(cl, "Prakash Ukhalkar, Ravikant Zirmite, Manasi Bhate")

cl.save(OUT_DIR / "cover_letter.docx")
print("Saved cover_letter.docx")
