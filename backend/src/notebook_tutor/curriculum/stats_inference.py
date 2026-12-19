"""Exact, parameterized inference problems. Critical values are supplied explicitly."""

from fractions import Fraction

import numpy as np

from .stats_model import lesson


def _ratio(numerator: int, denominator: int) -> str:
    value = Fraction(numerator, denominator)
    if value.denominator == 1:
        return str(value.numerator)
    return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


def _ci(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"Sixteen independent normal observations have mean {n} and known population "
            "standard deviation 4. With critical value 2, find the upper confidence limit "
            "for the population mean.",
            str(n + 2),
        )
    if n <= 7:
        return (
            f"A random sample of 25 from a normal population has mean {3 * n}. "
            "The known population variance is 100. Use critical value 2 and find the "
            "lower confidence limit for the mean.",
            str(3 * n - 4),
        )
    return (
        f"In 25 independent bivariate normal pairs, mean A minus mean B is {4 * n - 10}. "
        "Known population variances are 25 and 16, with covariance 8. Find the upper "
        "confidence limit for the mean paired difference using critical value 2.",
        str(4 * n - 8),
    )


def _t_interval(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"Nine independent normal observations have mean {4 * n} and sample SD 4. "
            "Use t critical value 2.25 and give the lower confidence limit for the mean.",
            str(4 * n - 3),
        )
    if n <= 7:
        return (
            f"Nine independent normal measurements have mean {4 * n}. Squared deviations "
            "from this mean sum to 128. Using t critical value 2.25, find the upper "
            "confidence limit for the population mean.",
            str(4 * n + 3),
        )
    return (
        "Two independent normal samples of eight each come from populations with equal "
        f"variance. Their sample variances are 7 and 25. Mean A minus mean B is {5 * n}. "
        "Using pooled t critical value 2.25, find the lower limit for μA − μB.",
        _ratio(10 * n - 9, 2),
    )


def _null_test(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A normal sensor has known SD 8. Sixteen independent readings average {10 + 2 * n}. "
            "For H₀ that the mean is 10, find the signed z statistic.",
            str(n),
        )
    if n <= 7:
        return (
            f"Nine independent draws from a normal population average {30 - 3 * n}. "
            "Population variance is 81. Test μ = 30 against μ < 30. "
            "What signed z statistic should be compared to the lower cutoff?",
            str(-n),
        )
    return (
        "Two independent normal samples A and B have sizes 9 and 2, known population "
        f"SDs 3 and 4, and means {6 * n + 12} and 10. Find the signed z statistic for "
        "the null claim μA − μB = 2.",
        str(2 * n),
    )


def _pvalue(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A coin gives {n} heads in {n} independent tosses. Under a fair-coin null, "
            "find the exact upper-tail p-value for an excess of heads.",
            _ratio(1, 2**n),
        )
    if n <= 7:
        return (
            f"A fair-coin null is tested with {n + 1} independent flips, all tails. "
            "Using absolute distance of the head count from its null mean, find the "
            "exact two-sided p-value.",
            _ratio(2, 2 ** (n + 1)),
        )
    m = n + 4
    return (
        f"There are {m - 1} heads in {m} independent flips. Under the fair-coin null, "
        "use absolute distance from the expected head count as the test statistic. "
        "What is the exact two-sided p-value, including ties?",
        _ratio(2 * (m + 1), 2**m),
    )


def _power(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"At a specified alternative a test has type II error probability {n}/20. "
            "What is the power at that alternative?",
            _ratio(20 - n, 20),
        )
    if n <= 7:
        return (
            "A test for excess successes rejects only if both of two independent trials "
            f"succeed. Under the alternative the success probability is {n}/10 per trial. "
            "Find the power.",
            _ratio(n * n, 100),
        )
    return (
        "To test for excess successes, reject if at least two of three independent trials "
        f"succeed. At a true success probability of {n}/12, what is the power?",
        _ratio(n * n * (36 - 2 * n), 12**3),
    )


