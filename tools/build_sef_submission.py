# -*- coding: utf-8 -*-
"""
Builds the Studies in Economics and Finance (Emerald) submission package:
  submission/sef/anonymized_manuscript.docx
  submission/sef/title_page.docx
  submission/sef/cover_letter.docx

Differences from the JRMV package (submission/jrmv/):
  - Emerald structured abstract (Purpose / Design-methodology-approach /
    Findings / Originality-value), <=250 words total incl. keywords + classification.
  - Article classification line ("Research paper").
  - Visual count cut hard: Emerald counts each figure/table as ~280 words
    against the total limit. Kept only the 4 tables + 1 figure that carry the
    paper's core claim (best strategy per instrument, RC/SPA results, walk
    forward stability, cross-instrument SHAP consistency, RC/SPA p-value
    chart); everything else folded into prose with the key numbers retained.
  - New Discussion subsection addressing the APFM reviewer's outstanding
    request: an explicit economic rationale for why the identified features
    should matter specifically in the Indian equity context.
  - Implementation section trimmed (reviewer also flagged excess notebook/
    software mechanics for a finance audience).
  - References loosely Harvard-styled (author connector "and", not "&").
No em dashes anywhere; ranges use en dashes.
"""
import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path

OUT_DIR = Path("submission/sef")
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
    run = cap.add_run(f"Figure {n}. {caption}")
    run.italic = True
    run.font.size = Pt(10)
    return n


TITLE = "Backtest Overfitting Correction for Machine Learning Trading Signals: Evidence from Indian Equity Markets"

# ======================================================================
# ANONYMIZED MANUSCRIPT
# ======================================================================
doc = new_doc()

t = doc.add_paragraph()
run = t.add_run(TITLE)
run.bold = True
run.font.size = Pt(14)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER

h1(doc, "Structured Abstract")

p(doc, "Purpose", bold=True)
p(doc, (
    "Machine learning trading studies often search many strategy variants and report only the best result, "
    "which inflates apparent skill through data snooping. This paper tests whether machine learning "
    "predictability in Indian equity markets is genuine or an artifact of that search."
))
p(doc, "Design/methodology/approach", bold=True)
p(doc, (
    "Using ten years of daily OHLCV data for eleven Indian equity instruments, the study builds 792 "
    "strategy mode combinations spanning rule based, machine learning, and deep learning signals under a "
    "common holdout period and a uniform transaction cost, then applies White's Reality Check and Hansen's "
    "Superior Predictive Ability test, via a stationary bootstrap, to each instrument's roughly 72 candidate "
    "strategies."
))
p(doc, "Findings", bold=True)
p(doc, (
    "None of the eleven instruments' best strategy remains significant at the 5 percent level once this "
    "search is accounted for (median p values 0.64 and 0.72). Point estimates still show 28.4 percent of "
    "combinations beating buy and hold risk adjusted, and tree based models remain the most temporally "
    "stable in walk forward testing, but neither survives correction as distinguishable skill. A corrected "
    "SHAP analysis finds three features, EMA-12, adjusted close, and RSI-14, among the top 15 predictors for "
    "four of five winning instruments."
))
p(doc, "Originality/value", bold=True)
p(doc, (
    "Few applied trading studies formally test whether their reported outperformance survives correction "
    "for the number of strategies searched. This paper does so directly, and shows how that correction "
    "changes the interpretation of an otherwise favourable backtest in an emerging market setting."
))

h1(doc, "Article Classification")
p(doc, "Research paper")

h1(doc, "Keywords")
p(doc, "Backtest overfitting, algorithmic trading, machine learning, Reality Check, SHAP, Indian equities")

