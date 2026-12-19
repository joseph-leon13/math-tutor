"""Association, regression, and statistical learning with exact, reproducible examples."""

from fractions import Fraction

import numpy as np

from notebook_tutor.curriculum.stats_model import lesson


def correlation(n: int):
    if n < 8:
        return (
            f"Centered sums are Sxy = {n}, Sxx = 16 and Syy = 4. Find Pearson's r.",
            str(Fraction(n, 8)),
        )
    return (
        f"Two sensors have sample SDs 4 and 5 and covariance −{n}. Find their correlation.",
        str(Fraction(-n, 20)),
    )


def slope(n: int):
    if n < 8:
        return (
            f"Fit a line with intercept to (0, 2), (1, {n + 3}), (2, {2 + 2 * n}). Find "
            f"the least-squares slope.",
            str(n),
        )
    return (
        f"A fit with intercept has slope {n} dollars per kilogram. If the predictor "
        f"is measured in grams instead, what is the slope?",
        str(Fraction(n, 1000)),
    )


def residual(n: int):
    if n < 8:
        return (
            f"A line predicts 3 + 2t. The observed response at t = {n} is 20. Find the "
            f"signed residual.",
            str(17 - 2 * n),
        )
    return (
        "An unweighted least-squares fit with an intercept has four residuals. "
        "Three are −2, 3 and "
        f"{n}. Find the fourth.",
        str(-1 - n),
    )


def r_squared(n: int):
    if n < 8:
        return (
            f"An intercept model has total sum of squares 20 and residual sum of squares "
            f"{n}. Compute R².",
            str(Fraction(20 - n, 20)),
        )
    return (
        f"On held-out data SSE is {n} and the baseline predicting the test mean has "
        f"SSE 5. Compute test R².",
        str(Fraction(5 - n, 5)),
    )


def prediction(n: int):
    if n < 8:
        return (
            f"With intercept 2, slope 3, predictor {n} and slope standard error 0.2, what "
            f"is the fitted mean response?",
            str(2 + 3 * n),
        )
    return (
        f"A fitted mean is 45 with standard error 3. Independent future noise has SD "
        f"4. Use the supplied prediction multiplier {n}/5. Find the lower prediction "
        f"bound.",
        str(45 - n),
    )


def validation(n: int):
    if n < 8:
        return (
            f"Three equal-size validation folds have mean squared errors 1, 2 and {n}. "
            f"Find pooled MSE.",
            str(Fraction(n + 3, 3)),
        )
    return (
        f"Two validation folds contain 1 and 3 observations, with MSE 2 and {n} "
        f"respectively. Find per-observation MSE across both folds.",
        str(Fraction(2 + 3 * n, 4)),
    )


def ridge(n: int):
    if n < 8:
        return (
            f"Centered data have Sxx = 4 and Sxy = {n}. Minimize the sum of squared "
            f"residuals plus 2b². Find slope b.",
            str(Fraction(n, 6)),
        )
    return (
        f"For {n} centered observations Sxx = 4 and Sxy = 20. Minimize MEAN squared "
        f"residual plus b². Find slope b.",
        str(Fraction(20, 4 + n)),
    )


def logistic(n: int):
    if n < 8:
        return (
            f"A logistic classifier outputs log odds ln({n}). Find the predicted "
            f"probability of class 1.",
            str(Fraction(n, n + 1)),
        )
    return (
        f"Initial odds are 1 to 7 in favor of class 1. A feature increases the log "
        f"odds by ln({n}). Find the new class 1 probability.",
        str(Fraction(n, n + 7)),
    )


def decomposition(n: int):
    if n < 8:
        return (
            f"At one input, a predictor has bias −{n}, variance 3 and independent "
            f"zero-mean observation noise of variance 2. Find expected test squared "
            f"error.",
            str(n * n + 5),
        )
    return (
        f"An unbiased predictor has expected test squared error {n}. Independent "
        f"observation noise has variance 3. What is prediction variance?",
        str(n - 3),
    )


def classification(n: int):
    if n < 8:
        return (
            f"A detector has {n} true positives, 3 false positives and 5 false negatives. "
            f"Find precision.",
            str(Fraction(n, n + 3)),
        )
    return (
        f"There are {n} true positives, 3 false positives and 11 false negatives. Find recall.",
        str(Fraction(n, n + 11)),
    )


