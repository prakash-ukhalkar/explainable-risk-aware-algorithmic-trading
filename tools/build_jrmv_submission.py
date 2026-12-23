# -*- coding: utf-8 -*-
"""
Builds the Journal of Risk Model Validation submission package:
  submission/jrmv/anonymized_manuscript.docx
  submission/jrmv/title_page.docx
  submission/jrmv/cover_letter.docx

Content is reframed around the backtest-overfitting-correction (White's Reality
Check / Hansen's SPA) and corrected cross-instrument SHAP results produced in
notebooks/09 and notebooks/10 this session. No em dashes are used anywhere;
ranges use en dashes as in the original manuscript's own convention.
"""
import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from pathlib import Path

OUT_DIR = Path("submission/jrmv")
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR = Path("reports/figures")

EN = "–"  # en dash, used for ranges only, never as a parenthetical break

_fig_counter = {"n": 0}


def add_figure(d, path, caption, width_inches=6.0):
    _fig_counter["n"] += 1
    n = _fig_counter["n"]
    d.add_picture(str(path), width=Inches(width_inches))
    last_para = d.paragraphs[-1]
    last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = d.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(f"Fig. {n}. {caption}")
    run.italic = True
    run.font.size = Pt(10)
    return n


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


# ======================================================================
# ANONYMIZED MANUSCRIPT
# ======================================================================
doc = new_doc()

TITLE = "Backtest Overfitting Correction for Machine Learning Trading Signals: Evidence from Indian Equity Markets"

t = doc.add_paragraph()
run = t.add_run(TITLE)
run.bold = True
run.font.size = Pt(14)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER

h1(doc, "Abstract")
ABSTRACT = (
    "Machine learning trading studies often search many strategy variants and report only the best result, "
    "which inflates apparent skill through data snooping. This paper tests whether such results survive "
    "correction for that bias. Using ten years of daily OHLCV data for eleven Indian equity instruments, we "
    "build 792 strategy mode combinations spanning rule based, machine learning, and deep learning signals "
    "under a common holdout period and a uniform transaction cost, then apply White's Reality Check and "
    "Hansen's Superior Predictive Ability test to each instrument's roughly 72 candidate strategies via a "
    "stationary bootstrap. None of the eleven instruments' best strategy remains significant at the 5 percent "
    "level once this search is accounted for (median p-values 0.64 and 0.72). Point estimates show 28.4 "
    "percent of combinations beating buy and hold risk adjusted, and tree based models remain the most "
    "temporally stable in walk forward testing, but neither survives the overfitting correction as "
    "distinguishable skill. A corrected SHAP analysis, run across all five winning instruments after "
    "resolving an XGBoost and SHAP conflict, finds three features, EMA-12, adjusted close, and RSI-14, among "
    "the top 15 predictors for four of five instruments. The results show how validation testing changes the "
    "reading of a favourable backtest."
)
p(doc, ABSTRACT)

h1(doc, "Key messages")
for msg in [
    "792 ML, DL, and rule based strategies tested across 11 Indian equity instruments.",
    "Reality Check and Hansen's SPA test: no strategy survives correction for search bias.",
    "Common period design removes the look back bias that skews family comparisons.",
    "Corrected SHAP results show interpretable signals in most winning instruments.",
]:
    bullet(doc, msg)

h1(doc, "Keywords")
p(doc, "Backtest overfitting; model validation; Reality Check; Superior Predictive Ability; algorithmic trading; explainable AI")

# ---------------------------------------------------------------- 1. Intro
h1(doc, "1. Introduction")
p(doc, (
    "A machine learning trading study that tests many strategy variants and reports the best one faces a "
    "structural risk unrelated to whether the underlying signal is real. When 792 strategy mode combinations "
    "are evaluated, some will show attractive Sharpe ratios by chance alone, and nothing in a standard backtest "
    "distinguishes genuine predictive skill from the best draw out of many trials (Bailey et al., 2014). This "
    "problem, commonly called backtest overfitting or data snooping, is well known in the quantitative finance "
    "literature but is rarely tested for directly in applied machine learning trading papers, most of which "
    "report point estimates of Sharpe ratio or return without asking whether those estimates would survive "
    "a correction for the number of strategies searched."
))
p(doc, (
    "This paper treats that question as the central object of study rather than an afterthought. We build a "
    "ten year, eleven instrument, transaction cost aware backtesting framework spanning rule based, machine "
    "learning, and deep learning trading signals for Indian equities, then apply two established overfitting "
    "correction procedures, White's Reality Check (White, 2000) and Hansen's Superior Predictive Ability (SPA) "
    "test (Hansen, 2005), to determine whether the best strategy identified for each instrument remains "
    "statistically distinguishable from noise once the size of the search is taken into account. Both tests "
    "use a stationary bootstrap (Politis & Romano, 1994) to preserve the time series dependence of daily "
    "returns while resampling under the null hypothesis of no genuine outperformance."
))
p(doc, (
    "Four methodological gaps motivate the design choices behind the framework. First, rule based and model "
    "based strategies are typically evaluated over different historical windows, which lets rule based "
    "baselines draw on years of additional history unavailable to the machine learning holdout set, biasing "
    "family comparisons. Second, classification metrics such as accuracy or F1 are frequently reported without "
    "translation into cost adjusted trading performance, leaving the practical relevance of a model's accuracy "
    "advantage unclear. Third, market regime is rarely used to stratify results, which obscures whether a "
    "strategy's edge is general or confined to a specific volatility or trend condition. Fourth, and most "
    "directly relevant here, the number of strategies searched is rarely reported alongside performance, so "
    "readers cannot judge whether a headline Sharpe ratio reflects genuine skill or the best of many draws."
))
p(doc, (
    "The remainder of the paper is organized as follows. Section 2 reviews the relevant literature. Section 3 "
    "maps research gaps to design decisions. Section 4 details the methodology, including the overfitting "
    "correction procedure. Section 5 describes the implementation. Section 6 reports results. Section 7 "
    "discusses their implications, and Section 8 concludes."
))

