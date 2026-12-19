"""First statistics sequence. Keys use exact arithmetic on the displayed data."""

from fractions import Fraction
from math import comb, isqrt
from statistics import median, variance

import numpy as np

from .stats_model import lesson


def _exact(value: int | Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return sign + rf"\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def _mean(n: int) -> tuple[str, str]:
    if n < 8:
        times = [n + 2, n - 1, n + 2] if n < 5 else [n - 4, n + 5, n - 1, n + 2]
        return (
            f"Wait times in minutes were {times}. Find the arithmetic mean in minutes.",
            _exact(Fraction(sum(times), len(times))),
        )
    morning, evening = n + 1, n + 5
    return (
        f"Three morning deliveries averaged {morning} minutes and five evening deliveries "
        f"averaged {evening} minutes. What was the mean duration across all eight deliveries?",
        _exact(Fraction(3 * morning + 5 * evening, 8)),
    )


def _median(n: int) -> tuple[str, str]:
    if n < 8:
        scores = [n + 5, 1, n] if n < 5 else [n + 2, 1, n + 1, 99, 2, n]
        prompt = f"Find the median score among {scores}. Average the middle pair for an even count."
    else:
        scores = [1] * 3 + [n] * 4 + [n + 5] * 5 + [100] * 2
        prompt = (
            f"Three runners scored 1 point, four scored {n}, five scored {n + 5}, "
            "and two scored 100. Find the median score by averaging the middle pair."
        )
    return prompt, _exact(median(scores))


def _quartiles(n: int) -> tuple[str, str]:
    if n < 5:
        values = [1, 1, 3, n + 3, n + 4, n + 6]
    elif n < 8:
        values = [0, 2, 4, 5, 7, 2 * n, 2 * n + 1, 2 * n + 3]
    else:
        values = [0, 2, 6, 7, 8, 9, 2 * n + 1, 2 * n + 3, 2 * n + 6]
    prompt = f"A sensor recorded {values}. "
    if n >= 8:
        prompt += "Convert each reading to degrees by doubling it and adding 5. "
        values = [2 * v + 5 for v in values]
    prompt += (
        "Find the interquartile range (Q3 − Q1). Use the medians of the lower and upper "
        "halves, omitting the overall middle value if the count is odd."
    )
    half = len(values) // 2
    return prompt, _exact(median(values[-half:]) - median(values[:half]))


def _outliers(n: int) -> tuple[str, str]:
    if n >= 8:
        values = [2, 4, 5, 6, n + 4, 100]
        return (
            f"Route delays in minutes were {values}. Use the medians of the lower and upper "
            "halves as Q1 and Q3. Find the upper outlier fence Q3 + 1.5 × (Q3 − Q1).",
            _exact(n + 4 + Fraction(3 * n, 2)),
        )
    if n < 5:
        return (
            f"A box plot has Q1 = 10 and Q3 = {10 + n}. Find the upper fence Q3 + 1.5 × IQR.",
            _exact(10 + n + Fraction(3 * n, 2)),
        )
    return (
        f"Delivery times have Q1 = 12 and Q3 = {12 + n} minutes. "
        "Find the lower fence Q1 − 1.5 × IQR in minutes.",
        _exact(12 - Fraction(3 * n, 2)),
    )


def _variance(n: int) -> tuple[str, str]:
    if n < 5:
        values = [20 - n, 20, 20 + n]
    elif n < 8:
        values = [10 - n, 9, 10, 11, 10 + n]
    else:
        values = [2 - 3 * n, 2 - n, 2, 2, 2 + n, 2 + 3 * n]
    prompt = f"Temperature readings in °C were {values}. "
    if n >= 8:
        prompt += "Calibration adds 4°C to every reading. Use the corrected data. "
        values = [v + 4 for v in values]
    return prompt + "Compute the sample variance in °C² with denominator count minus one.", _exact(
        variance(values)
    )


def _sd(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"Trip times have sample variance {n * n} min². Find their sample SD in minutes.",
            str(n),
        )
    values = [15 - n, 15, 15 + n]
    prompt = f"Trip times in minutes were {values}. "
    if n >= 8:
        prompt += "Convert the observations to seconds. "
        values = [60 * v for v in values]
    spread = variance(values)
    root = isqrt(spread)
    if root * root != spread:
        raise ValueError("Standard deviation exercise needs a perfect-square sample variance")
    return (
        prompt + "Compute the sample standard deviation using count minus one for the variance.",
        str(root),
    )


def _zscore(n: int) -> tuple[str, str]:
    if n < 8:
        score = 50 + 2 * n if n < 5 else 50 - n
        return (
            f"A score of {score} comes from a population with mean 50 and standard deviation 2. "
            "Find the signed z score.",
            _exact(Fraction(score - 50, 2)),
        )
    return (
        f"A result has z score −1.5 in a population with mean 70 and standard deviation {n}. "
        "What was the original result?",
        _exact(70 - Fraction(3 * n, 2)),
    )


def _discrete(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A fair spinner awards either 0 or {n} points with equal probability. "
            "Find the expected points per spin.",
            _exact(Fraction(n, 2)),
        )
    if n < 8:
        return (
            f"A game pays 0, 4 or {n} points with probabilities 1/4, 1/4 and 1/2 respectively. "
            "Find the expected payout per round.",
            _exact(1 + Fraction(n, 2)),
        )
    return (
        f"A raffle pays {n} credits with probability 1/4, 2 credits with probability 1/2, "
        "and zero otherwise. A ticket costs 4 credits. Find the expected net gain per ticket.",
        _exact(Fraction(n, 4) - 3),
    )


def _binomial(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"Flip a fair coin independently {n} times. Find the probability of exactly one head.",
            _exact(Fraction(n, 2**n)),
        )
    if n < 8:
        return (
            f"Each of {n} independent attempts succeeds with probability 1/3. "
            "Find the probability of at least one success.",
            _exact(1 - Fraction(2, 3) ** n),
        )
    return (
        f"Each of {n} independent packages is late with probability 1/4. "
        "Find the probability that exactly two arrive late.",
        _exact(comb(n, 2) * Fraction(1, 4) ** 2 * Fraction(3, 4) ** (n - 2)),
    )


def _normal(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A continuous normal distribution puts {80 + n}% of its area below a cutoff. "
            "What probability lies above the cutoff?",
            _exact(Fraction(20 - n, 100)),
        )
    if n < 8:
        return (
            f"A normal distribution has {90 + n}% of its area below a point above its mean. "
            "What probability lies between that point and its mirror across the mean?",
            _exact(1 - 2 * Fraction(10 - n, 100)),
        )
    return (
        "A normally distributed fill weight falls within a symmetric tolerance around its mean "
        f"with probability {100 - 2 * n}%. Two independent jars follow this distribution. "
        "Find the probability that both exceed the upper tolerance limit.",
        _exact(Fraction(n, 100) ** 2),
    )


def _stderr(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"Average {n * n} independent observations from a population with standard deviation "
            "12 grams. Find the standard error of the mean in grams.",
            _exact(Fraction(12, n)),
        )
    if n < 8:
        return (
            f"A population has variance 64 grams². Take {n * n} independent draws from it. "
            "Find the standard error of their mean in grams.",
            _exact(Fraction(8, n)),
        )
    return (
        f"Independent measurements have standard deviation {n} grams. "
        "Find the smallest sample size giving a standard error of at most 0.5 grams.",
        str(4 * n * n),
    )


def _clt(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            "Independent orders have mean cost 100 and standard deviation 10 dollars. "
            f"For 100 orders, what z score represents a sample mean of {100 + n} dollars "
            "in the normal approximation?",
            str(n),
        )
    if n < 8:
        return (
            "Independent orders have mean cost 100 and standard deviation 20 dollars. "
            f"For {4 * n * n} orders, which sample mean in dollars corresponds to z = −1 "
            "in the normal approximation?",
            _exact(100 - Fraction(10, n)),
        )
    return (
        "Independent parcel weights each have mean 4 and standard deviation 2 kg. "
        f"For {n * n} parcels use the normal approximation to the total. "
        "What total weight in kg lies two standard deviations above its expected value?",
        str(4 * n * n + 4 * n),
    )


LESSONS = (
    lesson(
        "stats.mean",
        "Arithmetic mean",
        1,
        (),
        "Think of the mean as redistributing a total equally among observations.",
        "Give each observation equal weight, including every occurrence of a repeated value.",
        "Sharing 3, 4 and 11 minutes equally gives 18 ÷ 3 = 6 minutes per task.",
        _mean,
        "How many observations share the total?",
        "Add every observation and divide by the count.",
        "For each x return the mean of the three values x, 2 and 7.",
        lambda x: (x + 9) / 3,
        "What happens to the mean of five observations if one rises by 20?",
        "The total rises by 20 while the count stays five, so the mean rises by four.",
        "How many deliveries does each reported mean represent?",
        "Rebuild each group total by multiplying its count by its mean. Divide the combined "
        "total by the combined count.",
    ),
    lesson(
        "stats.median",
        "Median and resistance to extremes",
        1,
        ("stats.mean",),
        "The median locates the midpoint by rank after sorting.",
        "With an even count average the middle two observations. Ties still occupy separate ranks.",
        "The ordered list 1, 4, 8, 90 has median 6. Raising 90 to 900 leaves the middle pair "
        "unchanged.",
        _median,
        "What are the ranks of the middle observation or pair?",
        "Sort from low to high before choosing the center. With six values use ranks three and "
        "four.",
        "For each x find the median of −1, x and 2.",
        lambda x: np.clip(x, -1, 2),
        "Can moving a single extreme value ever change the median?",
        "Yes. In 1, 4, 9 moving 9 below 4 changes which observation occupies the middle rank.",
        "Which ranks lie at the boundary between two score groups?",
        "Add frequencies cumulatively. Locate both middle ranks and average the scores at those "
        "ranks.",
    ),
    lesson(
        "stats.quartiles",
        "Quartiles and interquartile range",
        1,
        ("stats.median",),
        "The interquartile range measures the distance between the centers of the lower and "
        "upper halves.",
        "Quartile conventions differ. Here we exclude an unpaired middle value before taking "
        "half medians.",
        "For 1, 2, 3, 5, 8, 9, 15 the half medians are 2 and 9. Their difference is 7.",
        _quartiles,
        "Where does each half of the ordered list begin and end?",
        "Find each half’s median separately, then subtract the lower one from the upper one.",
        "For each x find the IQR of 0, 1, 2, 3, 4+x² and 5+x².",
        lambda x: 3 + x**2,
        "How does multiplying all readings by a positive factor affect the IQR?",
        "Order stays fixed and both quartiles scale by the factor, so their difference scales too.",
        "Which part of the conversion changes distances between observations?",
        "Exclude the middle reading, find Q1 and Q3, then apply the same conversion to each "
        "before subtracting.",
    ),
    lesson(
        "stats.outliers",
        "Box plots and outlier fences",
        1,
        ("stats.quartiles",),
        "Outlier fences put the scale of the middle half to work when screening extreme "
        "observations.",
        "Flag points strictly beyond a fence. Investigate the measurement before deciding "
        "whether to remove it.",
        "With Q1 = 4 and Q3 = 8 the IQR is 4. The upper fence is 14. A reading of 15 merits a "
        "check.",
        _outliers,
        "Does the requested fence lie above Q3 or below Q1?",
        "Compute Q3 − Q1, multiply by 1.5, then move outward from the appropriate quartile.",
        "Return the upper fence for Q1 = x and Q3 = x+4.",
        lambda x: x + 10,
        "Is the largest observation always the upper whisker of a box plot?",
        "When the maximum exceeds the fence, the upper whisker ends at the largest observation "
        "within it.",
        "Do you need the largest delay itself to compute either half median?",
        "Take the middle of each three-value half. Add 1.5 times their difference to the upper "
        "median.",
    ),
    lesson(
        "stats.variance",
        "Sample variance",
        1,
        ("stats.mean",),
        "Variance measures spread by squaring distances from the mean so opposite deviations "
        "cannot cancel.",
        "For independent draws from the same population with finite variance, dividing by count "
        "minus one gives an unbiased variance estimate.",
        "The readings 2, 4, 6 have mean 4 and squared deviations 4, 0, 4. Their sample variance "
        "is 8 ÷ 2 = 4.",
        _variance,
        "What is the mean, and how far is each reading from it?",
        "Sum the squared deviations from the sample mean, then divide by one less than the "
        "sample size.",
        "Return the sample variance of 2−x, 2 and 2+x for each x.",
        lambda x: x**2,
        "Why does one observation fail to provide an estimate of sample variance?",
        "The observed value fixes the sample mean, leaving no independent deviation and a "
        "denominator of zero.",
        "How does shifting all temperatures affect their distances from the mean?",
        "Both the mean and every observation shift by four. Square the original deviations and "
        "divide by five.",
    ),
    lesson(
        "stats.sd",
        "Standard deviation and units",
        1,
        ("stats.variance",),
        "Standard deviation expresses spread in the original measurement units.",
        "Take the nonnegative square root of the variance. A change of units scales spread by "
        "the absolute conversion factor.",
        "A sample variance of 9 m² corresponds to a standard deviation of 3 m or 300 cm.",
        _sd,
        "Which operation reverses the squaring in variance?",
        "Compute the sample variance if needed, then take its nonnegative square root.",
        "For each x return the sample standard deviation of −x, 0 and x.",
        lambda x: np.abs(x),
        "Why is the standard deviation of three identical values zero?",
        "Each deviation from the mean is zero, so the variance and its square root both vanish.",
        "Can you calculate spread in minutes before changing units?",
        "Find the sample standard deviation in minutes, then multiply by the number of seconds "
        "per minute.",
    ),
    lesson(
        "stats.zscore",
        "Standardizing a measurement",
        1,
        ("stats.sd",),
        "A z score measures signed distance from the mean in standard deviations.",
        "Standardization requires positive standard deviation and keeps the sign of the deviation.",
        "A value of 44 with mean 50 and standard deviation 3 lies two standard deviations below "
        "the mean, giving z = −2.",
        _zscore,
        "Should the score be above or below zero?",
        "Subtract the population mean from the observation and divide by the population "
        "standard deviation.",
        "For each x return its z score relative to mean 1 and standard deviation 2.",
        lambda x: (x - 1) / 2,
        "Does a z score of zero mean the observation equals zero?",
        "It means the observation equals the mean. That mean can be any real number.",
        "Which direction from the mean does a negative z score indicate?",
        "Multiply z by the standard deviation to recover a signed distance. Add that distance "
        "to the mean.",
    ),
    lesson(
        "stats.discrete",
        "Discrete distributions and expectation",
        1,
        ("stats.mean",),
        "A discrete distribution assigns probabilities to distinct outcomes. Expectation "
        "weights each outcome by its probability.",
        "Probabilities are nonnegative and sum to one. Count each outcome exactly once.",
        "A prize of 6 with probability 1/4 and zero otherwise has expected value 6 × 1/4 = 1.5.",
        _discrete,
        "How much does each possible outcome contribute on average?",
        "Multiply each payout by its probability, including the zero payout, and add the products.",
        "For each x return expected payout if the prizes are x with probability 1/4 and 3 "
        "otherwise.",
        lambda x: 0.25 * x + 2.25,
        "Must a single play ever pay the expected amount?",
        "No. A fair game paying only zero or two has expected payout one even though that "
        "payout is impossible.",
        "Do you pay the entry cost even when you win nothing?",
        "Compute the probability-weighted payout, then subtract the certain cost of one ticket.",
    ),
    lesson(
        "stats.binomial",
        "Counting binomial successes",
        1,
        ("stats.discrete",),
        "A binomial variable counts successes in a fixed number of independent trials with the "
        "same success probability.",
        "For exactly k successes, multiply the probability of one such sequence by the number "
        "of choices of k positions.",
        "Exactly two heads in three fair flips occurs as HHT, HTH or THH. Each has probability "
        "1/8, giving 3/8.",
        _binomial,
        "Is the event a particular count, or everything except zero successes?",
        "For one success multiply the number of positions by the chance of one specific "
        "sequence. For at least one, subtract the chance of all failures from one.",
        "For p = 1/(1+exp(−x)), return the probability of exactly one success in two "
        "independent trials.",
        lambda x: 2 * np.exp(-x) / (1 + np.exp(-x)) ** 2,
        "Why might sampling colored balls without replacement violate the binomial assumptions?",
        "The remaining color proportions change after a draw, so the next success probability "
        "can depend on earlier outcomes.",
        "How many different pairs of packages could be late?",
        "Multiply the number of unordered pairs by the probability that those two are late and "
        "all remaining packages are on time.",
    ),
    lesson(
        "stats.normal",
        "Normal curves and tail areas",
        1,
        ("stats.zscore", "stats.discrete"),
        "Probability under a normal curve is area, with matching areas on opposite sides of the "
        "mean.",
        "A single value has probability zero under a continuous normal law. Strict and "
        "inclusive cutoffs therefore give equal areas.",
        "If 94% of the curve lies below an upper cutoff, the right tail has area 0.06. Its "
        "mirror leaves another 0.06 in the left tail.",
        _normal,
        "Which areas together cover the whole curve?",
        "Subtract the supplied cumulative probability from one. For the central interval remove "
        "both symmetric tails.",
        "Given a left tail of 1/(2+exp(x)), return the area between symmetric cutoffs.",
        lambda x: 1 - 2 / (2 + np.exp(x)),
        "Does a z score by itself guarantee a normal tail probability?",
        "Standardizing changes location and scale but preserves distribution shape. A skewed "
        "population can have different tails.",
        "Which fraction of the probability outside tolerance belongs to the upper tail?",
        "Split the outside area evenly. Independence lets you multiply the two upper-tail "
        "probabilities.",
    ),
    lesson(
        "stats.stderr",
        "Standard error of a sample mean",
        1,
        ("stats.sd", "stats.discrete"),
        "The standard error describes how sample means vary across repeated samples of the same "
        "size.",
        "For independent draws with common standard deviation σ, the mean has standard error σ "
        "divided by the square root of the sample size.",
        "With σ = 15 grams and 25 independent draws, the sample mean has standard error 15 ÷ 5 "
        "= 3 grams.",
        _stderr,
        "Were you given the variance or the standard deviation of individual observations?",
        "Take the square root of a supplied variance first. Divide the resulting standard "
        "deviation by the square root of the count.",
        "For population standard deviation abs(x), return the standard error of a mean of 16 "
        "independent draws.",
        lambda x: np.abs(x) / 4,
        "How many times as many independent observations halve the standard error?",
        "Four times as many observations double the square root of the count, halving the "
        "standard error.",
        "How large must the square root of the sample size be?",
        "Divide the population standard deviation by the target error. Square that ratio and "
        "round up to an integer if needed.",
    ),
    lesson(
        "stats.clt",
        "Central limit theorem",
        1,
        ("stats.stderr", "stats.normal"),
        "With enough independent draws, the standardized sample mean approaches a standard "
        "normal distribution.",
        "The classical theorem assumes identically distributed independent draws with finite, "
        "positive variance. Strong skew can slow the approximation.",
        "For population mean 30 and standard deviation 8, a mean of 32 across 64 draws lies two "
        "standard errors above 30.",
        _clt,
        "What scale describes the sample mean of many orders?",
        "Use the standard error as the scale. Subtract the population mean and divide by that "
        "scale for z, or reverse those steps to recover a sample mean.",
        "For samples of 25 independent draws with mean 4 and SD 10, standardize each possible "
        "sample mean x.",
        lambda x: (x - 4) / 2,
        "Does taking larger samples make the individual observations normally distributed?",
        "The distribution of standardized averages approaches normality. The original "
        "population need not change.",
        "How does the total relate to the sample mean for a fixed sample size?",
        "Multiply the individual mean by the count. For independent weights, variances add, so "
        "multiply the individual standard deviation by the square root of the count.",
    ),
)