def _bayes(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            "Prior odds of a defect versus no defect are 1 to 4. A positive signal is "
            f"{n} times as likely under a defect. Find the posterior probability of a defect.",
            _ratio(n, n + 4),
        )
    if n <= 7:
        return (
            f"Of every 100 parts, {n} are defective. A screen flags 80% of defective parts "
            "and 20% of good parts. A random part is flagged. What is the probability it "
            "is defective?",
            _ratio(4 * n, 100 + 3 * n),
        )
    return (
        f"Prior defect probability is {n}/40. Two screens are independent conditional "
        "on defect status. Each flags 80% of defective parts and 20% of good parts. "
        "If both flag a random part, find the posterior defect probability.",
        _ratio(16 * n, 40 + 15 * n),
    )


def _anova(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A one-way ANOVA reports between-group mean square {3 * n} and within-group "
            "mean square 3. Find the F statistic.",
            str(n),
        )
    if n <= 7:
        return (
            f"One-way ANOVA on 15 observations in three groups gives between-group "
            f"sum of squares {4 * n} and residual sum of squares 24. Compute F.",
            str(n),
        )
    return (
        f"Three groups of four have means {15 - n}, 15, and {15 + n}. The total within-group "
        "sum of squares is 18. Compute the one-way ANOVA F statistic.",
        str(2 * n * n),
    )


def _chi_square(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"Two categories are equally likely under the null. Counts are {20 + n} and "
            f"{20 - n}. Find Pearson’s chi-square statistic without continuity correction.",
            _ratio(n * n, 10),
        )
    if n <= 7:
        return (
            f"Counts of two outcomes are {20 + n} and {60 - n}. The null assigns probabilities "
            "1/4 and 3/4 in this order. Compute Pearson’s uncorrected chi-square statistic.",
            _ratio(n * n, 15),
        )
    return (
        f"A two-by-two table has rows ({25 + n}, {25 - n}) and ({25 - n}, {25 + n}). "
        "For independence, compute Pearson’s chi-square statistic without continuity correction.",
        _ratio(4 * n * n, 25),
    )


def _multiplicity(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"Use equal Bonferroni thresholds for {n} tests. What per-test level "
            "controls familywise error at 0.05?",
            _ratio(1, 20 * n),
        )
    if n <= 7:
        return (
            f"A family contains {n} tests. One raw p-value is 0.01. "
            "Find its Bonferroni-adjusted p-value.",
            _ratio(n, 100),
        )
    return (
        f"Four ordered p-values are 0.02, {n}/100, 0.20 and 0.40. Find the second "
        "Holm-adjusted p-value, including the running-maximum step.",
        _ratio(3 * n, 100),
    )


def _beta(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A uniform Beta(1,1) prior meets {n} successes in ten independent Bernoulli "
            "trials with common success probability p. Find the posterior mean of p.",
            _ratio(n + 1, 12),
        )
    if n <= 7:
        return (
            f"A Beta(2,3) prior is updated with {n} successes and {20 - n} failures "
            "in conditionally independent trials. Find the posterior mean success probability.",
            _ratio(n + 2, 25),
        )
    return (
        "A Beta prior has mean 3/4 and shape parameters summing to 8. Two batches "
        f"of conditionally independent Bernoulli trials share p. The first has 3 successes "
        f"in 10 and the second has {n} in 12. Find the posterior mean of p.",
        _ratio(9 + n, 30),
    )


def _predictive(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"The posterior for a success probability p is Beta({n},4). "
            "What is the posterior predictive probability of success on the next trial?",
            _ratio(n, n + 4),
        )
    if n <= 7:
        return (
            f"The posterior for p is Beta({n},3). Two future Bernoulli trials share p "
            "and are independent conditional on p. Find the predictive probability of "
            "exactly one success.",
            _ratio(6 * n, (n + 3) * (n + 4)),
        )
    return (
        f"A uniform prior for p is updated with {n} successes in 12 trials. All trials "
        "are independent given p. Find the predictive probability of exactly two successes "
        "in three new trials sharing the same p.",
        _ratio(3 * (n + 1) * (n + 2) * (13 - n), 14 * 15 * 16),
    )