# ---------------------------------------------------------------- 2. Lit review
h1(doc, "2. Literature Review")
p(doc, (
    "Backtest overfitting is a long standing concern in quantitative finance. Bailey et al. (2014) show "
    "analytically that searching over even a modest number of strategy variants produces a high probability "
    "of finding an attractive but spurious Sharpe ratio, and argue that any study reporting a best of many "
    "result without correction risks presenting noise as skill. White (2000) formalizes a bootstrap based test, "
    "the Reality Check, for exactly this setting, and Hansen (2005) refines it with a studentized statistic "
    "and a recentering rule that improves power by down weighting clearly inferior benchmarks. Despite this "
    "established toolkit, the great majority of applied machine learning trading papers do not apply either "
    "test, including several reviewed below."
))
p(doc, (
    "A large body of supervised learning work compares logistic regression, random forests, gradient boosting "
    "variants including XGBoost (Chen & Guestrin, 2016) and LightGBM (Ke et al., 2017), support vector "
    "machines, and sequence models such as LSTM (Hochreiter & Schmidhuber, 1997) and GRU for direction "
    "prediction across equities, commodities, and cryptocurrencies (Agah et al., 2026; Alaminos, Salas, & "
    "Partal-Urena, 2024; Bhuiyan et al., 2025; Cai, 2025; Chaudhary, 2025; Mtetwa et al., 2024). A related "
    "deep reinforcement learning literature frames trading as sequential decision making "
    "under uncertainty and explores risk sensitive reward shaping, double Q learning, and multi agent designs "
    "(Adegboye et al., 2023; Ghadiri & Hajizadeh, 2025; Ma et al., 2026; Massahi & Mahootchi, 2024; H. Yang et "
    "al., 2020; Zou et al., 2024). Most of these studies report classification or return metrics computed on "
    "a single best configuration without a companion overfitting test, which is the gap this paper addresses "
    "directly rather than as a stated limitation."
))
p(doc, (
    "Explainability is a second recurring theme. SHAP (Lundberg & Lee, 2017) has become the dominant tool for "
    "attributing tree based model predictions to input features, and several trading studies use it to argue "
    "that a model's signal reflects economically interpretable structure rather than a coincidental artifact "
    "of one dataset (Mtetwa et al., 2024). A single instrument SHAP analysis cannot rule out that possibility "
    "on its own, since the same explanation could describe a pattern specific to that instrument's price "
    "history. Cross instrument consistency, checked here across all winning instruments using a uniform "
    "explanation method, provides a stronger test."
))
p(doc, (
    "A third theme concerns market microstructure and regime dependence. Studies of volatility clustering, "
    "liquidity, and regime switching argue that a strategy's apparent edge often varies sharply with market "
    "conditions rather than holding uniformly (Alaminos, Salas, & Fernandez-Gamez, 2024; Hawaldar et al., "
    "2026; Liang et al., 2020; Thavaneswaran et al., 2020). This motivates stratifying backtest results by "
    "trend and volatility regime rather than reporting a single aggregate figure, though regime conditional "
    "results carry their own small sample caveats when a regime window contains few trading days."
))
p(doc, (
    "Finally, most of the empirical machine learning trading literature concentrates on United States, "
    "Chinese, and cryptocurrency markets, leaving emerging markets comparatively underexamined despite "
    "structural features, such as circuit breakers, a T plus 1 settlement cycle, and restricted equity short "
    "selling, that plausibly affect how well developed market findings transfer (Aggarwal et al., 2023; "
    "Giantsidi & Tarantola, 2025). Applying a validation heavy framework to Indian equities extends the "
    "overfitting correction literature, which has been developed and applied mainly to United States and "
    "commodity futures data, to a market with different microstructure constraints."
))

# ---------------------------------------------------------------- 3. Gaps table
h1(doc, "3. Research Gaps and Motivation")
p(doc, "Table 1 maps five gaps identified from the literature to specific design decisions in this framework.")
add_table(doc, ["#", "Research gap", "Design decision"], [
    ["G1", "Rule based and model based strategies evaluated over different historical windows.",
     "Common period restriction applied to all three signal families (Sections 4.5, 6.2)."],
    ["G2", "Performance metrics reported without a correction for the number of strategies searched.",
     "White's Reality Check and Hansen's SPA test applied per instrument across its full candidate set (Sections 4.6, 6.4)."],
    ["G3", "Classification metrics reported without translation into cost adjusted trading outcomes.",
     "All signals evaluated through a unified cost aware backtesting engine yielding Sharpe, Sortino, Calmar, and maximum drawdown (Section 4.5)."],
    ["G4", "Market regime variation ignored in performance evaluation.",
     "Six combined trend by volatility regimes defined; performance stratified by regime throughout (Sections 4.3, 6.6)."],
    ["G5", "Single instrument explainability studies cannot rule out instrument specific artifacts.",
     "SHAP applied consistently across all five ML winning instruments using a single explanation method (Sections 4.7, 6.8)."],
], caption="Table 1. Research gaps and corresponding design decisions.")
p(doc, (
    "The combination of G1 and G2 is the paper's central methodological contribution. A common period design "
    "alone removes the look back bias in G1, but does not by itself address G2: even under a common period, "
    "the best of 72 strategies per instrument can still look attractive by chance. Only an explicit overfitting "
    "correction, applied after the common period restriction, closes both gaps together."
))

# ---------------------------------------------------------------- 4. Methodology
h1(doc, "4. Methodology")
p(doc, "The framework proceeds through ten reproducible stages, implemented as sequential notebooks with no backward dependencies, shown schematically in Fig. 1.")
add_figure(doc, FIG_DIR / "final_results/paper_fig_11_research_pipeline.png",
           "Schematic of the ten-stage end-to-end algorithmic trading validation pipeline.")

h2(doc, "4.1 Data Representation and Return Targets")
p(doc, (
    "Each instrument's daily OHLCV series runs from April 2016 to March 2026 (2,459 aligned trading days). "
    "The next day return target is r(t+1) = C(t+1) / C(t) - 1, where C(t) is the closing price at time t. "
    "Three target types are derived: a binary directional label (1 if r(t+1) > 0, else 0), a three class "
    "Buy/Hold/Sell label using a 0.25 percent threshold, and a volatility adjusted variant using a rolling "
    "20 day standard deviation threshold. Classifiers are trained on the directional label; the backtest "
    "engine uses the realized return series directly."
))