# ---------------------------------------------------------------- 1. Intro
h1(doc, "1. Introduction")
p(doc, (
    "This paper asks one question: does apparent machine learning predictability in Indian equity markets "
    "reflect genuine, economically meaningful signal, or is it an artifact of searching across a large "
    "number of candidate strategies? A trading study that tests many strategy variants and reports the best "
    "one faces a risk unrelated to whether the underlying signal is real. When 792 strategy mode "
    "combinations are evaluated, some will show attractive Sharpe ratios by chance alone, and a standard "
    "backtest does not distinguish genuine predictive skill from the best draw out of many trials (Bailey "
    "et al., 2014). This problem, commonly called backtest overfitting or data snooping, is well documented "
    "in quantitative finance but rarely tested for directly in applied machine learning trading papers, most "
    "of which report point estimates of Sharpe ratio or return without asking whether those estimates would "
    "survive a correction for the number of strategies searched."
))
p(doc, (
    "The paper answers this question using a ten year, eleven instrument, transaction cost aware backtesting "
    "framework spanning rule based, machine learning, and deep learning trading signals for Indian equities, "
    "followed by two established overfitting correction procedures, White's Reality Check (White, 2000) and "
    "Hansen's Superior Predictive Ability (SPA) test (Hansen, 2005), applied to each instrument's full "
    "candidate set. Both tests use a stationary bootstrap (Politis and Romano, 1994) to preserve the time "
    "series dependence of daily returns while resampling under the null hypothesis of no genuine "
    "outperformance. A secondary question, addressed once the overfitting correction is applied, is whether "
    "the features driving the strongest signals are economically interpretable and consistent across "
    "instruments, or specific to one instrument's price history."
))
p(doc, (
    "Indian equities are a useful setting for this question. The market combines a decade of freely "
    "available daily data, structural features not shared by developed markets, including a T+1 settlement "
    "cycle, price band circuit breakers, and restricted equity short selling, and a rapidly growing retail "
    "investor base, while the empirical machine learning trading literature remains concentrated on United "
    "States, Chinese, and cryptocurrency markets (Aggarwal et al., 2023; Giantsidi and Tarantola, 2025). "
    "Testing whether a well known overfitting correction changes the conclusions drawn from this setting "
    "extends that correction's use beyond the developed market and commodity futures contexts where it has "
    "mainly been applied."
))
p(doc, (
    "The remainder of the paper proceeds as follows. Section 2 reviews the relevant literature. Section 3 "
    "details the methodology, including the overfitting correction procedure. Section 4 describes the "
    "implementation. Section 5 reports results. Section 6 discusses their implications, including an economic "
    "interpretation specific to the Indian equity context, and Section 7 concludes."
))

# ---------------------------------------------------------------- 2. Lit review
h1(doc, "2. Literature Review")
p(doc, (
    "Backtest overfitting is a long standing concern in quantitative finance. Bailey et al. (2014) show "
    "analytically that searching over even a modest number of strategy variants produces a high probability "
    "of finding an attractive but spurious Sharpe ratio. White (2000) formalizes a bootstrap based test for "
    "exactly this setting, and Hansen (2005) refines it with a studentized statistic and a recentering rule "
    "that improves power relative to White's original test. Despite this established toolkit, most applied "
    "machine learning trading papers do not apply either test."
))
p(doc, (
    "A large supervised learning literature compares logistic regression, random forests, gradient boosting "
    "variants including XGBoost (Chen and Guestrin, 2016) and LightGBM (Ke et al., 2017), and sequence "
    "models such as LSTM (Hochreiter and Schmidhuber, 1997) and GRU for direction prediction across equities, "
    "commodities, and cryptocurrencies (Agah et al., 2026; Bhuiyan et al., 2025; Cai, 2025; Chaudhary, 2025; "
    "Mtetwa et al., 2024). A related deep reinforcement learning literature frames trading as sequential "
    "decision making under uncertainty (Ghadiri and Hajizadeh, 2025; Ma et al., 2026; Massahi and Mahootchi, "
    "2024; Yang et al., 2020; Zou et al., 2024). Most of these studies report a single best configuration "
    "without a companion overfitting test."
))
p(doc, (
    "SHAP (Lundberg and Lee, 2017) has become the dominant tool for attributing tree based model predictions "
    "to input features, and several trading studies use it to argue that a model's signal reflects "
    "interpretable structure rather than a dataset specific artifact (Mtetwa et al., 2024). A single "
    "instrument SHAP analysis cannot rule out that possibility on its own; cross instrument consistency, "
    "checked here across all winning instruments using a uniform method, provides a stronger test."
))
p(doc, (
    "Finally, most empirical machine learning trading research concentrates on developed markets, leaving "
    "emerging markets comparatively underexamined despite structural features that plausibly affect how well "
    "developed market findings transfer (Aggarwal et al., 2023; Giantsidi and Tarantola, 2025). Applying a "
    "validation heavy framework to Indian equities extends the overfitting correction literature to a market "
    "with different microstructure constraints than the United States and commodity futures data on which it "
    "has mainly been developed."
))