def _likelihood(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"All {n} independent trials succeed. For Bernoulli models with p₁ = 2/3 "
            "and p₀ = 1/3, find the likelihood ratio L₁/L₀.",
            str(2**n),
        )
    if n <= 7:
        return (
            f"There are two successes and {n} failures in independent trials. "
            "For p₁ = 2/3 and p₀ = 1/3, find the ratio L₁/L₀.",
            _ratio(1, 2 ** (n - 2)),
        )
    return (
        "Two independent groups use success probabilities (2/3, 1/3) under model 1 "
        f"and (1/3, 2/3) under model 0. Group A records {n} successes and two failures. "
        "Group B records one success and three failures. Trials are independent. "
        "Compute joint L₁/L₀.",
        str(2**n),
    )


def _normal_update(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"The mean μ has normal prior with mean 0 and variance 1. One observation "
            f"from N(μ, variance 1) equals {n}. Find the posterior mean.",
            _ratio(n, 2),
        )
    if n <= 7:
        return (
            "Start with normal prior mean 0 and variance 1 for μ. Four conditionally "
            f"independent normal observations with mean μ and variance 1 average {n}. "
            "Find the posterior mean.",
            _ratio(4 * n, 5),
        )
    return (
        "A normal prior for μ has mean 2 and variance 4. Two conditionally independent "
        f"normal instruments with common mean μ return {n} and {2 * n}, with known "
        "variances 1 and 4 respectively. Find the posterior mean.",
        _ratio(2 + 6 * n, 6),
    )