h2(doc, "4.2 Feature Engineering")
p(doc, "Seventy five to seventy eight features per instrument are derived from OHLCV data only, so no feature can leak next day information:")
for b in [
    "Return based: single day and multiday percentage and log returns over 2, 3, 5, 10, and 20 day horizons.",
    "Trend based: SMA-10/20/50 and EMA-10/20 with close to moving average ratios.",
    "Momentum based: MACD and signal line, RSI-14, ROC-5, ROC-10.",
    "Volatility based: rolling standard deviation (5, 10, 20 day), true range, ATR-14.",
    "Bollinger Band width and percent-B position.",
    "Candlestick structure: body size, upper and lower shadow ratio, opening gap.",
    "Volume based (stocks only): volume ratio, on balance volume, volume return correlation.",
    "Lag features (1 to 5 days) of selected returns and volatility measures.",
]:
    bullet(doc, b)
p(doc, "Rolling windows remove the earliest rows, leaving a mean retention rate of 91.9 percent per instrument and roughly 2,258 to 2,260 usable rows.")

h2(doc, "4.3 Market Regime Classification")
p(doc, (
    "Trend regime uses the 50 day SMA: Bull when the close exceeds it by at least 1 percent, Bear when the "
    "close falls short by more than 1 percent, Sideways otherwise. Volatility regime uses the 20 day rolling "
    "standard deviation, split at its 70th historical percentile into High and Normal volatility. Combining "
    "the two yields six regimes, for example Bull-High-Volatility."
))

h2(doc, "4.4 Model Families and Signal Universe")
p(doc, (
    "Three signal families are compared under identical conditions. Rule based baselines comprise Buy and "
    "Hold, SMA crossover (10/50), EMA crossover (10/50), RSI mean reversion, MACD crossover, Bollinger Band "
    "breakout, and a majority vote across the preceding five. Machine learning classifiers are logistic "
    "regression, random forest, extra trees, gradient boosting, SVM-RBF, XGBoost, and LightGBM, trained on "
    "leakage safe features with a chronological 80/20 holdout and five fold TimeSeriesSplit for walk forward "
    "validation. Deep learning models are LSTM, GRU, BiLSTM, CNN-LSTM, and Attention-LSTM, using a 20 day "
    "lookback window with scaling fit on the training portion only. Each of the resulting signals is tested "
    "in both long only and long short exposure, producing 792 strategy mode combinations across the eleven "
    "instruments (approximately 72 per instrument)."
))

h2(doc, "4.5 Transaction Cost Aware Backtesting")
p(doc, (
    "Net strategy return is R(net,t) = Position(t) x r(t+1) - Trades(t) x Cost, where Cost = 0.001 (0.05 "
    "percent transaction fee plus 0.05 percent slippage) per position change. Long only exposure replaces "
    "short signals with cash; long short exposure allows -1 positions. Reported metrics are annualized return, "
    "Sharpe, Sortino, and Calmar ratios, maximum drawdown, profit factor, win rate, and excess return over a "
    "period matched buy and hold benchmark. Two evaluation windows are compared: the available period, in "
    "which rule based baselines use their full history back to 2016 while machine learning and deep learning "
    "signals are restricted to their holdout period, and the common period, in which all three families are "
    "restricted to the same window. All statistical inference in Section 6 uses the common period."
))

h2(doc, "4.6 Backtest Overfitting Correction")
p(doc, (
    "For each instrument, let d(k,t) denote the daily excess return of strategy k over buy and hold on day t, "
    "computed over the common evaluation period, with k ranging across that instrument's full set of roughly "
    "72 candidate strategy mode combinations. White's Reality Check tests the null hypothesis that no strategy "
    "in the candidate set has positive expected excess return, using the statistic V = sqrt(T) x max(k) "
    "mean(d(k)), where T is the number of trading days. Hansen's SPA test studentizes this statistic by each "
    "strategy's bootstrap standard error and applies a recentering rule that sets a strategy's null mean to "
    "zero only when its sample mean is not already substantially negative, which improves power relative to "
    "the Reality Check by preventing clearly poor strategies from inflating the bootstrap null distribution "
    "(Hansen, 2005)."
))
p(doc, (
    "Both statistics are evaluated against a null distribution generated by a stationary bootstrap (Politis & "
    "Romano, 1994) with mean block length 10 trading days and 2,000 resamples, which preserves the "
    "autocorrelation structure of daily returns while resampling under the null. A p-value below 0.05 "
    "indicates that the best observed strategy's outperformance survives correction for having searched "
    "roughly 72 candidates; a p-value at or above 0.05 indicates that the observed outperformance is "
    "consistent with search bias alone."
))

h2(doc, "4.7 Explainability Strategy")
p(doc, (
    "SHAP TreeExplainer (Lundberg & Lee, 2017) values are computed for the trading optimal model on each of "
    "the five ML winning instruments (the instrument-model pairs producing the highest common period Sharpe "
    "ratio among machine learning signals), using leakage safe OHLCV derived features and a chronological "
    "80/20 split. An initial version of this analysis fell back to native gain based feature importance for "
    "two XGBoost instruments after a version incompatibility prevented TreeExplainer from parsing the "
    "model's serialized base score. That incompatibility, traced to a formatting change in XGBoost's model "
    "export beginning at version 2.0, has been resolved (Section 5.4), so all five instruments in the results "
    "reported here use true Shapley values under a single, consistent method."
))

# ---------------------------------------------------------------- 5. Implementation
h1(doc, "5. Implementation")
p(doc, (
    "The framework is implemented in Python 3.10 across ten sequential Jupyter notebooks, each reading only "
    "from specified upstream output directories so that computation is strictly unidirectional. Core "
    "libraries are pandas and NumPy for data handling, scikit-learn (Pedregosa et al., 2011) for classical "
    "machine learning, TensorFlow/Keras (Abadi et al., 2016) for sequence models, and XGBoost (Chen & "
    "Guestrin, 2016) and LightGBM (Ke et al., 2017) for gradient boosting."
))