# ---------------------------------------------------------------- 3. Methodology
h1(doc, "3. Methodology")

h2(doc, "3.1 Data and Return Targets")
p(doc, (
    "The sample covers eleven Indian equity instruments, three indices (Nifty 50, Bank Nifty, Sensex) and "
    "eight large cap stocks (HDFC Bank, ICICI Bank, SBI, Axis Bank, Kotak Bank, Reliance, TCS, Infosys), "
    "using daily OHLCV data from Yahoo Finance for April 2016 to March 2026, aligned to 2,459 common trading "
    "days. The next day return target is r(t+1) = C(t+1) / C(t) minus 1, where C(t) is the closing price at "
    "time t. A binary directional label (1 if r(t+1) is positive, else 0) is used for classifier training; "
    "the backtest engine uses the realized return series directly."
))

h2(doc, "3.2 Features, Regimes, and Model Families")
p(doc, (
    "Seventy five to seventy eight features per instrument are derived from OHLCV data only: multi horizon "
    "returns, moving averages (SMA-10/20/50, EMA-10/20), momentum indicators (MACD, RSI-14, rate of change), "
    "volatility measures (rolling standard deviation, ATR-14, Bollinger Band width), candlestick structure, "
    "volume based measures for stocks, and short lags of selected returns and volatility. Trend regime uses "
    "the 50 day SMA (Bull, Bear, Sideways); volatility regime splits at the 70th historical percentile of "
    "20 day rolling volatility (High, Normal). Three signal families are compared: seven rule based "
    "baselines (Buy and Hold, SMA and EMA crossover, RSI mean reversion, MACD crossover, Bollinger Band "
    "breakout, majority vote), seven machine learning classifiers (logistic regression, random forest, extra "
    "trees, gradient boosting, SVM-RBF, XGBoost, LightGBM) trained on a chronological 80/20 holdout, and five "
    "deep learning sequence models (LSTM, GRU, BiLSTM, CNN-LSTM, Attention-LSTM) using a 20 day lookback "
    "window. Each signal is tested long only and long short, producing 792 strategy mode combinations across "
    "the eleven instruments, approximately 72 per instrument."
))

h2(doc, "3.3 Transaction Cost Aware Backtesting")
p(doc, (
    "Net strategy return is Position(t) times r(t+1) minus Trades(t) times Cost, where Cost equals 0.001 "
    "(0.05 percent fee plus 0.05 percent slippage) per position change. Reported metrics are annualized "
    "return, Sharpe, Sortino, and Calmar ratios, maximum drawdown, profit factor, and excess return over a "
    "period matched buy and hold benchmark. Two evaluation windows are compared: an available period, in "
    "which rule based baselines use their full history back to 2016 while learned signals are restricted to "
    "their holdout period, and a common period, in which all three families face the same window. Under the "
    "available period design, rule based baselines average a Sharpe ratio of 0.259, drawing on nearly a "
    "decade of extra history; restricting all three families to the common period removes that advantage "
    "entirely, and the baseline mean Sharpe falls to -0.146, essentially matching the already negative "
    "machine learning (-0.294) and deep learning (-0.144) means. All statistical inference below uses the "
    "common period."
))

h2(doc, "3.4 Backtest Overfitting Correction")
p(doc, (
    "For each instrument, let d(k,t) denote the daily excess return of strategy k over buy and hold on day "
    "t, computed over the common evaluation period, with k ranging across that instrument's roughly 72 "
    "candidate strategies. White's Reality Check tests the null hypothesis that no strategy in the candidate "
    "set has positive expected excess return, using the statistic V equals the square root of T times the "
    "maximum over k of the mean of d(k), where T is the number of trading days. Hansen's SPA test "
    "studentizes this statistic by each strategy's bootstrap standard error and applies a recentering rule "
    "that sets a strategy's null mean to zero only when its sample mean is not already substantially "
    "negative, improving power relative to the Reality Check by preventing clearly poor strategies from "
    "inflating the bootstrap null distribution (Hansen, 2005). Both statistics are evaluated against a null "
    "distribution generated by a stationary bootstrap (Politis and Romano, 1994) with mean block length 10 "
    "trading days and 2,000 resamples. A p value below 0.05 indicates the best observed strategy's "
    "outperformance survives correction for having searched roughly 72 candidates."
))