def bootstrap(n: int):
    if n < 8:
        return (
            f"A dataset has {n} distinct records. In one bootstrap draw, what is the "
            f"probability of missing a specific record?",
            str(Fraction(n - 1, n)),
        )
    return (
        f"Draw twice independently with replacement from {n} records. What is the "
        f"probability a specific record appears at least once?",
        str(1 - Fraction(n - 1, n) ** 2),
    )


LESSONS = (
    lesson(
        "stats.correlation",
        "Covariance and correlation",
        1,
        ("stats.zscore",),
        "Covariance averages paired deviations. Pearson’s r divides covariance by "
        "the product of the two standard deviations, so it has no units.",
        "Use paired observations with positive spread in each variable and the same "
        "divisor in all three estimates. For centered sums, r = Sxy / √(Sxx Syy).",
        "If covariance is −6 and the SDs are 3 and 4, divide −6 by 12 to get −0.5. "
        "Above-average values of one variable tend to accompany below-average values "
        "of the other.",
        correlation,
        "How large is the cross-product relative to the two spreads?",
        "Divide Sxy by the geometric mean of Sxx and Syy.",
        "Map each covariance x to a correlation for SDs 2 and 3.",
        lambda x: x / 6,
        "Can r be zero when the response is determined exactly by the predictor?",
        "Yes. For symmetric inputs around zero and response equal to the input "
        "squared, signed cross-products cancel.",
        "Which summaries have already been divided by sample size minus one?",
        "Use covariance divided by both sample SDs. Keep the sign.",
    ),
    lesson(
        "stats.slope",
        "Least-squares regression",
        1,
        ("stats.correlation",),
        "A least-squares line minimizes the sum of squared vertical errors. Its "
        "slope records the fitted change in response per unit increase in predictor.",
        "With an intercept and varying predictor, b = Sxy / Sxx. Compute each S from "
        "deviations about the sample means. The intercept is mean response minus b "
        "times mean predictor.",
        "For (0,1), (1,4), (2,5), the centered predictor is −1,0,1. Sxy = 5 − 1 = 4 "
        "and Sxx = 2, giving slope 2. The fitted line goes through the sample means.",
        slope,
        "Which point has zero centered predictor?",
        "Multiply centered predictors by responses and divide their sum by the sum "
        "of squared centered predictors.",
        "Predict with a line passing through (1,5) with slope 2 at each input x.",
        lambda x: 3 + 2 * x,
        "Why does adding a constant to every response leave the slope unchanged?",
        "Centering removes the shift from every response deviation. The intercept absorbs it.",
        "How many grams correspond to a one-kilogram change?",
        "Keep the change in predicted dollars the same when rescaling the predictor.",
    ),
    lesson(
        "stats.residuals",
        "Residuals and diagnostics",
        1,
        ("stats.slope",),
        "A residual is observed response minus fitted response. Plot residuals "
        "against fitted values to look for curvature, outliers and changing spread.",
        "In ordinary unweighted least squares with a fitted intercept the residuals "
        "sum to zero. This constraint alone does not establish model adequacy.",
        "If a model predicts 14 and the observed value is 11, the residual is −3. "
        "The model overpredicts by 3.",
        residual,
        "Which value did the model predict?",
        "Subtract the fitted value from the observation, retaining the sign.",
        "Return residuals for observations x under a constant prediction of 1.",
        lambda x: x - 1,
        "What could a funnel shape in a residual plot indicate?",
        "The error variance may depend on the fitted mean. Constant-variance "
        "standard errors can then be misleading.",
        "What does fitting the intercept force the sum of residuals to be?",
        "Set the sum of all four signed residuals equal to zero.",
    ),
    lesson(
        "stats.r_squared",
        "Explained variation and test error",
        1,
        ("stats.residuals",),
        "R² measures the fractional decrease in squared error compared with always "
        "predicting the mean. SSE sums squared residuals. SST sums squared "
        "deviations from the mean.",
        "Use R² = 1 − SSE/SST with positive SST. On test data the fitted model can "
        "do worse than the mean baseline.",
        "SSE 15 compared with SST 60 leaves a quarter of the original error, giving R² = 0.75.",
        r_squared,
        "What fraction of baseline error remains?",
        "Subtract the unexplained fraction SSE/SST from one.",
        "For each x use SSE = x² and SST = 4. Return R², including negative values.",
        lambda x: 1 - x**2 / 4,
        "Does high training R² prove that a predictor causes the response?",
        "No. Shared causes, reverse causation and overfitting can all produce strong associations.",
        "Is the test model worse than the test mean?",
        "Use the same ratio on the test set. Do not truncate negative values.",
    ),
    lesson(
        "stats.prediction",
        "Regression uncertainty",
        2,
        ("stats.residuals", "stats.ci"),
        "A confidence interval describes uncertainty about the mean response. A "
        "prediction interval for one future observation also includes new "
        "observation noise.",
        "At a fixed predictor, add the independent noise variance to the fitted mean "
        "variance before taking a square root. Use the appropriate reference "
        "quantile for coverage.",
        "A mean estimate of 10 with SE 1 and independent noise SD √3 has prediction "
        "SE √(1+3) = 2. A multiplier of 2 gives bounds 6 and 14.",
        prediction,
        "Which quantities determine the fitted line itself?",
        "Evaluate the intercept plus slope times predictor. The slope SE describes "
        "estimation uncertainty.",
        "For fitted mean SE |x| and noise SD 2, return prediction SE.",
        lambda x: np.sqrt(x * x + 4),
        "Why might the interval for a new outcome remain wide with a very large training set?",
        "Even a precisely known mean leaves the variability of an independent future outcome.",
        "Which two sources of variance enter the prediction?",
        "Subtract the multiplier times the square root of the summed variances from "
        "the fitted mean.",
    ),
    lesson(
        "stats.bootstrap",
        "Bootstrap and resampling",
        2,
        ("stats.clt",),
        "The nonparametric bootstrap samples records with replacement from the "
        "empirical distribution. Recomputing a statistic on each resample "
        "approximates its sampling variation.",
        "Resample independent units together with all their variables. The usual "
        "bootstrap takes as many draws as original records. Dependent series may "
        "require blocks.",
        "From four records, one draw misses a given record with probability 3/4. "
        "Four independent draws miss it with probability (3/4)⁴ = 81/256.",
        bootstrap,
        "Count which records qualify as a miss.",
        "Divide the number of other records by the total number.",
        "For datasets of size 2 + |x| (round |x| down first), return the chance a "
        "given record is missed in two draws.",
        lambda x: (1 - 1 / (2 + np.floor(np.abs(x)))) ** 2,
        "Why can resampling individual rows fail when several rows belong to each person?",
        "The independent units are people. Row sampling breaks within-person "
        "dependence and can understate uncertainty.",
        "Which event is the complement of appearing at least once?",
        "Square the one-draw miss probability, then subtract from one.",
    ),
    lesson(
        "stats.validation",
        "Cross-validation and leakage",
        2,
        ("stats.r_squared",),
        "In k-fold validation each fold is held out once while training on the "
        "others. Out-of-fold predictions estimate error on unseen data.",
        "Fit preprocessing inside each training fold. Use independent groups or "
        "time-ordered splits when rows are dependent. Pool losses by observation "
        "count.",
        "Two folds of two cases each with squared-error sums 6 and 10 have pooled "
        "MSE (6+10)/4 = 4.",
        validation,
        "How many observations does each fold represent?",
        "For equal sizes, average the fold means.",
        "Return the squared error at every prediction x when the true value is 2.",
        lambda x: (x - 2) ** 2,
        "Why can selecting the best hyperparameters and reporting their score on the "
        "same folds be optimistic?",
        "Selection favors lucky scores. Use a held-out test set or an outer "
        "cross-validation loop to evaluate the selected procedure.",
        "Convert each mean back to a total loss.",
        "Multiply fold MSE by fold size, sum and divide by the total count.",
    ),
    lesson(
        "stats.ridge",
        "Ridge regularization",
        3,
        ("stats.validation",),
        "Ridge regression adds a penalty proportional to squared coefficient size. "
        "It shrinks estimates toward zero and can stabilize predictions when "
        "predictors are correlated.",
        "For one centered predictor and sum of squared errors plus λb², setting the "
        "derivative to zero gives b = Sxy/(Sxx + λ). Scale predictors before "
        "comparing penalties.",
        "With Sxy = 12, Sxx = 3 and λ = 1 the slope falls from 4 to 3. Penalty "
        "strength can be chosen by validation.",
        ridge,
        "Which part of the slope formula changes under a quadratic penalty?",
        "Add the penalty weight to Sxx in the denominator.",
        "Use Sxy = x, Sxx = 5 and sum-loss penalty 2. Return the ridge slope.",
        lambda x: x / 7,
        "Why does changing a predictor from meters to centimeters affect ridge fits?",
        "The same prediction requires a smaller coefficient in centimeters, which "
        "reduces its squared penalty unless scaling is adjusted.",
        "What happens to the penalty when you multiply the entire objective by sample size?",
        "For mean loss plus λb², use Sxx + sample size times λ in the denominator.",
    ),
    lesson(
        "stats.logistic",
        "Logistic regression",
        2,
        ("stats.slope", "stats.bayes"),
        "Logistic regression models the log odds of a binary outcome as a linear "
        "function. Exponentiating a coefficient gives the odds multiplier for a unit "
        "increase.",
        "For probability p, odds are p/(1−p). Convert odds o back using p = o/(1+o). "
        "Hold other predictors fixed when interpreting a coefficient.",
        "Log odds ln(3) imply odds 3 to 1, so p = 3/4. Doubling the odds gives p = 6/7.",
        logistic,
        "Undo the logarithm first.",
        "Divide the odds by one plus the odds.",
        "Convert each log odds x to a probability using np.exp.",
        lambda x: 1 / (1 + np.exp(-x)),
        "Does a fixed increase in log odds give a fixed probability change?",
        "No. The logistic curve flattens near zero and one, so probability changes "
        "depend on baseline risk.",
        "What are the starting odds as a fraction?",
        "Multiply the starting odds by the exponentiated change before converting to probability.",
    ),
    lesson(
        "stats.classification",
        "Precision, recall and thresholds",
        3,
        ("stats.logistic", "stats.validation"),
        "A threshold converts scores to decisions. Precision measures how many "
        "predicted positives are true. Recall measures how many actual positives are "
        "detected.",
        "Precision = TP/(TP+FP) and recall = TP/(TP+FN) when denominators are "
        "positive. Choose a threshold using the costs of false decisions on "
        "validation data.",
        "If 10 alerts contain 6 true cases and there are 12 actual cases, precision "
        "is 6/10 and recall is 6/12.",
        classification,
        "Which records did the model flag?",
        "Use true positives plus false positives as the precision denominator.",
        "Return 1 for scores x at least 0.5, otherwise 0. Use an integer array.",
        lambda x: (x >= 0.5).astype(int),
        "What can go wrong with accuracy on a dataset with one positive in a hundred?",
        "Always predicting negative yields 99% accuracy but misses every positive.",
        "How many cases truly were positive?",
        "Include missed positives in the recall denominator.",
    ),
    lesson(
        "stats.bias_variance",
        "Bias, variance and generalization",
        3,
        ("stats.ridge", "stats.bootstrap"),
        "At a fixed input, prediction error under squared loss separates into "
        "squared systematic bias, variability across training samples and "
        "irreducible response noise.",
        "Assume finite second moments and independent test noise with conditional "
        "mean zero. Bias compares the average prediction with the conditional mean.",
        "Bias 2, estimator variance 1 and noise variance 3 give expected error 4+1+3 "
        "= 8. A little extra bias can be worthwhile if variance drops more.",
        decomposition,
        "Which contribution must be squared?",
        "Add squared bias, prediction variance and noise variance.",
        "For each bias x return expected test MSE with estimator variance 2 and noise variance 1.",
        lambda x: x * x + 3,
        "Why can stronger regularization initially reduce test error and later increase it?",
        "Reduced variance can dominate initially. With excessive shrinkage squared "
        "bias can dominate instead.",
        "Which term vanishes for an unbiased predictor?",
        "Remove irreducible noise from expected loss to recover the remaining variance.",
    ),
)