h2(doc, "5.1 Instrument Universe")
add_table(doc, ["Instrument", "Type", "Trading days", "Coverage"], [
    ["Nifty 50, Bank Nifty, Sensex", "Index", "2,459 (aligned)", "2016-04-01 to 2026-03-30"],
    ["HDFC Bank, ICICI Bank, SBI, Axis Bank, Kotak Bank, Reliance, TCS, Infosys", "Stock", "2,459 (aligned)", "2016-04-01 to 2026-03-30"],
], caption="Table 2. Instrument universe (3 indices, 8 large-cap stocks), sourced from Yahoo Finance and aligned to common trading days.")
p(doc, "Stock instruments carry 78 engineered features; index instruments carry 75, since volume based features do not apply to indices.")

h2(doc, "5.2 Reproducibility Provisions")
for b in [
    "A fixed random seed (42) across all model training, including TensorFlow.",
    "A fixed temporal window with defined start and end dates.",
    "Timestamped, staged intermediate outputs at each pipeline step.",
    "Pinned package versions recorded for the full software environment.",
]:
    bullet(doc, b)
p(doc, "Any researcher with Yahoo Finance access and a standard scientific Python environment can rerun all ten notebooks sequentially.")

h2(doc, "5.3 Backtest Overfitting Correction Implementation")
p(doc, (
    "The Reality Check and SPA statistics described in Section 4.6 are implemented directly on the per "
    "instrument matrix of daily excess returns produced by the backtesting engine, using a vectorized "
    "stationary bootstrap that draws 2,000 resampled index paths per instrument. The procedure requires no "
    "external statistical package beyond NumPy and pandas, and completes in under one minute per instrument "
    "on a standard laptop."
))

h2(doc, "5.4 Resolving the XGBoost and SHAP Compatibility Issue")
p(doc, (
    "XGBoost versions from 2.0 onward serialize a fitted model's base score as a bracketed string inside its "
    "binary model dump rather than as a plain floating point value. SHAP's TreeExplainer parses that field "
    "with a direct float conversion and raises an error when it encounters the bracketed format. The fix "
    "applied here intercepts the model deserialization step, strips the bracket characters before SHAP reads "
    "the base score, and otherwise leaves the model and the SHAP computation unchanged. This restores full "
    "Shapley value support for XGBoost models under current library versions, in place of the gain based "
    "importance fallback used in an earlier version of this analysis."
))

# ---------------------------------------------------------------- 6. Results
h1(doc, "6. Results")

h2(doc, "6.1 Classification Performance")
p(doc, (
    "Best achieved accuracy across instruments ranges from 0.465 to 0.562 for machine learning models and "
    "0.453 to 0.538 for deep learning models, only marginally above the 0.50 baseline implied by a near "
    "balanced label distribution. Matthews Correlation Coefficient ranges from -0.076 to 0.131, indicating "
    "weak discriminatory power on net. These figures motivate treating classification accuracy as a necessary "
    "but insufficient basis for judging a signal's economic value, and support evaluating every model through "
    "the cost aware backtest described in Section 4.5 rather than through classification metrics alone. "
    "Fig. 2 shows the top-20 F1 scores achieved across all instruments and model types on the chronological "
    "holdout set."
))
add_figure(doc, FIG_DIR / "machine_learning_models/ml_top20_f1_score.png",
           "Top-20 machine learning strategy F1 scores across all instruments and model types, chronological holdout test set.")