h2(doc, "3.5 Explainability")
p(doc, (
    "SHAP TreeExplainer (Lundberg and Lee, 2017) values are computed for the trading optimal model on each "
    "of the five machine learning winning instruments (the instrument model pairs producing the highest "
    "common period Sharpe ratio), using leakage safe OHLCV derived features and a chronological 80/20 split. "
    "An earlier version of this analysis used native gain based importance as a fallback for two XGBoost "
    "instruments after a version incompatibility prevented SHAP's TreeExplainer from parsing the model's "
    "serialized base score, a formatting change introduced in XGBoost 2.0. That incompatibility has been "
    "resolved, so all five instruments reported below use true Shapley values under one consistent method."
))

# ---------------------------------------------------------------- 4. Implementation
h1(doc, "4. Implementation")
p(doc, (
    "The framework is implemented in Python 3.10, using pandas and NumPy for data handling, scikit-learn "
    "(Pedregosa et al., 2011) for classical machine learning, TensorFlow/Keras (Abadi et al., 2016) for "
    "sequence models, and XGBoost and LightGBM for gradient boosting. A fixed random seed, a fixed sample "
    "window, and pinned package versions are used throughout so the reported results can be reproduced from "
    "the same publicly available Yahoo Finance data. Stock instruments carry 78 engineered features; index "
    "instruments carry 75, since volume based features do not apply to indices. The Reality Check and SPA "
    "statistics are computed directly from the per instrument matrix of daily excess returns using a "
    "vectorized stationary bootstrap of 2,000 resampled index paths, which completes in under one minute per "
    "instrument on a standard laptop and requires no software beyond NumPy and pandas."
))

# ---------------------------------------------------------------- 5. Results
h1(doc, "5. Results")

h2(doc, "5.1 Classification Performance and Best Strategy per Instrument")
p(doc, (
    "Best achieved accuracy across instruments ranges from 0.465 to 0.562 for machine learning models and "
    "0.453 to 0.538 for deep learning models, only marginally above the 0.50 baseline implied by a near "
    "balanced label distribution, and Matthews Correlation Coefficient ranges from -0.076 to 0.131. These "
    "figures motivate treating classification accuracy as necessary but not sufficient for judging economic "
    "value, and support evaluating every model through the cost aware backtest rather than classification "
    "metrics alone. Table 1 reports, for each instrument, the strategy achieving the highest common period "
    "Sharpe ratio across all models and exposure modes."
))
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
], caption="Table 1. Best common-period strategy per instrument (2024-05-29 to 2026-03-27, approximately 452 trading days).")
p(doc, (
    "Five instruments select a machine learning strategy, five select a rule based baseline, and one selects "
    "a deep learning model, a mixed outcome that already cautions against assuming more complex models "
    "dominate. Across all 792 combinations, 28.4 percent outperform buy and hold on both excess return and "
    "Sharpe difference criteria; a one sided Wilcoxon signed rank test on best per instrument common period "
    "Sharpe ratios finds no pairwise family comparison significant at the 5 percent level (ML vs. baseline "
    "p=0.232; DL vs. baseline p=0.584; ML vs. DL p=0.139), consistent with the small n of eleven instruments "
    "and wide variance across them. Section 5.2 asks a stricter question of Table 1: does any of these "
    "eleven point estimates remain distinguishable from noise once the number of strategies searched per "
    "instrument is taken into account."
))

h2(doc, "5.2 Backtest Overfitting Correction: White's Reality Check and Hansen's SPA Test")
p(doc, (
    "Table 2 reports White's Reality Check and Hansen's SPA test results for each instrument's full "
    "candidate set of approximately 72 strategy mode combinations, applied to daily excess returns over buy "
    "and hold across the common evaluation period."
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
], caption="Table 2. White's Reality Check and Hansen's SPA test results, per instrument, common period, 2,000 stationary bootstrap resamples, mean block length 10 days.")
p(doc, (
    "None of the eleven instruments reject the null hypothesis of no genuine outperformance at the 5 percent "
    "level under either test, shown graphically in Figure 1. Median p values are 0.64 for the Reality Check "
    "and 0.72 for the SPA test. Even the two instruments with the lowest, most favourable p values, TCS "
    "(0.195) and Reliance (0.334), remain well short of conventional significance. This result holds despite "
    "Table 1 showing individual Sharpe ratios as high as 1.639: once the roughly 72 strategy mode "
    "combinations searched per instrument are accounted for, none of the observed best case outperformance "
    "is statistically distinguishable from what a stationary bootstrap null generates by chance."
))
add_figure(doc, FIG_DIR / "final_results/paper_fig_12_reality_check_spa_pvalues.png",
           "White's Reality Check and Hansen's SPA test p-values by instrument. The dashed line marks the "
           "5 percent significance threshold; no instrument crosses it under either test.")