LESSONS = (
    lesson(
        "stats.ci",
        "Confidence intervals for a mean",
        1,
        ("stats.clt", "stats.variance"),
        "A confidence procedure covers the fixed parameter in a specified fraction of "
        "repeated samples.",
        "For independent normal observations with known SD σ, use mean ± critical value × σ/√N.",
        "With mean 12, σ = 6 and N = 36, a critical value of 2 gives the interval [10, 14].",
        _ci,
        "Which standard error measures the uncertainty of the mean?",
        "Take the square root of the population variance before dividing by √N. Add the "
        "margin for the upper limit or subtract it for the lower limit.",
        "For means x, known SD 8 and N = 16, return the upper limit with critical value 1.96.",
        lambda x: x + 1.96 * 8 / 4,
        "Why can a paired analysis be more precise than treating the samples as independent?",
        "Positive within-pair covariance reduces the variance of a difference. Ignoring it "
        "overstates uncertainty.",
        "Treat each pair as a single observation of A − B.",
        "Use Var(A − B) = Var(A) + Var(B) − 2 Cov(A,B). Divide by the number of pairs before "
        "taking the square root.",
    ),
    lesson(
        "stats.t_interval",
        "Student t intervals",
        1,
        ("stats.ci",),
        "Estimating a normal population SD introduces uncertainty captured by the t distribution.",
        "With independent normal observations, the one-sample pivot uses sample SD and N − 1 "
        "degrees of freedom.",
        "For N = 16, sample SD 8 and critical value 2.1, the margin is 2.1 × 8/4 = 4.2.",
        _t_interval,
        "Is the spread given as an SD or as a sum of squared deviations?",
        "Sample variance is the sum of squared deviations divided by N − 1. The margin is t "
        "times the sample SD divided by √N.",
        "For means x and sample SD 6 across 9 observations, return lower limits using "
        "critical value 2.3.",
        lambda x: x - 2.3 * 6 / 3,
        "Why does the pooled two-sample interval need an equal-variance assumption?",
        "Pooling estimates a common variance. With unequal variances that model can misstate "
        "the standard error and invalidate the t calibration.",
        "Combine the variance estimates before calculating the uncertainty of the difference.",
        "Weight each sample variance by its degrees of freedom and divide by their sum. The "
        "squared standard error is pooled variance times (1/N₁ + 1/N₂).",
    ),
    lesson(
        "stats.null_test",
        "Testing a null mean",
        1,
        ("stats.zscore", "stats.clt"),
        "A signed z statistic measures departure from the null in standard errors.",
        "With normal sampling and known variance, select the rejection tail from the "
        "alternative before looking at the observations.",
        "A mean of 16 against a null mean of 20 and SE 2 gives z = −2. A lower-tail test uses "
        "that negative sign.",
        _null_test,
        "What value would the sample mean be centered on under the null?",
        "Subtract the null mean from the observed mean and divide by the population SD "
        "divided by √N.",
        "For sample means x, null mean 1, known SD 4 and sample size 9, return signed z "
        "statistics.",
        lambda x: (x - 1) * 3 / 4,
        "What goes wrong if you choose the one-sided direction after seeing the sign?",
        "Choosing whichever tail is favorable makes both tails potential rejection regions, "
        "increasing type I error beyond the nominal one-sided level.",
        "Which difference does the null predict? Keep A and B in the stated order.",
        "For independent means, add their sampling variances σ²/N. Divide the observed "
        "difference minus the null difference by the resulting standard error.",
    ),
    lesson(
        "stats.pvalue",
        "Exact p-values",
        1,
        ("stats.null_test",),
        "A p-value is the null probability of a test statistic at least as extreme as observed.",
        "The definition of extreme follows the preselected statistic and includes tied "
        "outcomes for these discrete tests.",
        "For two heads in two fair flips, the upper-tail probability is 1/4. The two-sided "
        "distance test also counts two tails, giving 1/2.",
        _pvalue,
        "Mark every head count at least as extreme as the observation.",
        "For fair flips each sequence has probability 1/2ᴺ. With absolute distance, count "
        "equally extreme observations at both ends.",
        "For signed test values x, return the exact fraction of null values [−2, −1, 0, 1, 2] "
        "with absolute value at least |x|.",
        lambda x: np.mean(np.abs(np.arange(-2, 3)) >= np.abs(x[:, None]), axis=1),
        "Does a p-value of 0.03 give a 3% chance that the null is true?",
        "It conditions on the null and measures a tail probability. A posterior probability "
        "of the null needs a prior and a likelihood under alternatives.",
        "At each extreme include both the unanimous outcomes and those with one exception.",
        "There are N ways to choose the lone exception. Add the unanimous sequence on each "
        "side, then divide the combined count by 2ᴺ.",
    ),
    lesson(
        "stats.power",
        "Error rates and power",
        1,
        ("stats.pvalue",),
        "Type I error is rejection under a true null. Power is rejection at a specified "
        "alternative.",
        "For a fixed rejection rule, power equals one minus the type II error probability at "
        "that same alternative.",
        "Rejecting after two heads has probability 1/4 under a fair coin and power 0.64 when "
        "the head probability is 0.8.",
        _power,
        "Under which distribution should the rejection probability be calculated?",
        "At the given alternative, add probabilities of rejecting outcomes. For independent "
        "trials, the probability of two successes is p².",
        "For success logits x, compute the power of rejecting only after two independent "
        "successes. Use p = 1/(1+exp(−x)).",
        lambda x: 1 / (1 + np.exp(-x)) ** 2,
        "Can two tests with the same type I error have different power?",
        "Their rejection sets may have equal null mass but different mass under the alternative.",
        "Separate the cases of exactly two and exactly three successes.",
        "For success probability p, sum 3p²(1−p) and p³. The factor three locates the failure.",
    ),
    lesson(
        "stats.bayes",
        "Bayes odds and base rates",
        1,
        ("stats.mean",),
        "Posterior odds equal prior odds multiplied by the likelihood ratio of the evidence.",
        "Both conditional likelihoods must refer to the same observation. Convert odds o back "
        "to probability using o/(1+o).",
        "Prior odds 1 to 9 and a likelihood ratio of 3 give posterior odds 1 to 3, or "
        "probability 1/4.",
        _bayes,
        "How often would the same observation occur without the defect?",
        "Divide the true-positive rate by the false-positive rate. Multiply prior odds by "
        "this ratio, then convert the result to probability.",
        "For prior log odds x and likelihood ratio 3, return posterior probabilities.",
        lambda x: 3 * np.exp(x) / (1 + 3 * np.exp(x)),
        "Why can many flagged parts be good even with a sensitive screen?",
        "If defects are rare, a modest false-positive rate applied to the much larger good "
        "population can dominate the flags.",
        "Write the likelihood of both positive results under each possible status.",
        "Conditional independence makes each joint likelihood a product. Multiply the prior "
        "odds by both likelihood ratios before converting to probability.",
    ),
    lesson(
        "stats.anova",
        "One-way ANOVA",
        2,
        ("stats.t_interval", "stats.pvalue"),
        "The F statistic compares variation among group means to variation within groups.",
        "For independent normal errors of equal variance, the equal-means null gives an F "
        "distribution with k − 1 and N − k degrees of freedom.",
        "With three groups and twelve observations, sums of squares 20 between and 18 within "
        "give F = (20/2)/(18/9) = 5.",
        _anova,
        "Are the supplied quantities already divided by their degrees of freedom?",
        "Divide each sum of squares by its own degrees of freedom. Form the ratio of "
        "between-group to within-group mean squares.",
        "For three groups of size four with means −x, 0, x and residual mean square 2, return F.",
        lambda x: 2 * x**2,
        "If the global F test rejects, does every pair of means differ?",
        "The null asserts equality of all means. A single distinct mean can drive rejection, "
        "and locating differences requires contrasts with appropriate error control.",
        "Find the grand mean first. Each group mean represents four observations.",
        "Sum each squared group-mean deviation times its group size. Divide by k − 1, then "
        "divide by the residual mean square.",
    ),
    lesson(
        "stats.chi_square",
        "Pearson chi-square tests",
        2,
        ("stats.pvalue", "stats.variance"),
        "Pearson’s statistic sums squared observed-minus-expected counts scaled by their "
        "expected counts.",
        "The usual chi-square approximation needs independent observations, mutually "
        "exclusive categories and sufficiently large expected counts.",
        "Counts 12 and 8 against expectations 10 and 10 contribute 4/10 each, giving 0.8.",
        _chi_square,
        "What counts does the null predict before seeing the discrepancies?",
        "Multiply total count by each null probability. For each cell compute (O − E)²/E, "
        "then sum.",
        "For two counts 10+x and 10−x with equal expected counts of 10, return the "
        "uncorrected statistic.",
        lambda x: x**2 / 5,
        "Why do smaller expected counts make the same absolute discrepancy count more?",
        "Under count sampling the scale of fluctuations depends on expected frequency, so "
        "dividing squared discrepancies by expectation standardizes their contributions.",
        "Build the row and column margins before filling in expected counts.",
        "Under independence Eᵢⱼ equals row total times column total divided by the grand "
        "total. Use all four Pearson contributions.",
    ),
    lesson(
        "stats.multiplicity",
        "Familywise error control",
        2,
        ("stats.pvalue", "stats.power"),
        "Familywise error is the probability of at least one false rejection in a family of tests.",
        "Bonferroni controls it by a union bound for valid p-values, even under dependence.",
        "Five tests at per-test level 0.01 have familywise error at most 0.05 by summing the "
        "individual error bounds.",
        _multiplicity,
        "Are you adjusting the threshold or the reported p-value?",
        "For m tests divide the family level by m for a common threshold. Multiply a raw "
        "p-value by m and cap at one for its adjusted value.",
        "Convert logits x to raw p-values using 1/(1+exp(−x)). Return Bonferroni-adjusted "
        "values for three tests.",
        lambda x: np.minimum(1, 3 / (1 + np.exp(-x))),
        "Why can a Bonferroni bound be conservative for correlated tests?",
        "The sum of the event probabilities counts overlapping false rejections multiple "
        "times, whereas the union counts each outcome once.",
        "At each ordered p-value, how many hypotheses remain?",
        "At rank j multiply by m − j + 1. Take the largest product through the requested rank "
        "and cap at one.",
    ),
    lesson(
        "stats.beta_binomial",
        "Beta–Bernoulli conjugacy",
        2,
        ("stats.bayes",),
        "A Beta prior updated by Bernoulli observations yields another Beta distribution.",
        "With trials independent given a common p, add successes to the first shape and "
        "failures to the second.",
        "A Beta(2,2) prior and three successes in four trials give Beta(5,3), whose mean is 5/8.",
        _beta,
        "How many successes and how many failures were observed?",
        "For posterior shapes a and b, the mean is a/(a+b). Include the prior shapes in both "
        "the update and the total.",
        "For a Beta(2,3) prior and x² successes in x² + 4 trials, return the posterior mean "
        "when x is an integer and evaluate the same formula on the whole grid.",
        lambda x: (2 + x**2) / (9 + x**2),
        "Why does a stronger prior with the same mean resist the data more?",
        "The prior mean receives weight proportional to the sum of its shapes, relative to "
        "the sample size.",
        "Recover the two prior shapes from their sum and the prior mean.",
        "Multiply the prior shape sum by the prior mean to find the first shape. Add all "
        "successes and divide by prior shape sum plus total trials.",
    ),
    lesson(
        "stats.posterior_predictive",
        "Posterior predictive dependence",
        2,
        ("stats.beta_binomial",),
        "Prediction averages each future outcome’s conditional probability over the parameter "
        "posterior.",
        "Trials independent given a shared random probability are generally dependent after "
        "that probability is integrated out.",
        "With Beta(1,1), a success has probability 1/2. After that success the predictive "
        "probability becomes 2/3, so two successes have probability 1/3.",
        _predictive,
        "How would observing the first future outcome change the next prediction?",
        "For Beta(a,b), predict success with a/(a+b). Update the shapes along each ordered "
        "outcome sequence and add probabilities of disjoint sequences.",
        "For posterior Beta(1+x², 2), return the predictive probability of two successive "
        "successes.",
        lambda x: (1 + x**2) * (2 + x**2) / ((3 + x**2) * (4 + x**2)),
        "What does squaring the posterior mean miss when predicting two successes?",
        "The probability is E[p²]. The difference from E[p]² is posterior variance, which "
        "quantifies the effect of the shared unknown p.",
        "Update the prior using the observed data, then follow one future ordering with two "
        "successes and one failure.",
        "For updated shapes a,b and total t, one such ordering has probability a(a+1)b "
        "divided by t(t+1)(t+2). Count all three orderings.",
    ),
    lesson(
        "stats.likelihood_ratio",
        "Simple likelihood ratios",
        2,
        ("stats.bayes", "stats.power"),
        "A likelihood ratio measures how strongly the observed data favor one specified model "
        "over another.",
        "For independent observations under both models, multiply the per-observation ratios "
        "in the same numerator-to-denominator direction.",
        "With p₁ = 0.8 and p₀ = 0.4, one success contributes 2 and one failure contributes "
        "1/3. Together the ratio is 2/3.",
        _likelihood,
        "Which model supplies the numerator for each observed outcome?",
        "Raise p₁/p₀ to the success count and (1−p₁)/(1−p₀) to the failure count. Multiply "
        "the contributions.",
        "For log likelihood differences x = log L₁ − log L₀, return likelihood ratios.",
        lambda x: np.exp(x),
        "When does a likelihood ratio equal the posterior odds between two simple models?",
        "Bayes multiplies the ratio by prior odds, so they coincide when the models have "
        "equal positive prior probabilities.",
        "Which group reverses the two success probabilities?",
        "Compute each group’s ratio using its own model assignments. Multiply the two ratios "
        "because the groups are independent.",
    ),
    lesson(
        "stats.normal_update",
        "Gaussian precision weighting",
        2,
        ("stats.bayes", "stats.variance"),
        "A normal prior on a mean and normal observations with known variances give a normal "
        "posterior.",
        "With conditional independence, add precisions (reciprocals of variances) and weight "
        "each mean or observation by its precision.",
        "Prior mean 2 with variance 4 and observation 7 with variance 1 give posterior mean "
        "(2/4 + 7)/(1/4 + 1) = 6.",
        _normal_update,
        "How much precision does each observation add?",
        "Divide the sum of precision-weighted values, including the prior mean, by total "
        "precision. A sample mean of N observations has variance σ²/N.",
        "For prior mean 1 and variance 2, return the posterior mean after observing x with "
        "variance 1.",
        lambda x: (0.5 + x) / 1.5,
        "Why can this update become overconfident for repeated readings of the same noisy signal?",
        "Shared noise violates conditional independence. Adding marginal precisions then "
        "counts redundant evidence more than once and understates uncertainty.",
        "Treat the prior and each instrument as separate contributions.",
        "Divide each value by its own variance. Sum these contributions and divide by the sum "
        "of all three reciprocals.",
    ),
)