h2(doc, "6.2 Common Period vs. Available Period")
add_table(doc, ["Comparison", "Family", "N", "Mean Sharpe", "Best Sharpe", "Best instrument"], [
    ["Available period", "Baseline", "176", "0.259", "1.179", "Nifty 50"],
    ["Available period", "ML", "352", "-0.294", "1.639", "Axis Bank"],
    ["Available period", "DL", "264", "-0.144", "1.021", "Reliance"],
    ["Common period", "Baseline", "176", "-0.146", "0.698", "Bank Nifty"],
    ["Common period", "ML", "352", "-0.294", "1.639", "Axis Bank"],
    ["Common period", "DL", "264", "-0.144", "1.021", "Reliance"],
], caption="Table 3. Source family performance under available period and common period evaluation.")
p(doc, (
    f"Under the available period design, rule based baselines average a Sharpe ratio of 0.259, drawing on "
    f"nearly a decade of history unavailable to the machine learning holdout set. Restricting all three "
    f"families to the same window removes that advantage entirely: the baseline mean Sharpe falls to -0.146, "
    f"essentially matching the already negative ML and DL means. This single restriction is enough to reverse "
    f"the naive conclusion that rule based strategies are broadly competitive with learned models, as shown "
    f"in Fig. 3."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_04_avg_sharpe_by_source_type.png",
           "Mean common-period Sharpe ratio by strategy family (baseline, ML, DL) across all 792 strategy-mode combinations.")

h2(doc, "6.3 Best Strategy per Instrument")
add_table(doc, ["Instrument", "Family", "Strategy", "Mode", "Sharpe", "Return", "Max drawdown"], [
    ["Axis Bank", "ML", "Extra Trees", "Long only", "1.639", "36.5%", "-12.3%"],
    ["Bank Nifty", "Baseline", "RSI", "Long short", "0.698", "12.8%", "-9.7%"],
    ["HDFC Bank", "Baseline", "SMA", "Long short", "0.430", "11.5%", "-14.1%"],
    ["ICICI Bank", "ML", "XGBoost", "Long only", "1.370", "12.5%", "-2.4%"],
    ["Infosys", "Baseline", "SMA", "Long short", "0.486", "15.1%", "-13.0%"],
    ["Kotak Bank", "ML", "Extra Trees", "Long only", "1.235", "24.6%", "-4.9%"],
    ["Nifty 50", "ML", "XGBoost", "Long short", "1.168", "10.0%", "-2.2%"],
    ["Reliance", "ML", "Extra Trees", "Long short", "1.259", "53.8%", "-20.0%"],
    ["SBI", "Baseline", "SMA", "Long only", "0.652", "27.7%", "-18.7%"],
    ["Sensex", "Baseline", "SMA", "Long short", "0.687", "13.0%", "-11.2%"],
    ["TCS", "DL", "LSTM", "Long short", "0.491", "19.9%", "-23.3%"],
], caption="Table 4. Best common period strategy per instrument (2024-05-29 to 2026-03-27, approximately 452 trading days).")
p(doc, (
    "Five instruments select a machine learning strategy, five select a rule based baseline, and one selects "
    "a deep learning model, a mixed outcome that already cautions against assuming more complex models "
    "dominate, as Fig. 4 illustrates. Section 6.4 asks a stricter question of this same table: does any of "
    "these eleven point estimates remain distinguishable from noise once the number of strategies searched "
    "per instrument is taken into account."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_06_best_strategy_per_instrument.png",
           "Best common-period Sharpe ratio per instrument by strategy family.")

h2(doc, "6.4 Backtest Overfitting Correction: White's Reality Check and Hansen's SPA Test")
p(doc, (
    "Table 5 reports White's Reality Check and Hansen's SPA test results for each instrument's full candidate "
    "set of approximately 72 strategy mode combinations, applied to the daily excess return series over buy "
    "and hold across the common evaluation period, using the stationary bootstrap procedure described in "
    "Section 4.6."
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
], caption="Table 5. White's Reality Check and Hansen's SPA test results, per instrument, common period, 2,000 stationary bootstrap resamples, mean block length 10 days.")
p(doc, (
    "None of the eleven instruments reject the null hypothesis of no genuine outperformance at the 5 percent "
    "level under either test. Median p-values are 0.64 for the Reality Check and 0.72 for the SPA test. Even "
    "the two instruments with the lowest, most favourable p-values, TCS (0.195) and Reliance (0.334), remain "
    "well short of conventional significance thresholds. This result holds despite Table 4 showing individual "
    "Sharpe ratios as high as 1.639: once the roughly 72 strategy mode combinations searched per instrument "
    "are accounted for, none of the observed best case outperformance is statistically distinguishable from "
    "what a stationary bootstrap null generates by chance, as Fig. 5 shows across all eleven instruments."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_12_reality_check_spa_pvalues.png",
           "White's Reality Check and Hansen's SPA test p-values by instrument. The dashed line marks the "
           "5 percent significance threshold; no instrument crosses it under either test.")

h2(doc, "6.5 Walk Forward Sharpe Stability")
add_table(doc, ["Instrument", "Model", "Mean Sharpe", "% positive folds", "CV stability"], [
    ["Axis Bank", "Extra Trees", "0.418", "75%", "0.695"],
    ["ICICI Bank", "XGBoost", "0.424", "75%", "0.710"],
    ["Kotak Bank", "Extra Trees", "0.452", "75%", "1.117"],
    ["Nifty 50", "XGBoost", "-0.351", "25%", "-0.355"],
    ["Reliance", "Extra Trees", "0.238", "100%", "0.958"],
], caption="Table 6. Walk forward Sharpe stability across four expanding TimeSeriesSplit folds, cost adjusted long-only signal, for the five ML winning instruments identified in Table 4.")
p(doc, (
    "Four of the five ML winning instruments hold a positive Sharpe ratio in at least 75 percent of expanding "
    "folds, with Reliance positive in all four, shown in Fig. 6. Nifty 50 XGBoost is the exception, positive "
    "in only one of four folds and carrying a negative mean Sharpe, which flags it as a common period winner "
    "that does not hold up under walk forward testing. This is a distinct check from Section 6.4: walk "
    "forward stability asks whether a strategy's performance is consistent over time, while the Reality "
    "Check and SPA test ask whether the level of that performance exceeds what search bias alone would "
    "produce. A strategy can be temporally stable, as four of these five are, while still failing to clear "
    "the overfitting correction, which is exactly the pattern observed here."
))
add_figure(doc, FIG_DIR / "machine_learning_models/ml_wf_sharpe_stability.png",
           "Walk-forward Sharpe stability across four expanding folds for the five ML-winning instruments.",
           width_inches=6.3)

h2(doc, "6.6 Buy and Hold Outperformance and Regime Stratification")
p(doc, (
    "Across all 792 combinations, 225, or 28.4 percent, outperform buy and hold on both excess return and "
    "Sharpe difference criteria, as shown in Fig. 7. The largest single excess return is 71.7 percentage "
    "points (Axis Bank Extra Trees, long-short). Regime stratified results (Fig. 8) show tree based models "
    "leading in Bear and Sideways trend regimes, for example LightGBM on Kotak Bank reaching a within regime "
    "Sharpe of 7.2 in Bear conditions, while deep learning models lead in combined high volatility regimes, "
    "for example GRU on Nifty 50 reaching 10.1 in Bull-High-Volatility conditions. Regime specific Sharpe "
    "ratios of this magnitude should be read cautiously: several of these regime windows contain fewer than "
    "50 trading days, and none of the instrument level results they draw from survive the overfitting "
    "correction in Section 6.4."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_07_excess_return_over_buyhold.png",
           "Distribution of excess return over buy-and-hold across the 792 evaluated strategy-mode combinations.")
add_figure(doc, FIG_DIR / "final_results/paper_fig_08_regime_wise_sharpe.png",
           "Regime-wise Sharpe ratio comparison across strategy families.")

h2(doc, "6.7 Cross Family Statistical Comparison")
add_table(doc, ["Comparison", "Mean A", "Mean B", "Wilcoxon p (one sided)", "Significant at 0.05"], [
    ["ML vs. Baseline", "0.617", "0.432", "0.232", "No"],
    ["DL vs. Baseline", "0.416", "0.432", "0.584", "No"],
    ["ML vs. DL", "0.617", "0.416", "0.139", "No"],
], caption="Table 7. Wilcoxon signed-rank test on best per-instrument common-period Sharpe ratios (n = 11).")
p(doc, (
    "No pairwise family comparison reaches significance at the 5 percent level, consistent with the small n "
    "of eleven instruments and the wide variance of individual instrument Sharpe ratios. Bootstrapped 95 "
    "percent confidence intervals on mean Sharpe by family overlap substantially (baseline 0.22 to 0.60, ML "
    "0.21 to 1.03, DL 0.23 to 0.61), reinforcing that this dataset cannot statistically distinguish one family "
    "as superior overall, a separate conclusion from, but directionally consistent with, the instrument level "
    "overfitting result in Section 6.4."
))

h2(doc, "6.8 SHAP Explainability and Cross Instrument Consistency")
p(doc, (
    "A LightGBM classifier trained on Nifty 50 with 84 leakage safe features ranks lagged returns (1, 2, 3, 5, "
    "and 10 day), opening gap, Bollinger Band width, trading volume, and candlestick shadow ratios among its "
    "top 15 features by both native gain and SHAP value. All of these carry a direct economic reading: "
    "short term momentum persistence, overnight information arrival, and volatility structure, with no "
    "uninterpretable or spurious feature appearing in the top ranks, as Fig. 9 shows."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_10_xai_feature_importance.png",
           "SHAP feature importance for the Nifty 50 LightGBM model.")
p(doc, (
    "Table 8 extends this single instrument analysis across all five ML winning instruments from Table 4, "
    "using a single, consistent SHAP TreeExplainer implementation for all five after resolving the XGBoost "
    "compatibility issue described in Section 5.4."
))
add_table(doc, ["Feature", "Instruments in top-15 (of 5)", "Mean rank"], [
    ["EMA-12", "4", "5.5"],
    ["Adjusted close", "4", "7.0"],
    ["RSI-14", "4", "10.8"],
    ["Open", "3", "3.3"],
    ["High", "3", "5.7"],
    ["EMA-26", "3", "7.0"],
    ["Drawdown", "3", "8.0"],
    ["Low", "3", "8.0"],
], caption="Table 8. Cross-instrument SHAP consistency, features in the top-15 SHAP ranking for at least 3 of 5 ML-winning instruments, uniform TreeExplainer method.")
p(doc, (
    "No single feature reaches all five instruments under the corrected, uniform methodology. The strongest "
    "cross instrument features, EMA-12, adjusted close, and RSI-14, each appear in four of five. This is a "
    "more conservative finding than an earlier version of this analysis reported, in which two instruments "
    "relied on a gain based fallback rather than true Shapley values; under that heterogeneous methodology, "
    "EMA-12 appeared to reach all five instruments. With a single consistent method applied throughout, the "
    "evidence for a universal predictor is real but more modest: three trend and mean reversion features "
    "recur across the majority, not the entirety, of winning instruments. This still supports the paper's "
    "underlying claim that the models rely on structurally interpretable signals rather than instrument "
    "specific artifacts, while avoiding an overstated universality claim. Fig. 10 and Fig. 11 present this "
    "cross instrument pattern as a heatmap and as a ranked comparison of the most consistent features."
))
add_figure(doc, FIG_DIR / "xai_results/xai_cross_instrument_shap_heatmap.png",
           "Cross-instrument SHAP consistency heatmap across the five ML-winning instruments.", width_inches=5.5)
add_figure(doc, FIG_DIR / "xai_results/xai_cross_instrument_shap_bar_comparison.png",
           "SHAP importance comparison across five ML-winning instruments for the top cross-instrument features.")

# ---------------------------------------------------------------- 7. Discussion
h1(doc, "7. Discussion")

h2(doc, "7.1 What the Overfitting Correction Changes")
p(doc, (
    "The central empirical fact in this paper is not that any instrument produced a high Sharpe ratio, several "
    "did, but that none of those Sharpe ratios survives correction for the size of the search that produced "
    "them. This distinction matters for how the other results should be read. The common period design in "
    "Section 6.2 is necessary to prevent an unfair comparison between families, but it is not sufficient to "
    "establish genuine skill, since even a fair, cost adjusted comparison can still surface a best of 72 "
    "result that looks attractive by chance. Only the Reality Check and SPA test in Section 6.4 speak "
    "directly to that question, and their answer, uniformly, is that the apparent outperformance in Table 4 "
    "is consistent with search bias."
))

h2(doc, "7.2 Walk Forward Stability Is a Different Question from Statistical Significance")
p(doc, (
    "Four of the five ML winning instruments hold up well under walk forward testing (Section 6.5), which "
    "might appear to contradict the overfitting result. It does not. Walk forward stability asks whether a "
    "strategy's Sharpe ratio is consistent across time; the Reality Check and SPA test ask whether the level "
    "of that Sharpe ratio exceeds what chance alone would produce given the number of strategies tried. A "
    "strategy can pass the first check and fail the second, which is the pattern found here. Reporting only "
    "walk forward stability, as much of the literature does, would have left this paper's headline results "
    "looking considerably stronger than the overfitting corrected evidence supports."
))

h2(doc, "7.3 Regime Dependence and Model Family")
p(doc, (
    "Tree based models lead in Bear and Sideways trend regimes, while deep learning models lead specifically "
    "in combined high volatility regimes, consistent with the intuition that recurrent architectures capture "
    "longer range dependencies that become more informative when volatility is elevated. This pattern is "
    "worth reporting as a descriptive regularity even though, as Section 6.4 establishes, none of the "
    "instrument level results feeding into it clears the overfitting bar on its own."
))

h2(doc, "7.4 Explainability as a Complementary, Not Substitute, Validation Check")
p(doc, (
    "The corrected SHAP results in Section 6.8 show that the models' predictions rest on economically "
    "interpretable features, momentum, volatility structure, and price level indicators, consistently across "
    "the majority of winning instruments. This is evidence against one specific failure mode, a model "
    "fitting to a dataset specific artifact, but it is not evidence of statistical significance and should "
    "not be read as such. A model can rely entirely on interpretable features and still fail the Reality "
    "Check, exactly as observed here. Explainability and overfitting correction test different things and "
    "both are needed for a credible validation claim."
))

h1(doc, "7.5 Limitations")
for lim in [
    "Daily OHLCV data was used rather than intraday data; the feature set and overfitting correction results "
    "may differ at higher frequency.",
    "The 0.1 percent transaction cost is a simplification that excludes bid ask spread variability, market "
    "impact, the Securities Transaction Tax, and broker specific costs.",
    "Long short results are experimental, since short selling of Indian equities is generally restricted to "
    "the futures and options segment rather than the cash market.",
    "The cross family Wilcoxon and bootstrap comparisons in Section 6.7 have limited statistical power given "
    "n = 11 instruments; a non-significant family comparison should not be read as evidence of no difference.",
    "Regime conditional Sharpe ratios computed on windows below 50 trading days are directional rather than "
    "reliable and are flagged as such.",
    "Model hyperparameters follow a fixed protocol without walk forward optimization, which may understate "
    "achievable performance while also avoiding a further source of overfitting.",
    "The Reality Check and SPA test are applied per instrument rather than across a single pooled candidate "
    "set spanning all eleven instruments; a pooled, multi instrument test is a natural extension for future "
    "work.",
]:
    bullet(doc, lim)

h1(doc, "8. Conclusion")
p(doc, (
    "This paper set out to test whether machine learning trading signals evaluated across a large candidate "
    "set retain statistical credibility once corrected for the size of that search. Using a common period, "
    "cost aware backtest of 792 strategy mode combinations across eleven Indian equity instruments, followed "
    "by White's Reality Check and Hansen's SPA test on each instrument's full candidate set, the answer is "
    "negative: none of the eleven instruments' best strategy remains significant at the 5 percent level, "
    "despite individual Sharpe ratios as high as 1.639 and an aggregate buy and hold outperformance rate of "
    "28.4 percent. Four of five ML winning instruments are nonetheless temporally stable under walk forward "
    "testing, and a corrected, methodologically consistent SHAP analysis finds that the underlying models "
    "rely on economically interpretable momentum and volatility features in the majority of winning "
    "instruments rather than on dataset specific artifacts."
))
p(doc, (
    "Read together, these results argue for reporting overfitting corrected significance alongside point "
    "estimate performance as standard practice in applied machine learning trading research, not as an "
    "optional robustness check. A framework that only reports Sharpe ratios and walk forward stability, as is "
    "common in the literature, would have presented this same dataset as clear evidence of exploitable skill "
    "in Indian bank equities. The corrected view is more modest: some instruments show behaviour consistent "
    "with genuine, interpretable structure, and none currently clears a formal statistical bar for that "
    "structure being distinguishable from search bias. Future work should extend the Reality Check and SPA "
    "framework to a pooled, cross instrument candidate set, apply it to intraday data, and test whether "
    "walk forward hyperparameter optimization changes the correction outcome."
))

h1(doc, "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process")
p(doc, (
    "During the preparation of this work the authors used an AI assistant to help implement the backtest "
    "overfitting correction and SHAP compatibility fix described in Sections 4.6, 4.7, 5.3, and 5.4, and to "
    "assist with drafting and editing this manuscript. The authors reviewed, verified, and take full "
    "responsibility for all content, code, and results reported in this work."
))

h1(doc, "Data Availability")
p(doc, (
    "The underlying OHLCV data are publicly available from Yahoo Finance for the tickers listed in Table 2. "
    "Processed data and the full analysis pipeline are available from the corresponding author upon "
    "reasonable request."
))

# ---------------------------------------------------------------- References
h1(doc, "References")
REFERENCES = [
"Abadi, M., Barham, P., Chen, J., Chen, Z., Davis, A., Dean, J., Devin, M., Ghemawat, S., Irving, G., Isard, M., Kudlur, M., Levenberg, J., Monga, R., Moore, S., Murray, D. G., Steiner, B., Tucker, P., Vasudevan, V., Warden, P., ... Zheng, X. (2016). TensorFlow: A system for large-scale machine learning. Proceedings of the 12th USENIX Symposium on Operating Systems Design and Implementation, OSDI 2016, 265" + EN + "283.",
"Adegboye, A., Kampouridis, M., & Otero, F. (2023). Algorithmic trading with directional changes. Artificial Intelligence Review, 56(6), 5619" + EN + "5644. https://doi.org/10.1007/s10462-022-10307-0",
"Agah, S. A., Varjani, A. Y., Boroujeni, F. Z., & Yazdani, S. (2026). A hybrid framework for algorithmic trading: Combining lightweight neural network trend prediction with candlestick pattern recognition. Expert Systems with Applications, 316, 131365. https://doi.org/10.1016/j.eswa.2026.131365",
"Aggarwal, V., Batra, S., Yadav, M., & Kumar, P. (2023). Literature review on algorithmic trading in financial markets. 2023 International Conference on Sustainable Islamic Business and Finance, SIBF 2023, 76" + EN + "80. https://doi.org/10.1109/SIBF60067.2023.10379947",
"Alaminos, D., Salas, M. B., & Fernandez-Gamez, M. (2024). Hybrid genetic algorithms in agent-based artificial market model for simulating fan tokens trading. Engineering Applications of Artificial Intelligence, 131, 107713. https://doi.org/10.1016/j.engappai.2023.107713",
"Alaminos, D., Salas, M. B., & Partal-Urena, A. (2024). Hybrid ARMA-GARCH-Neural Networks for intraday strategy exploration in high-frequency trading. Pattern Recognition, 148, 110139. https://doi.org/10.1016/j.patcog.2023.110139",
"Bailey, D. H., Borwein, J. M., Lopez de Prado, M., & Zhu, Q. J. (2014). Pseudo-mathematics and financial charlatanism: The effects of backtest overfitting on out-of-sample performance. Notices of the American Mathematical Society, 61(5), 458" + EN + "471. https://doi.org/10.1090/noti1105",
"Bhuiyan, M. S. M., Rafi, M. AL, Rodrigues, G. N., Mir, M. N. H., Ishraq, A., Mridha, M. F., & Shin, J. (2025). Deep learning for algorithmic trading: A systematic review of predictive models and optimization strategies. Array, 26, 1" + EN + "27. https://doi.org/10.1016/j.array.2025.100390",
"Brock, W., Lakonishok, J., & LeBaron, B. (1992). Simple technical trading rules and the stochastic properties of stock returns. The Journal of Finance, 47(5), 1731" + EN + "1764. https://doi.org/10.1111/j.1540-6261.1992.tb04681.x",
"Cai, T. (2025). Stock forecasting based on random forest and ARIMA models. Theoretical and Natural Science, 101(1), 117" + EN + "127. https://doi.org/10.54254/2753-8818/2025.ch22310",
"Chaudhary, R. (2025). Advanced stock market prediction using long short-term memory networks: A comprehensive deep learning framework. arXiv. http://arxiv.org/abs/2505.05325",
"Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proceedings of the ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785" + EN + "794. https://doi.org/10.1145/2939672.2939785",
"Fama, E. F. (1970). Efficient capital markets: A review of theory and empirical work. The Journal of Finance, 25(2), 383" + EN + "417. https://doi.org/10.1111/j.1540-6261.1970.tb00518.x",
"Ghadiri, H., & Hajizadeh, E. (2025). Designing a cryptocurrency trading system with deep reinforcement learning utilizing LSTM neural networks and XGBoost feature selection. Applied Soft Computing, 175, 113029. https://doi.org/10.1016/j.asoc.2025.113029",
"Giantsidi, S., & Tarantola, C. (2025). Deep learning for financial forecasting: A review of recent trends. International Review of Economics and Finance, 104. https://doi.org/10.1016/j.iref.2025.104719",
"Hansen, P. R. (2005). A test for superior predictive ability. Journal of Business & Economic Statistics, 23(4), 365" + EN + "380. https://doi.org/10.1198/073500105000000063",
"Hawaldar, I. T., Shreevastava, A., & Meher, B. K. (2026). Innovative segmentation and algorithmic footprint detection of Nifty 50 Muhurat Trading 2025. Journal of Open Innovation: Technology, Market, and Complexity, 12(2), 100778. https://doi.org/10.1016/j.joitmc.2026.100778",
"Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. Neural Computation, 9(8), 1735" + EN + "1780. https://doi.org/10.1162/neco.1997.9.8.1735",
"Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T. Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. Advances in Neural Information Processing Systems, 30, 3147" + EN + "3155.",
"Liang, Y., Thavaneswaran, A., & Hoque, M. E. (2020). A novel algorithmic trading strategy using data-driven innovation volatility. 2020 IEEE Symposium Series on Computational Intelligence, SSCI 2020, 1107" + EN + "1114. https://doi.org/10.1109/SSCI47803.2020.9308360",
"Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30, 4766" + EN + "4775.",
"Ma, C., Gao, F., Ji, L., Zhang, C., Long, L., & Zhang, J. (2026). Toward personalized risk-sensitive decision-making: A novel risk preference adaptive distributional reinforcement learning algorithm for stock trading. Applied Soft Computing, 186, 114269. https://doi.org/10.1016/j.asoc.2025.114269",
"Massahi, M., & Mahootchi, M. (2024). A deep Q-learning based algorithmic trading system for commodity futures markets. Expert Systems with Applications, 237, 121711. https://doi.org/10.1016/j.eswa.2023.121711",
"Mtetwa, J. T., Ogudo, K., & Pudaruth, S. (2024). Explainable algorithmic trading: Unlocking the black box with GAN-based visualizations. 7th International Conference on Artificial Intelligence, Big Data, Computing and Data Communication Systems, IcABCD 2024, 1" + EN + "10. https://doi.org/10.1109/icABCD62167.2024.10645264",
"Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825" + EN + "2830.",
"Politis, D. N., & Romano, J. P. (1994). The stationary bootstrap. Journal of the American Statistical Association, 89(428), 1303" + EN + "1313. https://doi.org/10.1080/01621459.1994.10476870",
"White, H. (2000). A reality check for data snooping. Econometrica, 68(5), 1097" + EN + "1126. https://doi.org/10.1111/1468-0262.00152",
"Yang, H., Liu, X. Y., Zhong, S., & Walid, A. (2020). Deep reinforcement learning for automated stock trading: An ensemble strategy. ICAIF 2020, 1st ACM International Conference on AI in Finance. https://doi.org/10.1145/3383455.3422540",
"Zou, J., Lou, J., Wang, B., & Liu, S. (2024). A novel deep reinforcement learning based automated stock trading system using cascaded LSTM networks. Expert Systems with Applications, 242, 122801. https://doi.org/10.1016/j.eswa.2023.122801",
]
for ref in REFERENCES:
    d = doc.add_paragraph(ref)
    d.paragraph_format.left_indent = Inches(0.3)
    d.paragraph_format.first_line_indent = Inches(-0.3)

doc.save(OUT_DIR / "anonymized_manuscript.docx")
print("Saved anonymized_manuscript.docx")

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
p(cl, "Dear Editor,", )
cl.add_paragraph("")
p(cl, (
    "We are pleased to submit our manuscript, \"" + TITLE + "\", for consideration as a research paper in the "
    "Journal of Risk Model Validation."
))
cl.add_paragraph("")
p(cl, (
    "The paper's central contribution is a direct test of whether machine learning trading signals, evaluated "
    "across a large candidate set of 792 strategy mode combinations spanning rule based, machine learning, "
    "and deep learning models over eleven Indian equity instruments, retain statistical credibility once "
    "corrected for the size of that search. We apply White's Reality Check and Hansen's Superior Predictive "
    "Ability test, implemented with a stationary bootstrap, to each instrument's full candidate set of "
    "roughly 72 strategies. None of the eleven instruments' best strategy remains significant at the 5 "
    "percent level after correction, despite individual point estimates reaching a Sharpe ratio of 1.639. We "
    "believe this empirical evaluation and backtesting study is a direct fit for the journal's stated scope, "
    "which includes empirical model evaluation studies, backtesting studies, and pitfalls in model validation "
    "techniques."
))
cl.add_paragraph("")
p(cl, (
    "Complementing the overfitting correction, we report a walk forward stability analysis showing that four "
    "of five machine learning winning instruments remain temporally consistent, and a cross instrument SHAP "
    "analysis, computed with a single, uniform explanation method across all winning instruments after "
    "resolving a version incompatibility between XGBoost and SHAP, confirming that the underlying models rely "
    "on economically interpretable momentum and volatility features rather than dataset specific artifacts. "
    "We present these as complementary but distinct validation checks: temporal stability and explainability "
    "do not substitute for a formal test of search induced bias, and our results show a model can pass the "
    "former while failing the latter."
))
cl.add_paragraph("")
p(cl, (
    "This manuscript is not under consideration elsewhere. The authors declare no competing interests and no "
    "funding was received for this work. We confirm the submitted files follow the journal's double "
    "anonymized review requirements, with all identifying information moved to the accompanying title page."
))
cl.add_paragraph("")
p(cl, "We thank the editor and reviewers for their time and consideration.")
cl.add_paragraph("")
p(cl, "Sincerely,")
p(cl, "Prakash Ukhalkar, Ravikant Zirmite, Manasi Bhate")

cl.save(OUT_DIR / "cover_letter.docx")
print("Saved cover_letter.docx")