h2(doc, "5.3 Walk Forward Sharpe Stability")
p(doc, (
    "Table 3 reports walk forward Sharpe stability, using four expanding TimeSeriesSplit folds and a "
    "cost adjusted long only signal, for the five instruments whose machine learning strategy won in Table 1."
))
add_table(doc, ["Instrument", "Model", "Mean Sharpe", "% positive folds", "CV stability"], [
    ["Axis Bank", "Extra Trees", "0.418", "75%", "0.695"],
    ["ICICI Bank", "XGBoost", "0.424", "75%", "0.710"],
    ["Kotak Bank", "Extra Trees", "0.452", "75%", "1.117"],
    ["Nifty 50", "XGBoost", "-0.351", "25%", "-0.355"],
    ["Reliance", "Extra Trees", "0.238", "100%", "0.958"],
], caption="Table 3. Walk-forward Sharpe stability across four expanding folds, cost-adjusted long-only signal.")
p(doc, (
    "Four of the five instruments hold a positive Sharpe ratio in at least 75 percent of expanding folds, "
    "with Reliance positive in all four. Nifty 50 XGBoost is the exception, positive in only one of four "
    "folds and carrying a negative mean Sharpe. This is a distinct check from Section 5.2: walk forward "
    "stability asks whether performance is consistent over time, while the Reality Check and SPA test ask "
    "whether the level of that performance exceeds what search bias alone would produce. A strategy can be "
    "temporally stable, as four of these five are, while still failing to clear the overfitting correction, "
    "which is exactly the pattern observed here."
))

h2(doc, "5.4 SHAP Explainability and Cross Instrument Consistency")
p(doc, (
    "A LightGBM classifier trained on Nifty 50 with 84 leakage safe features ranks lagged returns, opening "
    "gap, Bollinger Band width, trading volume, and candlestick shadow ratios among its top 15 features by "
    "both native gain and SHAP value, with no uninterpretable or spurious feature appearing in the top "
    "ranks. Table 4 extends this to all five machine learning winning instruments from Table 1, using one "
    "consistent SHAP TreeExplainer implementation throughout, after resolving the XGBoost compatibility "
    "issue described in Section 3.5."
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
], caption="Table 4. Cross-instrument SHAP consistency, features in the top-15 SHAP ranking for at least 3 of 5 ML-winning instruments, uniform TreeExplainer method.")
p(doc, (
    "No single feature reaches all five instruments under this corrected, uniform methodology. The strongest "
    "cross instrument features, EMA-12, adjusted close, and RSI-14, each appear in four of five. This is a "
    "more conservative finding than an earlier version of this analysis reported, in which two instruments "
    "relied on a gain based fallback rather than true Shapley values and EMA-12 appeared to reach all five. "
    "With a single consistent method throughout, the evidence for a shared predictor is real but more "
    "modest: three trend and mean reversion features recur across the majority, not the entirety, of winning "
    "instruments."
))

# ---------------------------------------------------------------- 6. Discussion
h1(doc, "6. Discussion")

h2(doc, "6.1 What the Overfitting Correction Changes")
p(doc, (
    "The central empirical fact in this paper is not that any instrument produced a high Sharpe ratio, "
    "several did, but that none of those Sharpe ratios survives correction for the size of the search that "
    "produced them. The common period design in Section 3.3 is necessary to prevent an unfair comparison "
    "between families, but it is not sufficient to establish genuine skill, since even a fair, cost adjusted "
    "comparison can still surface a best of 72 result that looks attractive by chance. Only the Reality "
    "Check and SPA test in Section 5.2 speak directly to that question, and their answer, uniformly, is that "
    "the apparent outperformance in Table 1 is consistent with search bias. Four of five machine learning "
    "winning instruments are nonetheless temporally stable under walk forward testing (Section 5.3), which "
    "might appear to contradict this, but walk forward stability and overfitting correction test different "
    "things: a strategy can be consistent across time while still failing to exceed what chance alone would "
    "produce given the number of strategies tried."
))

h2(doc, "6.2 Why These Features Should Matter in Indian Equity Markets")
p(doc, (
    "The corrected SHAP results identify EMA-12, adjusted close, and RSI-14 as the most consistent "
    "predictors across winning instruments, with opening gap and Bollinger Band width also prominent in the "
    "single instrument analysis. These features have plausible, market specific reasons to matter in India "
    "rather than being generic technical indicators that happen to rank highly. India's T+1 rolling "
    "settlement cycle and its overlap with United States and other global trading hours concentrate "
    "overnight information, including US Federal Reserve decisions and global risk sentiment, into the "
    "opening gap, which is consistent with that feature's persistent SHAP importance in the single instrument "
    "analysis. Price band circuit breakers at 10, 15, and 20 percent constrain how quickly a large price "
    "move can be expressed within a session, which plausibly extends the persistence of the volatility "
    "patterns that Bollinger Band width captures relative to a market without such bands. The prominence of "
    "short and medium term trend features, EMA-12 and RSI-14, is consistent with a market experiencing rapid "
    "retail participation growth over the sample period. A larger base of less experienced, sentiment driven "
    "traders is a documented source of short term momentum and herding behaviour in other emerging markets, "
    "and would be expected to leave exactly this kind of trend persistent signature in daily technical "
    "indicators. These are economic explanations consistent with the observed feature rankings, not "
    "additional statistical tests, and distinguishing them from competing explanations is a natural target "
    "for future work using order flow or investor classification data that this study's OHLCV based design "
    "does not include."
))

h2(doc, "6.3 Limitations")
for lim in [
    "Daily OHLCV data was used rather than intraday data; results may differ at higher frequency.",
    "The 0.1 percent transaction cost excludes bid-ask spread variability, market impact, the Securities "
    "Transaction Tax, and broker-specific costs.",
    "Long-short results are experimental, since short selling of Indian equities is generally restricted to "
    "the futures and options segment.",
    "The Reality Check and SPA test are applied per instrument rather than across a single pooled candidate "
    "set spanning all eleven instruments; a pooled, multi-instrument test is a natural extension.",
    "The economic rationale in Section 6.2 is an interpretation of the observed feature rankings, not an "
    "independently tested causal mechanism.",
]:
    bullet(doc, lim)

h1(doc, "7. Conclusion")
p(doc, (
    "This paper tested whether machine learning trading signals evaluated across a large candidate set "
    "retain statistical credibility once corrected for the size of that search, using a common period, cost "
    "aware backtest of 792 strategy mode combinations across eleven Indian equity instruments followed by "
    "White's Reality Check and Hansen's SPA test. The answer is negative: none of the eleven instruments' "
    "best strategy remains significant at the 5 percent level, despite individual Sharpe ratios as high as "
    "1.639 and an aggregate buy and hold outperformance rate of 28.4 percent. Four of five machine learning "
    "winning instruments are nonetheless temporally stable under walk forward testing, and a corrected, "
    "methodologically consistent SHAP analysis finds that the underlying models rely on momentum and "
    "volatility features with plausible, India specific economic rationale rather than on dataset specific "
    "artifacts."
))
p(doc, (
    "The practical message is one of limited predictability with selective pockets of opportunity, not "
    "broad model superiority. A framework that reported only Sharpe ratios and walk forward stability, as "
    "much of the applied literature does, would have presented this same dataset as clear evidence of "
    "exploitable skill in Indian bank equities. The overfitting corrected view is more modest: some "
    "instruments show behaviour consistent with genuine, interpretable structure, and none currently clears "
    "a formal statistical bar for that structure being distinguishable from search bias. Future work should "
    "extend the correction to a pooled, cross instrument candidate set, apply it to intraday data, and test "
    "the economic mechanisms proposed in Section 6.2 directly using order flow or investor classification "
    "data."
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
    "The underlying OHLCV data are publicly available from Yahoo Finance for the eleven instruments listed "
    "in Section 3.1. Processed data and the full analysis pipeline are available from the corresponding "
    "author upon reasonable request."
))

# ---------------------------------------------------------------- References
h1(doc, "References")
REFERENCES = [
"Abadi, M., Barham, P., Chen, J., Chen, Z., Davis, A., Dean, J., Devin, M., Ghemawat, S., Irving, G., Isard, M., Kudlur, M., Levenberg, J., Monga, R., Moore, S., Murray, D.G., Steiner, B., Tucker, P., Vasudevan, V., Warden, P. and Zheng, X. (2016), \"TensorFlow: a system for large-scale machine learning\", Proceedings of the 12th USENIX Symposium on Operating Systems Design and Implementation, OSDI 2016, pp. 265" + EN + "283.",
"Agah, S.A., Varjani, A.Y., Boroujeni, F.Z. and Yazdani, S. (2026), \"A hybrid framework for algorithmic trading: combining lightweight neural network trend prediction with candlestick pattern recognition\", Expert Systems with Applications, Vol. 316, 131365. https://doi.org/10.1016/j.eswa.2026.131365",
"Aggarwal, V., Batra, S., Yadav, M. and Kumar, P. (2023), \"Literature review on algorithmic trading in financial markets\", 2023 International Conference on Sustainable Islamic Business and Finance, SIBF 2023, pp. 76" + EN + "80. https://doi.org/10.1109/SIBF60067.2023.10379947",
"Bailey, D.H., Borwein, J.M., Lopez de Prado, M. and Zhu, Q.J. (2014), \"Pseudo-mathematics and financial charlatanism: the effects of backtest overfitting on out-of-sample performance\", Notices of the American Mathematical Society, Vol. 61 No. 5, pp. 458" + EN + "471. https://doi.org/10.1090/noti1105",
"Bhuiyan, M.S.M., Rafi, M.AL, Rodrigues, G.N., Mir, M.N.H., Ishraq, A., Mridha, M.F. and Shin, J. (2025), \"Deep learning for algorithmic trading: a systematic review of predictive models and optimization strategies\", Array, Vol. 26, pp. 1" + EN + "27. https://doi.org/10.1016/j.array.2025.100390",
"Brock, W., Lakonishok, J. and LeBaron, B. (1992), \"Simple technical trading rules and the stochastic properties of stock returns\", The Journal of Finance, Vol. 47 No. 5, pp. 1731" + EN + "1764. https://doi.org/10.1111/j.1540-6261.1992.tb04681.x",
"Cai, T. (2025), \"Stock forecasting based on random forest and ARIMA models\", Theoretical and Natural Science, Vol. 101 No. 1, pp. 117" + EN + "127. https://doi.org/10.54254/2753-8818/2025.ch22310",
"Chaudhary, R. (2025), \"Advanced stock market prediction using long short-term memory networks: a comprehensive deep learning framework\", arXiv. http://arxiv.org/abs/2505.05325",
"Chen, T. and Guestrin, C. (2016), \"XGBoost: a scalable tree boosting system\", Proceedings of the ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, pp. 785" + EN + "794. https://doi.org/10.1145/2939672.2939785",
"Fama, E.F. (1970), \"Efficient capital markets: a review of theory and empirical work\", The Journal of Finance, Vol. 25 No. 2, pp. 383" + EN + "417. https://doi.org/10.1111/j.1540-6261.1970.tb00518.x",
"Ghadiri, H. and Hajizadeh, E. (2025), \"Designing a cryptocurrency trading system with deep reinforcement learning utilizing LSTM neural networks and XGBoost feature selection\", Applied Soft Computing, Vol. 175, 113029. https://doi.org/10.1016/j.asoc.2025.113029",
"Giantsidi, S. and Tarantola, C. (2025), \"Deep learning for financial forecasting: a review of recent trends\", International Review of Economics and Finance, Vol. 104. https://doi.org/10.1016/j.iref.2025.104719",
"Hansen, P.R. (2005), \"A test for superior predictive ability\", Journal of Business & Economic Statistics, Vol. 23 No. 4, pp. 365" + EN + "380. https://doi.org/10.1198/073500105000000063",
"Hochreiter, S. and Schmidhuber, J. (1997), \"Long short-term memory\", Neural Computation, Vol. 9 No. 8, pp. 1735" + EN + "1780. https://doi.org/10.1162/neco.1997.9.8.1735",
"Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q. and Liu, T.Y. (2017), \"LightGBM: a highly efficient gradient boosting decision tree\", Advances in Neural Information Processing Systems, Vol. 30, pp. 3147" + EN + "3155.",
"Lundberg, S.M. and Lee, S.I. (2017), \"A unified approach to interpreting model predictions\", Advances in Neural Information Processing Systems, Vol. 30, pp. 4766" + EN + "4775.",
"Ma, C., Gao, F., Ji, L., Zhang, C., Long, L. and Zhang, J. (2026), \"Toward personalized risk-sensitive decision-making: a novel risk preference adaptive distributional reinforcement learning algorithm for stock trading\", Applied Soft Computing, Vol. 186, 114269. https://doi.org/10.1016/j.asoc.2025.114269",
"Massahi, M. and Mahootchi, M. (2024), \"A deep Q-learning based algorithmic trading system for commodity futures markets\", Expert Systems with Applications, Vol. 237, 121711. https://doi.org/10.1016/j.eswa.2023.121711",
"Mtetwa, J.T., Ogudo, K. and Pudaruth, S. (2024), \"Explainable algorithmic trading: unlocking the black box with GAN-based visualizations\", 7th International Conference on Artificial Intelligence, Big Data, Computing and Data Communication Systems, IcABCD 2024, pp. 1" + EN + "10. https://doi.org/10.1109/icABCD62167.2024.10645264",
"Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M. and Duchesnay, E. (2011), \"Scikit-learn: machine learning in Python\", Journal of Machine Learning Research, Vol. 12, pp. 2825" + EN + "2830.",
"Politis, D.N. and Romano, J.P. (1994), \"The stationary bootstrap\", Journal of the American Statistical Association, Vol. 89 No. 428, pp. 1303" + EN + "1313. https://doi.org/10.1080/01621459.1994.10476870",
"White, H. (2000), \"A reality check for data snooping\", Econometrica, Vol. 68 No. 5, pp. 1097" + EN + "1126. https://doi.org/10.1111/1468-0262.00152",
"Yang, H., Liu, X.Y., Zhong, S. and Walid, A. (2020), \"Deep reinforcement learning for automated stock trading: an ensemble strategy\", ICAIF 2020, 1st ACM International Conference on AI in Finance. https://doi.org/10.1145/3383455.3422540",
"Zou, J., Lou, J., Wang, B. and Liu, S. (2024), \"A novel deep reinforcement learning based automated stock trading system using cascaded LSTM networks\", Expert Systems with Applications, Vol. 242, 122801. https://doi.org/10.1016/j.eswa.2023.122801",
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
p(cl, "Dear Editor,")
cl.add_paragraph("")
p(cl, (
    "We are pleased to submit our manuscript, \"" + TITLE + "\", for consideration as a research paper in "
    "Studies in Economics and Finance."
))
cl.add_paragraph("")
p(cl, (
    "The paper tests whether machine learning trading signals in Indian equity markets, evaluated across a "
    "large candidate set of 792 strategy mode combinations spanning rule based, machine learning, and deep "
    "learning models over eleven instruments, retain statistical credibility once corrected for the size of "
    "that search. We apply White's Reality Check and Hansen's Superior Predictive Ability test, via a "
    "stationary bootstrap, to each instrument's roughly 72 candidate strategies. None of the eleven "
    "instruments' best strategy remains significant at the 5 percent level after correction, despite "
    "individual point estimates reaching a Sharpe ratio of 1.639. We believe this predictive ability testing "
    "sits well within the journal's demonstrated interest in trading rule evaluation and quantitative "
    "strategy assessment in regional equity markets."
))
cl.add_paragraph("")
p(cl, (
    "The paper also reports a walk forward stability analysis showing four of five machine learning winning "
    "instruments remain temporally consistent, and a cross instrument SHAP analysis, computed with a single "
    "uniform method after resolving a version incompatibility between XGBoost and SHAP, that we connect to "
    "specific institutional features of Indian equity markets, including the T+1 settlement cycle, price "
    "band circuit breakers, and rising retail participation. We present these as complementary but distinct "
    "checks: temporal stability and interpretability do not substitute for a formal test of search induced "
    "bias, and our results show a model can pass the former while failing the latter."
))
cl.add_paragraph("")
p(cl, (
    "This manuscript is not under consideration elsewhere. The authors declare no competing interests and no "
    "funding was received for this work. The submitted files follow the journal's double anonymized review "
    "requirements, with all identifying information moved to the accompanying title page."
))
cl.add_paragraph("")
p(cl, "We thank the editor and reviewers for their time and consideration.")
cl.add_paragraph("")
p(cl, "Sincerely,")
p(cl, "Prakash Ukhalkar, Ravikant Zirmite, Manasi Bhate")

cl.save(OUT_DIR / "cover_letter.docx")
print("Saved cover_letter.docx")
