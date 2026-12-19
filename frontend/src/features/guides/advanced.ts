import type { Guide } from "./types";

export const advanced: Guide[] = [
  {
    subject: "Statistics",
    intro:
      "Start with one list of observations. Learn to describe its center and spread, then ask what might change in another sample. In each example, identify what was measured, which quantity is unknown and what the answer’s units should be.",
    chapters: [
      {
        title: "Sharing a total equally",
        text: "Three jobs took 2, 5 and 8 minutes. Imagine moving minutes from the longest job to the shortest until all three take the same time. The common time is the arithmetic mean.",
        terms: [
          ["Observation", "One measured value, such as the duration of a job."],
          ["Sample size n", "The number of observations, including repeats."],
          ["Sample mean x̄", "Read “x bar.” The total of the sample divided by its size."],
        ],
        steps: [
          [
            String.raw`\sum_{i=1}^3 x_i=2+5+8=15`,
            "The large sigma asks you to add. The index i labels jobs 1 through 3.",
          ],
          [
            String.raw`\bar x=\frac{15}{3}=5`,
            "Splitting 15 minutes into three equal shares gives 5 minutes per job.",
          ],
        ],
        why: [
          "Why count repeated values?",
          "Two jobs that each took five minutes used ten minutes together. Removing a duplicate would change both the work done and the number of jobs.",
        ],
        check: [
          "A fourth job takes 9 minutes. What is the new mean?",
          "Add 9 to the old total of 15. Divide 24 by the new count of 4 to get 6 minutes.",
        ],
        skill: "stats.mean",
      },
      {
        title: "Finding the middle observation",
        text: "If five deliveries take 3, 30, 2, 7 and 4 minutes, a single long delay can pull the mean upward. Sort the times to see what a delivery in the middle actually took.",
        terms: [
          ["Order statistic", "A value identified by its position after sorting."],
          [
            "Median",
            "The middle ordered value, or the mean of the central pair when the count is even.",
          ],
          ["Robustness", "Resistance of a summary to a small number of extreme changes."],
        ],
        steps: [
          [
            String.raw`2,3,\boxed{4},7,30`,
            "The third value has two observations on each side, so the median is 4 minutes.",
          ],
          [
            String.raw`\bar x=(2+3+4+7+30)/5=9.2`,
            "The long delay affects the shared total and brings the mean above four of the five times.",
          ],
        ],
        why: [
          "What if 30 becomes 300?",
          "It stays in the last position. The middle value stays 4, while the total rises by 270 and the mean rises by 54.",
        ],
        check: [
          "What happens if we remove 30?",
          "Four values remain. Average the second and third values, 3 and 4, to get 3.5 minutes.",
        ],
        skill: "stats.median",
      },
      {
        title: "Locating the middle half",
        text: "Quartiles divide an ordered sample into roughly four parts. For this course, split at the middle and omit the middle observation when the count is odd.",
        terms: [
          ["First quartile Q₁", "Median of the lower half under this convention."],
          ["Third quartile Q₃", "Median of the upper half."],
          ["Interquartile range (IQR)", "Distance between the first and third quartiles."],
        ],
        steps: [
          [
            String.raw`1,2,4\quad 5\quad 7,8,12`,
            "The overall median is 5. The lower and upper groups each have three values.",
          ],
          [
            String.raw`Q_1=2,\quad Q_3=8,\quad \mathrm{IQR}=8-2=6`,
            "Read the middle value in each group. Their separation is six measurement units.",
          ],
        ],
        why: [
          "Why does my spreadsheet give another number?",
          "Software can interpolate between neighboring ranks. Small samples show the biggest differences between conventions, so report which one you used.",
        ],
        check: [
          "Find the IQR of 1, 4, 6, 7, 10, 20.",
          "The two halves are 1, 4, 6 and 7, 10, 20. Their medians are 4 and 10, giving an IQR of 6.",
        ],
        skill: "stats.quartiles",
      },
      {
        title: "Reading a box plot",
        text: "The box shows the middle half of the data. A common convention uses its width to flag values far beyond either end for investigation.",
        terms: [
          ["Fence", "A numerical cutoff for flagging a possible outlier."],
          [
            "Whisker",
            "A line reaching to the most extreme observed value still inside the fences.",
          ],
          ["Outlier", "An observation unusually far from the others under a stated rule."],
        ],
        steps: [
          [
            String.raw`Q_1=4,\quad Q_3=10,\quad 1.5(10-4)=9`,
            "One and a half box widths give a buffer of 9 on each side.",
          ],
          [
            String.raw`4-9=-5,\quad 10+9=19`,
            "Values below −5 or above 19 are flagged. A value exactly on a fence stays inside.",
          ],
        ],
        why: [
          "Should I delete a flagged value?",
          "First check how it was recorded. A misplaced decimal and a genuine unusually slow delivery call for different responses.",
        ],
        check: [
          "If the largest values are 15, 18 and 27, where does the upper whisker end?",
          "It ends at 18, the largest observation at or below 19. Plot 27 separately.",
        ],
        skill: "stats.outliers",
      },
      {
        title: "Measuring spread with squared distances",
        text: "Consider three readings of 3, 5 and 7 grams. Their mean is 5. Positive and negative differences cancel when added, so square each difference before measuring the spread.",
        terms: [
          ["Deviation", "A measurement minus the sample mean."],
          ["Sample variance s²", "The sum of squared deviations divided by n − 1."],
          [
            "Degrees of freedom",
            "The number of independent directions of variation left after imposing constraints.",
          ],
        ],
        steps: [
          [
            String.raw`(3-5)^2+(5-5)^2+(7-5)^2=8`,
            "The deviations are −2, 0 and 2 grams. Each outer value contributes 4 squared grams.",
          ],
          [
            String.raw`s^2=\frac{8}{3-1}=4\ \mathrm{g}^2`,
            "Estimating the mean from the same three readings leaves two degrees of freedom.",
          ],
        ],
        why: [
          "Why divide by n − 1?",
          "The deviations must sum to zero. Once two are known, the third is fixed. For independent identically distributed observations with finite variance, dividing by n − 1 corrects the average downward bias from fitting the mean.",
        ],
        check: [
          "What is the sample variance of 4, 4 and 4?",
          "Each reading equals the mean, so all squared deviations vanish. Zero divided by two is zero.",
        ],
        skill: "stats.variance",
      },
      {
        title: "Putting spread back into familiar units",
        text: "A variance measured in squared minutes is awkward to compare with a trip time. Take its nonnegative square root to express the spread in minutes again.",
        terms: [
          ["Standard deviation s", "The positive or zero square root of sample variance."],
          ["Scale factor", "The multiplier applied when changing units."],
          ["Translation", "Adding a common constant to every observation."],
        ],
        steps: [
          [
            String.raw`s^2=9\ \mathrm{min}^2,\quad s=\sqrt{9}=3\ \mathrm{min}`,
            "A three-minute deviation contributes nine squared minutes.",
          ],
          [
            String.raw`s_{\mathrm{seconds}}=60\cdot3=180`,
            "Each minute contains 60 seconds, so every distance from the mean scales by 60.",
          ],
        ],
        why: [
          "Does adding five minutes to every trip increase the spread?",
          "The mean also increases by five. Subtracting that new mean gives the original deviations and hence the original standard deviation.",
        ],
        check: [
          "If all times double, what happens to variance 9?",
          "Distances double and their squares quadruple. The variance becomes 36 and the standard deviation becomes 6.",
        ],
        skill: "stats.sd",
      },
      {
        title: "Comparing positions on different scales",
        text: "A test score gains context when you know the typical score and spread. A z score measures signed distance from the population mean in units of population standard deviation.",
        terms: [
          ["Population mean μ", "Read “mu.” The expected value for the population."],
          ["Population SD σ", "Read “sigma.” The population’s standard deviation."],
          [
            "Standardization",
            "Subtracting the mean and dividing by a positive standard deviation.",
          ],
        ],
        steps: [
          [String.raw`x-\mu=68-74=-6`, "The observed score is six points below the mean."],
          [
            String.raw`z=\frac{x-\mu}{\sigma}=\frac{-6}{3}=-2`,
            "Each standard deviation is three points. The score is two standard deviations below average.",
          ],
        ],
        why: [
          "Does a z score determine a percentile?",
          "You also need the distribution’s shape. Two populations can share a mean and standard deviation but have very different tail areas.",
        ],
        check: [
          "What score gives z = 1.5 with mean 74 and SD 3?",
          "Move 1.5 × 3 = 4.5 points above 74 to reach 78.5.",
        ],
        skill: "stats.zscore",
      },
      {
        title: "Averaging over possible outcomes",
        text: "A spinner pays 6 points one quarter of the time and 2 points otherwise. The expected payoff is a probability-weighted average over the possible results.",
        terms: [
          ["Random variable X", "A numerical outcome of a chance process."],
          [
            "Probability mass function",
            "The probability assigned to each possible discrete value.",
          ],
          [
            "Expectation E[X]",
            "Read “expected value of X.” A sum of outcomes weighted by their probabilities.",
          ],
        ],
        steps: [
          [
            String.raw`P(X=6)=1/4,\quad P(X=2)=3/4`,
            "The two outcomes exhaust all possibilities, so their probabilities sum to one.",
          ],
          [
            String.raw`E[X]=6(1/4)+2(3/4)=3`,
            "The rare six and the frequent two each contribute 1.5 points to the average.",
          ],
        ],
        why: [
          "Can the expected value be impossible on one spin?",
          "Yes. Over many independent spins the average can approach three even though every individual result is two or six.",
        ],
        check: [
          "A prize of 10 occurs with probability 0.2 and zero otherwise. What is the expectation?",
          "Multiply each payoff by its chance. The sum 10 × 0.2 + 0 × 0.8 equals 2.",
        ],
        skill: "stats.discrete",
      },
      {
        title: "Counting several ways to succeed",
        text: "Three independent fair coin flips can yield exactly two heads in several orders. Count those orders before multiplying by the probability of one sequence.",
        terms: [
          ["Bernoulli trial", "One experiment with two outcomes, called success and failure."],
          [
            "Binomial distribution",
            "The distribution of the number of successes in a fixed number of independent trials with the same success probability.",
          ],
          ["Binomial coefficient", "The number of ways to choose which trials succeed."],
        ],
        steps: [
          [
            String.raw`\binom{3}{2}=3`,
            "Choose two head positions. The possible orders are HHT, HTH and THH.",
          ],
          [
            String.raw`P(X=2)=3(1/2)^2(1/2)=3/8`,
            "Each order contains two heads and one tail. Independence lets us multiply their probabilities.",
          ],
        ],
        why: [
          "Why add the probabilities of the orders?",
          "Only one order can occur on a given run. The events are mutually exclusive, so their probabilities add.",
        ],
        check: [
          "What is the chance of at least two heads?",
          "Include HHH as well. Add its probability 1/8 to 3/8 to get 1/2.",
        ],
        skill: "stats.binomial",
      },
      {
        title: "Interpreting the area under a bell curve",
        text: "A normal distribution is a symmetric, continuous model. Probabilities come from areas under its density curve. The total area represents all possible measurements.",
        terms: [
          ["Density", "Height of a curve whose area over an interval gives probability."],
          [
            "Cumulative distribution function (CDF)",
            "The probability of a value at or below a cutoff.",
          ],
          ["Upper tail", "The probability of exceeding a cutoff."],
        ],
        steps: [
          [
            String.raw`P(X\le c)=0.84`,
            "Imagine shading everything to the left of cutoff c. The shaded region contains 84% of the area.",
          ],
          [String.raw`P(X>c)=1-0.84=0.16`, "The remaining 16% lies to the right."],
        ],
        why: [
          "Why can a single exact value have probability zero?",
          "A single point has zero width and therefore zero area under a continuous density. Recorded values rounded to a unit represent intervals of positive width.",
        ],
        check: [
          "If a symmetric central interval contains 90%, how much lies in each tail?",
          "The remaining 10% is split equally by symmetry, so each tail has probability 0.05.",
        ],
        skill: "stats.normal",
      },
      {
        title: "How much a sample average moves",
        text: "Imagine repeatedly weighing a fresh sample of nine items. Individual items differ, and each new average differs too. Standard error measures the spread of those averages.",
        terms: [
          [
            "Sampling distribution",
            "Distribution of a statistic over repeated samples of the same size.",
          ],
          ["Standard error (SE)", "Standard deviation of a statistic’s sampling distribution."],
          [
            "Independence",
            "Knowing one observation gives no information about another in this sampling model.",
          ],
        ],
        steps: [
          [
            String.raw`\mathrm{Var}(\bar X)=\frac{9\cdot 6^2}{9^2}=4`,
            "Each independent item has variance 36. Add nine variances for the total. Dividing the total by nine divides variance by 81.",
          ],
          [
            String.raw`\mathrm{SE}(\bar X)=\sqrt4=2`,
            "The averages have a spread of two grams when the individual SD is six grams.",
          ],
        ],
        why: [
          "Why does doubling the sample size fail to halve SE?",
          "SE equals the population SD divided by the square root of sample size. Doubling the size divides SE by about 1.41.",
        ],
        check: [
          "How many independent items bring the SE down to one gram?",
          "Set 6/√n = 1. Then √n = 6, so n = 36.",
        ],
        skill: "stats.stderr",
      },
      {
        title: "Why averages often look normal",
        text: "Individual order costs can have a long right tail. For independent draws from a common distribution with finite positive variance, the standardized sample mean approaches a normal distribution as the sample grows.",
        terms: [
          [
            "Central limit theorem (CLT)",
            "A limit theorem explaining the approximate normality of standardized sums or means.",
          ],
          ["Standard normal", "The normal distribution with mean zero and variance one."],
          ["Approximation", "A calculation that can differ from the exact finite-sample result."],
        ],
        steps: [
          [
            String.raw`\mathrm{SE}=\frac{20}{\sqrt{100}}=2`,
            "A single order has SD 20 dollars. The mean of 100 orders has SE two dollars.",
          ],
          [
            String.raw`z=\frac{54-50}{2}=2`,
            "If the population mean is 50 dollars, a sample average of 54 is two standard errors above it.",
          ],
        ],
        why: [
          "Is 30 observations always enough?",
          "No. A highly skewed distribution with rare enormous values may require far more data. Strong dependence also changes the argument.",
        ],
        check: [
          "For 400 orders, what is the z score of the same average?",
          "The SE is 20/20 = 1 dollar. A four-dollar difference now represents four standard errors.",
        ],
        skill: "stats.clt",
      },
      {
        title: "Building a confidence interval",
        text: "A sample average is one estimate of a population mean. A confidence interval adds a margin on either side to account for sampling uncertainty.",
        terms: [
          ["Point estimate", "One number used to estimate a population quantity."],
          [
            "Critical value",
            "The multiplier chosen from a reference distribution for a stated coverage level.",
          ],
          [
            "Margin of error",
            "The distance from the estimate to either endpoint in a symmetric interval.",
          ],
        ],
        steps: [
          [
            String.raw`\bar x=30,\quad \mathrm{SE}=8/\sqrt{16}=2`,
            "Suppose 16 independent normal measurements average 30 and the known population SD is 8.",
          ],
          [
            String.raw`30\pm1.96(2)=[26.08,33.92]`,
            "The central 95% of the standard normal lies approximately between −1.96 and 1.96. The margin is 3.92.",
          ],
        ],
        why: [
          "What exactly has 95% confidence?",
          "Repeat the sampling and interval construction under these assumptions. About 95% of the resulting intervals contain the fixed population mean. Each realized interval either covers it or misses it.",
        ],
        check: [
          "What if the critical value is 2 instead?",
          "Multiply two by the SE of two. Subtract and add that margin of four to get [26, 34].",
        ],
        skill: "stats.ci",
      },
      {
        title: "Estimating the spread too",
        text: "Usually the population SD is unknown. For independent normal measurements, replace it with the sample SD and use a Student t critical value to account for the extra uncertainty.",
        terms: [
          [
            "Student t distribution",
            "Reference distribution for a standardized normal sample mean using an estimated SD.",
          ],
          [
            "t critical value",
            "A cutoff depending on the desired coverage and degrees of freedom.",
          ],
          [
            "Pooled variance",
            "A common variance estimate formed by combining within-group sums of squares and degrees of freedom.",
          ],
        ],
        steps: [
          [
            String.raw`n=9,\quad s=6,\quad \mathrm{SE}=6/3=2`,
            "Nine observations give eight degrees of freedom for estimating spread.",
          ],
          [
            String.raw`\bar x\pm t^*\mathrm{SE}=20\pm2.306(2)`,
            "For 95% confidence and eight degrees of freedom, a table gives about 2.306. Subtract and add 4.612 to get [15.388, 24.612].",
          ],
        ],
        why: [
          "Why is this multiplier larger than 1.96?",
          "Some small samples underestimate the true SD. Dividing by a small estimated SE can produce large standardized values. The t distribution allows for those heavier tails.",
        ],
        check: [
          "If the sample variance is 36, what goes into the SE numerator?",
          "Take the square root to obtain the sample SD of 6. Dividing 36 by √n would leave the units squared.",
        ],
        skill: "stats.t_interval",
      },
      {
        title: "Turning a claim into a test",
        text: "A manufacturer claims a population mean of 100 grams. Decide in advance whether you are looking for underfilling, overfilling or either. That choice determines which departures count against the claim.",
        terms: [
          ["Null hypothesis H₀", "A specific claim used to calculate the reference distribution."],
          ["Alternative hypothesis H₁", "The departure the test is designed to detect."],
          [
            "Test statistic",
            "A summary of the data whose sampling behavior under H₀ is known or approximated.",
          ],
        ],
        steps: [
          [
            String.raw`H_0:\mu=100,\quad H_1:\mu<100`,
            "Underfilling points toward the lower tail. Assume independent normal weights with known SD 4.",
          ],
          [
            String.raw`z=\frac{98-100}{4/\sqrt{16}}=-2`,
            "Sixteen bags average 98. The deficit is two standard errors, so compare −2 with the lower cutoff.",
          ],
        ],
        why: [
          "Why keep the minus sign?",
          "A negative sign indicates underfilling. An unusually large positive statistic points in the opposite direction and gives no evidence for this one-sided alternative.",
        ],
        check: [
          "A lower-tail rule rejects for z below −1.645. Does −2 qualify?",
          "Yes. Since −2 is farther left than −1.645, this sample crosses the prespecified rejection boundary.",
        ],
        skill: "stats.null_test",
      },
      {
        title: "Counting evidence at least this extreme",
        text: "Ask how often a specified null model would give a result at least as extreme as the observation. Decide how to measure extremeness before counting.",
        terms: [
          [
            "p-value",
            "Tail probability under the null, including outcomes tied with the observed statistic.",
          ],
          ["One-sided test", "A test looking for departure in one specified direction."],
          [
            "Two-sided test",
            "A test that counts sufficiently large departures in either direction.",
          ],
        ],
        steps: [
          [
            String.raw`P(HHH)=\left(\frac12\right)^3=\frac18`,
            "A fair coin lands heads three times. For a test looking for excess heads, only this sequence reaches three.",
          ],
          [
            String.raw`P(HHH)+P(TTT)=\frac28=\frac14`,
            "For distance from the expected count of 1.5, three tails is equally far away. Include it too.",
          ],
        ],
        why: [
          "Is 1/8 the chance the coin is fair?",
          "The calculation assumes the coin is fair and asks about the data. To assign probabilities to possible coins you would need a model for the alternatives and their prior chances.",
        ],
        check: [
          "What is the one-sided p-value for two heads in three flips?",
          "Count all three ways to get two heads and the one way to get three. Four of eight equally likely sequences give 1/2.",
        ],
        skill: "stats.pvalue",
      },
      {
        title: "Accounting for missed signals",
        text: "A test can raise a false alarm or miss a real effect. To discuss a missed effect, specify how large the true effect is. A subtle change is usually harder to detect than a large one.",
        terms: [
          ["Type I error", "Rejecting a true null hypothesis."],
          ["Type II error β", "Failing to reject at a specified alternative."],
          ["Power", "The chance of rejecting at that alternative, equal to 1 − β."],
        ],
        steps: [
          [
            String.raw`P(\mathrm{reject}\mid p=0.5)=0.5^2=0.25`,
            "Suppose the rule rejects a fair coin only after two heads in two independent flips. Its false alarm probability is one quarter.",
          ],
          [
            String.raw`P(\mathrm{reject}\mid p=0.8)=0.8^2=0.64`,
            "For a coin with head probability 0.8, the same rule detects the change 64% of the time.",
          ],
        ],
        why: [
          "What if I require three heads in three flips?",
          "The false alarm probability falls to 0.125. Power against the same alternative also falls to 0.512 because meeting the new rule is harder.",
        ],
        check: [
          "What is the type II error probability in the original two-flip example?",
          "The chance of missing the signal is 1 − 0.64 = 0.36.",
        ],
        skill: "stats.power",
      },
      {
        title: "Do two quantities move together?",
        text: "Plot one point for each paired observation. Subtract each coordinate’s mean to locate the point relative to the center. Pairs on the same side of both means contribute positively.",
        terms: [
          ["Covariance", "Average joint deviation, measured in the product of the original units."],
          [
            "Centered sum Sxy",
            "Sum of products of x and y deviations from their respective means.",
          ],
          [
            "Pearson correlation r",
            "A unitless measure of linear association between −1 and 1 when both variables vary.",
          ],
        ],
        steps: [
          [
            String.raw`S_{xy}=(-1)(-2)+0(0)+1(2)=4`,
            "For pairs (1, 2), (2, 4) and (3, 6), the means are 2 and 4. Subtract them to obtain the displayed deviations.",
          ],
          [
            String.raw`r=\frac{4}{\sqrt{2\cdot8}}=1`,
            "The x deviations have squared sum 2 and the y deviations have squared sum 8. Dividing by the geometric mean of those sums gives perfect positive linear association.",
          ],
        ],
        why: [
          "Can r be zero even when y depends on x?",
          "Yes. With x equal to −1, 0 and 1 and y equal to x², the negative and positive products cancel despite the exact relationship.",
        ],
        check: [
          "Find r when Sxy is −3, Sxx is 9 and Syy is 4.",
          "The denominator is √36 = 6. Divide −3 by 6 to obtain −0.5.",
        ],
        skill: "stats.correlation",
      },
      {
        title: "Fitting a straight line",
        text: "A fitted line predicts y from x. Ordinary least squares chooses the slope and intercept that minimize the sum of squared vertical gaps from the points to the line.",
        terms: [
          [
            "Slope b",
            "Amount by which the fitted response changes when the predictor increases by one unit.",
          ],
          ["Intercept a", "The fitted value at x = 0."],
          [
            "Least squares",
            "Choosing model parameters to minimize the sum of squared prediction errors on the fitted data.",
          ],
        ],
        steps: [
          [
            String.raw`b=S_{xy}/S_{xx}=6/2=3`,
            "For paired x and y, suppose centered cross-products sum to 6 and squared x deviations sum to 2. The fitted slope is 3.",
          ],
          [
            String.raw`a=\bar y-b\bar x=8-3(2)=2`,
            "The fitted line passes through the point of means (2, 8). Solving for the intercept gives the line 2 + 3x.",
          ],
        ],
        why: [
          "What if every x value is the same?",
          "Then Sxx is zero. The data locate a height at that one x value but give no way to choose between different slopes through it.",
        ],
        check: [
          "Predict y at x = 4.",
          "Multiply the slope 3 by 4 and add the intercept 2. The fitted value is 14.",
        ],
        skill: "stats.slope",
      },
      {
        title: "Reading the errors a line leaves behind",
        text: "After fitting a model, inspect its mistakes in the original units. Their pattern can reveal a relationship the fitted line missed.",
        terms: [
          ["Fitted value ŷ", "Read “y hat.” The model’s estimate at an observed input."],
          ["Residual e", "Observed response minus fitted response."],
          ["Heteroscedasticity", "Error spread that varies with the predictor or fitted value."],
        ],
        steps: [
          [
            String.raw`\hat y=3+2(4)=11`,
            "A line starts at height 3 and rises 2 per unit. At input 4 it predicts 11.",
          ],
          [
            String.raw`e=9-11=-2`,
            "The observed response is 9. The model predicted two units too high.",
          ],
        ],
        why: [
          "What does a U-shaped residual plot suggest?",
          "If errors are positive at both ends and negative in the middle, the line misses systematic curvature. Check a curved model against fresh observations.",
        ],
        check: [
          "If the fitted value stays 11 but the observation is 15, what is the residual?",
          "Compute 15 − 11 = 4. The positive sign means the point lies above the line.",
        ],
        skill: "stats.residuals",
      },
      {
        title: "Comparing a fit with the mean",
        text: "For a regression with an intercept, begin with a simple benchmark that predicts the sample mean for everyone. Ask what fraction of its squared error the fitted model removes.",
        terms: [
          ["Total sum of squares (SST)", "Sum of squared distances from the response mean."],
          ["Residual sum of squares (SSE)", "Sum of squared distances from fitted responses."],
          [
            "Coefficient of determination R²",
            "One minus SSE divided by SST, defined when SST is positive.",
          ],
        ],
        steps: [
          [
            String.raw`\mathrm{SST}=50,\quad \mathrm{SSE}=15`,
            "The mean-only prediction costs 50 squared units. The fitted model costs 15 on those same observations.",
          ],
          [
            String.raw`R^2=1-\frac{15}{50}=0.70`,
            "The fit removes 35 of the original 50 squared units, a reduction of 70%.",
          ],
        ],
        why: [
          "Can a test-set R² be negative?",
          "Yes. On unseen observations a model can have larger squared error than the chosen mean benchmark, making the ratio exceed one.",
        ],
        check: [
          "With SST 50 and SSE 60, what is R²?",
          "One minus 60/50 is −0.2. The model incurs 20% more squared error than the benchmark.",
        ],
        skill: "stats.r_squared",
      },
      {
        title: "A mean response and a new observation",
        text: "At a given input you can estimate the average response or predict a single future response. The future observation also has its own random error.",
        terms: [
          ["Mean response", "Expected outcome at a specified predictor value."],
          ["Prediction interval", "An interval targeting one future observation."],
          [
            "Leverage",
            "How strongly a point’s input position affects the fitted value and its uncertainty.",
          ],
        ],
        steps: [
          [
            String.raw`\hat y=4+3(2)=10`,
            "The intercept is 4 and the slope is 3. Input 2 gives a predicted center of 10.",
          ],
          [
            String.raw`\mathrm{SE}_{\mathrm{new}}=\sqrt{3^2+4^2}=5`,
            "Suppose the fitted mean has SE 3 and a new independent error has SD 4. Add the variances and take the square root.",
          ],
        ],
        why: [
          "Why does the prediction interval widen away from the data center?",
          "Different plausible slopes lead to increasingly different predictions as you move away from the mean predictor. Extrapolation can add further uncertainty if the linear model stops holding.",
        ],
        check: [
          "With critical value 2, compare the two margins.",
          "The fitted-mean margin is 2 × 3 = 6. The individual prediction margin is 2 × 5 = 10.",
        ],
        skill: "stats.prediction",
      },
      {
        title: "Comparing several group means",
        text: "Imagine three production lines. Differences between their sample means matter more when measurements within each line are consistent. One-way analysis of variance compares these two sources of variation.",
        terms: [
          ["Factor", "A categorical grouping variable, such as production line."],
          ["Mean square", "A sum of squares divided by its degrees of freedom."],
          [
            "F statistic",
            "The ratio of between-group to within-group mean squares in one-way ANOVA.",
          ],
        ],
        steps: [
          [
            String.raw`MS_B=\frac{24}{3-1}=12`,
            "Three groups give two independent mean contrasts. Divide the between-group sum of squares of 24 by two.",
          ],
          [
            String.raw`MS_W=\frac{18}{12-3}=2,\quad F=12/2=6`,
            "Twelve observations minus three fitted means leave nine residual degrees of freedom. The within-group sum of squares is 18.",
          ],
        ],
        why: [
          "Does a large F identify which groups differ?",
          "It provides evidence against equal means when calibrated using independent normal errors with common variance. Identifying specific pairs requires further comparisons with appropriate error control.",
        ],
        check: [
          "If within-group variation doubles to 36, what happens to F?",
          "The residual mean square becomes 36/9 = 4. The ratio drops from 6 to 12/4 = 3.",
        ],
        skill: "stats.anova",
      },
      {
        title: "Comparing observed and expected counts",
        text: "A shop sells two sizes. If customers choose either size equally often, 40 independent orders should average 20 of each size. Pearson’s statistic measures departure from the expected counts.",
        terms: [
          ["Expected count E", "The number predicted on average by the null model."],
          [
            "Pearson chi-square χ²",
            "Read “chi squared.” Sum of squared count discrepancies divided by the corresponding expected counts.",
          ],
          ["Contingency table", "A grid of counts organized by two categorical variables."],
        ],
        steps: [
          [
            String.raw`O=(24,16),\quad E=(20,20)`,
            "The first count is four high and the second is four low.",
          ],
          [
            String.raw`\chi^2=\frac{4^2}{20}+\frac{(-4)^2}{20}=1.6`,
            "Each category contributes 0.8. Compare the total with a reference distribution when expected counts are sufficiently large.",
          ],
        ],
        why: [
          "How do I find expected counts for independence in a table?",
          "Use the column’s overall fraction as the expected fraction in every row. Multiplying by the row total gives row total times column total divided by the grand total.",
        ],
        check: [
          "A row has 30 observations and a column accounts for 20 of 100 overall. What is the expected cell count?",
          "The column contains one fifth of all observations. One fifth of 30 is 6.",
        ],
        skill: "stats.chi_square",
      },
      {
        title: "Keeping several tests honest",
        text: "Testing many claims gives many chances for a false alarm. Define the family of claims in advance and choose how much total false-alarm risk you can tolerate.",
        terms: [
          [
            "Familywise error rate",
            "Probability of at least one false rejection among the tested claims.",
          ],
          ["Bonferroni correction", "Dividing the family error budget equally among tests."],
          [
            "Holm procedure",
            "Testing ordered p-values using successively less stringent cutoffs until the first nonrejection.",
          ],
        ],
        steps: [
          [
            String.raw`\alpha=0.05,\quad m=5`,
            "Allow at most a 5% familywise error rate across five tests.",
          ],
          [
            String.raw`\alpha/m=0.05/5=0.01`,
            "Use 0.01 per test. The chance of any false alarm is bounded by the sum of the five individual bounds.",
          ],
        ],
        why: [
          "Do these five tests have to be independent?",
          "No. The probability of a union never exceeds the sum of the individual probabilities, even when events overlap.",
        ],
        check: [
          "For a raw p-value of 0.012, what is the Bonferroni-adjusted value across five tests?",
          "Multiply by five and cap at one. The adjusted p-value is 0.060, above the 0.05 family threshold.",
        ],
        skill: "stats.multiplicity",
      },
      {
        title: "Converting odds into probability",
        text: "Suppose a bag holds three blue counters and two white ones. You win by drawing blue. Odds compare wins with losses, while probability compares wins with all possible draws.",
        terms: [
          ["Probability p", "The fraction of total probability mass assigned to an event."],
          [
            "Complement",
            "The event that the original event does not occur, with probability 1 − p.",
          ],
          ["Odds in favor", "Probability of success divided by probability of failure."],
        ],
        steps: [
          [String.raw`p=\frac{3}{3+2}=\frac35`, "Three of the five equally likely draws win."],
          [
            String.raw`\frac{p}{1-p}=\frac{3/5}{2/5}=\frac32`,
            "There are three winning draws for every two losing draws, giving odds of three to two.",
          ],
        ],
        why: [
          "Can odds exceed one?",
          "Yes. Odds above one mean success is more likely than failure. The corresponding probability is above one half and at most one.",
        ],
        check: [
          "Convert odds of four to one into a probability.",
          "Five equal shares make up the total. Four are wins, giving 4/5 or 0.8.",
        ],
        skill: "probability.odds",
      },
      {
        title: "Updating odds after a signal",
        text: "Begin with the odds before new evidence arrives. Multiply by how much more likely that evidence is under one explanation than another.",
        terms: [
          ["Prior odds", "Relative chances of two explanations before the new evidence."],
          [
            "Likelihood ratio",
            "Probability or density of the observation under the first model divided by that under the second.",
          ],
          ["Posterior odds", "Relative chances after incorporating the evidence."],
        ],
        steps: [
          [
            String.raw`O_{\mathrm{prior}}=\frac19,\quad LR=\frac{0.8}{0.2}=4`,
            "One part in ten is defective. A sensor flags 80% of defective parts and 20% of good ones.",
          ],
          [
            String.raw`O_{\mathrm{post}}=\frac49,\quad p_{\mathrm{post}}=\frac4{4+9}=\frac4{13}`,
            "A flag multiplies the odds by four. Convert four defect shares and nine good shares to a probability.",
          ],
        ],
        why: [
          "Why does the probability stay below half?",
          "Good parts started nine times as common. Even a fourfold likelihood advantage cannot overcome that initial imbalance.",
        ],
        check: [
          "What would a likelihood ratio of one do?",
          "Multiply the prior odds by one. The evidence is equally likely under both explanations and leaves the odds unchanged.",
        ],
        skill: "probability.bayes",
      },
      {
        title: "Seeing base rates in a frequency table",
        text: "Draw a table for 1,000 components. Assume 2% are defective. Imagine a test that flags 90% of defects and 10% of good components. Among flagged components, what proportion are defective?",
        terms: [
          ["Base rate", "Frequency of the condition before observing a test result."],
          ["Sensitivity", "Probability of a positive result given the condition."],
          ["False-positive rate", "Probability of a positive result when the condition is absent."],
        ],
        steps: [
          [
            String.raw`1000(0.02)=20,\quad 1000-20=980`,
            "There are 20 defective and 980 good parts in this representative table.",
          ],
          [String.raw`20(0.9)=18,\quad980(0.1)=98`, "Expect 18 correct flags and 98 false flags."],
          [
            String.raw`P(D\mid +)=\frac{18}{18+98}=\frac9{58}`,
            "The vertical bar means “given.” Restrict attention to the 116 flags and count the 18 defects.",
          ],
        ],
        why: [
          "Can I multiply two test likelihood ratios?",
          "Yes when the results are independent conditional on each status. Two sensors affected by the same vibration can fail together, making a repeated flag less informative.",
        ],
        check: [
          "What is the probability of missing a defect given that a part is defective?",
          "Two of the 20 defective parts go unflagged. The miss rate is 2/20 = 0.10.",
        ],
        skill: "stats.bayes",
      },
      {
        title: "Estimating a success rate by likelihood",
        text: "Four independent attempts at a task give three successes. Ask which fixed success probability makes that observation most likely. Write p for the unknown probability.",
        terms: [
          ["Likelihood L(p)", "Probability of the observed data treated as a function of p."],
          [
            "Log likelihood",
            "Natural logarithm of the likelihood. Products become sums while the maximizer stays the same.",
          ],
          ["Maximum likelihood estimate (MLE)", "Parameter value that maximizes the likelihood."],
        ],
        steps: [
          [
            String.raw`L(p)\propto p^3(1-p)`,
            "Three successes contribute p three times. One failure contributes 1 − p. A constant counting the possible orders cannot move the maximum.",
          ],
          [
            String.raw`\ell'(p)=3/p-1/(1-p)`,
            "Differentiate 3 ln p + ln(1 − p). The minus sign comes from differentiating 1 − p.",
          ],
          [
            String.raw`3(1-p)=p\Rightarrow p=3/4`,
            "Set the derivative to zero and multiply by p(1 − p). The log likelihood bends downward, giving an interior maximum.",
          ],
        ],
        why: [
          "What if all attempts succeed?",
          "The likelihood p⁴ rises all the way to p = 1. The maximum lies at the boundary, so an equation requiring zero derivative inside the interval would miss it.",
        ],
        check: [
          "Five successes and three failures give what estimate?",
          "The score equation becomes 5(1 − p) = 3p. Collecting terms gives 8p = 5 and p = 5/8.",
        ],
        skill: "statistics.mle",
      },
      {
        title: "Comparing two fixed explanations",
        text: "A machine either succeeds with probability 0.8 or with probability 0.4 on each independent attempt. Observe a success followed by a failure. Measure how the sequence changes the relative support.",
        terms: [
          ["Simple hypothesis", "A model that specifies the entire distribution for the data."],
          [
            "Likelihood contribution",
            "The probability or density one observation contributes to a model’s likelihood.",
          ],
          [
            "Log likelihood ratio",
            "Logarithm of the ratio of likelihoods, equal to the difference of their logarithms.",
          ],
        ],
        steps: [
          [
            String.raw`L_1=0.8(0.2)=0.16,\quad L_0=0.4(0.6)=0.24`,
            "Multiply the success chance by the failure chance under each model.",
          ],
          [
            String.raw`L_1/L_0=0.16/0.24=2/3`,
            "The sequence is only two thirds as likely under the first model. The failure outweighs the success.",
          ],
        ],
        why: [
          "Do the likelihoods need to sum to one?",
          "They refer to the same data under different models. Each model separately distributes probability over every possible sequence, so the two displayed likelihoods have no required total.",
        ],
        check: [
          "What if both attempts succeed?",
          "The ratio becomes 0.8²/0.4² = 4. Each success multiplies relative support by two.",
        ],
        skill: "stats.likelihood_ratio",
      },
      {
        title: "Learning a probability with a Beta prior",
        text: "Suppose an unknown success probability could be anywhere from zero to one. A Beta distribution describes your uncertainty about it. Its two shape parameters update through simple addition.",
        terms: [
          [
            "Beta(a,b)",
            "A distribution over probabilities with positive shape parameters a and b.",
          ],
          [
            "Conjugate prior",
            "A prior whose distribution family is preserved after updating with the chosen likelihood.",
          ],
          ["Posterior mean", "The average parameter value under the updated distribution."],
        ],
        steps: [
          [
            String.raw`p\sim\mathrm{Beta}(2,3)`,
            "The symbol ∼ means “is distributed as.” The prior mean is 2 divided by 2 + 3, or 0.4.",
          ],
          [
            String.raw`p\mid D\sim\mathrm{Beta}(2+4,3+1)`,
            "Four successes and one failure among independent trials conditional on p increase the shapes to 6 and 4.",
          ],
          [
            String.raw`E[p\mid D]=6/(6+4)=0.6`,
            "The revised mean lies between the prior mean 0.4 and the observed fraction 4/5.",
          ],
        ],
        why: [
          "Why does adding counts work?",
          "The Beta density contains powers p raised to a − 1 and (1 − p) raised to b − 1. Multiplying by the likelihood adds success and failure counts to those exponents.",
        ],
        check: [
          "One more failure arrives. What is the new mean?",
          "The shapes become 6 and 5. Divide the first shape by their total to obtain 6/11.",
        ],
        skill: "stats.beta_binomial",
      },
      {
        title: "Predicting two outcomes that share a rate",
        text: "Consider two future trials with the same unknown success probability. Learning that the first succeeded changes what you expect on the second. Average over the uncertainty in that common rate.",
        terms: [
          [
            "Posterior predictive distribution",
            "Distribution of a future outcome after averaging its conditional distribution over the posterior.",
          ],
          [
            "Conditional independence",
            "Once the shared parameter is given, the outcomes supply no further information about each other.",
          ],
          [
            "Marginal dependence",
            "An association that remains when the common parameter is unknown.",
          ],
        ],
        steps: [
          [
            String.raw`p\sim\mathrm{Beta}(1,1),\quad P(S_1)=1/2`,
            "A uniform distribution for the success probability gives a first success probability of one half.",
          ],
          [
            String.raw`P(S_2\mid S_1)=2/3`,
            "Observing a success would change the shapes to 2 and 1.",
          ],
          [
            String.raw`P(S_1,S_2)=(1/2)(2/3)=1/3`,
            "Multiply by the updated chance of a second success to obtain the joint probability.",
          ],
        ],
        why: [
          "Why is 1/4 too small here?",
          "Squaring the mean treats the rate as known. The average of p² equals the square of its mean plus its variance, which is positive for this uncertain rate.",
        ],
        check: [
          "What is the chance of one success followed by a failure?",
          "After a success the failure probability is 1/3. Multiply by 1/2 to get 1/6 for that order.",
        ],
        skill: "stats.posterior_predictive",
      },
      {
        title: "Combining measurements of unequal precision",
        text: "Estimate an unknown length. Your prior estimate is 10 cm with variance 4 cm². A new independent measurement gives 15 cm with error variance 1 cm². Under normal models, the more precise estimate gets more weight.",
        terms: [
          ["Precision", "Reciprocal of a positive variance."],
          [
            "Gaussian prior",
            "A normal distribution describing initial uncertainty about a parameter.",
          ],
          [
            "Posterior precision",
            "Sum of prior precision and independent measurement precisions in this normal model.",
          ],
        ],
        steps: [
          [
            String.raw`w_0=1/4,\quad w_1=1/1=1`,
            "The new measurement receives four times the prior weight because its variance is a quarter as large.",
          ],
          [
            String.raw`\mu_{\mathrm{post}}=\frac{10/4+15}{1/4+1}=14`,
            "Add weighted values and divide by total weight. The combined estimate is closer to 15.",
          ],
          [
            String.raw`\sigma^2_{\mathrm{post}}=1/(1/4+1)=0.8`,
            "Invert total precision to recover variance in square centimeters.",
          ],
        ],
        why: [
          "What if the instrument repeats the same error every time?",
          "The readings share noise. Adding them as independent measurements can produce unjustified confidence, so model the shared error explicitly.",
        ],
        check: [
          "If the new measurement instead has variance 4, what is the combined mean?",
          "Equal variances give equal weights. Average 10 and 15 to get 12.5 cm.",
        ],
        skill: "stats.normal_update",
      },
      {
        title: "Resampling the observations you have",
        text: "Imagine drawing slips from a bag containing one slip for every recorded observation. Put each slip back before drawing again. A bootstrap sample has the original sample size but may repeat some observations.",
        terms: [
          [
            "Resampling with replacement",
            "A sampled observation becomes available again immediately.",
          ],
          ["Bootstrap replicate", "A statistic recomputed on one resampled dataset."],
          [
            "Bootstrap standard error",
            "The standard deviation of the statistic across many replicates.",
          ],
        ],
        steps: [
          [
            String.raw`P(\mathrm{miss\ on\ one\ draw})=1-1/4=3/4`,
            "With four distinct records, three choices miss the record you are tracking.",
          ],
          [
            String.raw`P(\mathrm{miss\ in\ four\ draws})=(3/4)^4=81/256`,
            "Replacement keeps the miss probability the same at every independent draw.",
          ],
        ],
        why: [
          "Why allow duplicates?",
          "Drawing all four records without replacement would merely change their order. Repeated records allow the mean and many other statistics to vary across resamples.",
        ],
        check: [
          "What is the probability the tracked record appears at least once?",
          "Subtract the chance of no appearances from one. This gives 1 − 81/256 = 175/256.",
        ],
        skill: "stats.bootstrap",
      },
      {
        title: "Estimating error on unfamiliar examples",
        text: "Divide the records into groups called folds. Fit on all but one fold and predict the omitted group. Rotate until every observation has a prediction from a model trained without it.",
        terms: [
          [
            "Cross-validation",
            "Repeated training and evaluation using held-out subsets of the data.",
          ],
          [
            "Data leakage",
            "Information from evaluation examples influences a step of model fitting or selection.",
          ],
          [
            "Mean squared error (MSE)",
            "Sum of squared prediction errors divided by the number of predictions.",
          ],
        ],
        steps: [
          [
            String.raw`\mathrm{SSE}=2(1)+3(4)=14`,
            "Suppose one fold has two observations and MSE 1. A second has three observations and MSE 4. Multiplication recovers each fold’s total squared error.",
          ],
          [
            String.raw`\mathrm{MSE}=14/5=2.8`,
            "Divide by five because each observation counts once in the pooled score.",
          ],
        ],
        why: [
          "Why fit the scaling transformation separately in each fold?",
          "The estimated center and spread are learned from data. Using held-out observations to choose them gives the model advance information about its evaluation sample.",
        ],
        check: [
          "What if the folds contain equal counts?",
          "Equal weights cancel in the average. For fold errors 1 and 4 the pooled MSE becomes (1 + 4)/2 = 2.5.",
        ],
        skill: "stats.validation",
      },
      {
        title: "Turning a line into a probability",
        text: "For a binary outcome such as pass or fail, a straight line can extend outside the probability range. Logistic regression fits a line on the log-odds scale and then converts its prediction back. The line’s intercept b, also called its bias, sets the log odds at input zero.",
        terms: [
          ["Logit", "Natural logarithm of p/(1 − p), the odds of success."],
          [
            "Logistic function",
            "The inverse logit, mapping a real number to a probability between zero and one.",
          ],
          [
            "Odds ratio",
            "Factor by which the odds change when a predictor changes by one unit, holding other predictors fixed.",
          ],
        ],
        steps: [
          [
            String.raw`\eta=\ln 3,\quad e^\eta=3`,
            "A predicted log odds of ln 3 gives odds of three to one when exponentiated.",
          ],
          [
            String.raw`p=\frac{e^\eta}{1+e^\eta}=\frac34`,
            "Count three success shares out of four total shares.",
          ],
        ],
        why: [
          "Does a coefficient of ln 2 double the probability?",
          "It doubles the odds. Starting at probability 1/2 means odds of one. Doubling to odds of two gives probability 2/3.",
        ],
        check: [
          "What probability corresponds to a logit of zero?",
          "The exponential of zero is one. Equal success and failure odds give 1/(1 + 1) = 1/2.",
        ],
        skill: "stats.logistic",
        visual: "bias",
      },
    ],
  },
  {
    subject: "Statistical learning",
    intro:
      "A useful model must work on examples it has never seen. Compare ways to limit overfitting, choose a decision threshold and diagnose why predictions vary.",
    chapters: [
      {
        title: "Limiting the size of a fitted slope",
        text: "Suppose the input and outcome have each been centered by subtracting their means. A line through the origin now needs just a slope b. Ridge regression charges a small extra cost for large slopes.",
        terms: [
          ["Regularization", "Adding a constraint or penalty to limit model complexity."],
          ["Ridge penalty", "A positive weight λ times the sum of squared coefficients."],
          ["Shrinkage", "Moving estimates closer to a reference value, here zero."],
        ],
        steps: [
          [
            String.raw`b_{\mathrm{LS}}=S_{xy}/S_{xx}=12/4=3`,
            "The centered cross-products sum to 12 and the squared inputs sum to 4. Ordinary least squares gives slope 3.",
          ],
          [
            String.raw`b_{\mathrm{ridge}}=\frac{12}{4+2}=2`,
            "Adding 2b² to the sum of squared errors adds 2 to the denominator in the fitted slope.",
          ],
        ],
        why: [
          "Where does the extra 2 come from?",
          "Differentiate the objective to obtain −24 + 8b + 4b. Equating this to zero gives 12b = 24. Dividing both sides by two gives the denominator 4 + 2.",
        ],
        check: [
          "What if λ increases to 8?",
          "The slope becomes 12/(4 + 8) = 1. Stronger regularization pulls harder toward zero.",
        ],
        skill: "stats.ridge",
      },
      {
        title: "Choosing when to raise an alarm",
        text: "A classifier produces a score. A threshold converts that score into a decision. To evaluate the decisions, count which alerts were genuine and which genuine events were missed.",
        terms: [
          ["True positive (TP)", "A real event that triggered an alert."],
          ["False positive (FP)", "An alert without a real event."],
          ["False negative (FN)", "A real event that was missed."],
          ["Precision", "Fraction of alerts that were genuine."],
          ["Recall", "Fraction of real events detected."],
        ],
        steps: [
          [
            String.raw`\mathrm{precision}=\frac{6}{6+2}=0.75`,
            "Six genuine alerts and two false alarms give eight alerts. Three quarters are genuine.",
          ],
          [
            String.raw`\mathrm{recall}=\frac{6}{6+4}=0.60`,
            "Four more events went undetected. The six detected events account for 60% of all ten.",
          ],
        ],
        why: [
          "Why can lowering the threshold improve recall?",
          "Previously missed cases can now cross the cutoff. More false positives may also cross it, so inspect both metrics.",
        ],
        check: [
          "One missed event now triggers an alert and no other decisions change. What is recall?",
          "Seven of ten actual events are now detected. Recall rises to 0.70.",
        ],
        skill: "stats.classification",
        visual: "threshold",
      },
      {
        title: "Separating sources of prediction error",
        text: "Imagine fitting the same learning procedure to many fresh training sets and inspecting its prediction at one fixed input. Its average mistake and its spread tell you different things.",
        terms: [
          [
            "Prediction bias",
            "Mean prediction over training sets minus the true conditional mean.",
          ],
          ["Prediction variance", "How much fitted predictions fluctuate across training sets."],
          ["Irreducible noise", "Variation of the observed response around its conditional mean."],
        ],
        steps: [
          [
            String.raw`\mathrm{bias}=8-10=-2`,
            "The true response averages 10 here. The models average 8, giving a systematic shortfall of two.",
          ],
          [
            String.raw`\mathrm{MSE}=(-2)^2+3+1=8`,
            "For squared loss and independent zero-mean noise, add squared bias, prediction variance 3 and noise variance 1.",
          ],
        ],
        why: [
          "Can a slightly biased model have lower test error?",
          "Yes. Adding one unit of squared bias while removing three units of variance lowers the total by two if noise stays fixed.",
        ],
        check: [
          "A second model has bias 1 and variance 5. Which wins?",
          "With the same noise, its error is 1² + 5 + 1 = 7. That beats the first model’s error of 8.",
        ],
        skill: "stats.bias_variance",
      },
    ],
  },
  {
    subject: "Optimization",
    intro:
      "An optimization problem asks which choice gives the smallest cost or largest reward. Learn to locate the bottom of a curve and predict whether repeated steps will approach it.",
    chapters: [
      {
        title: "Finding the minimum of a quadratic",
        text: "Let x control a setting and let f(x) measure its cost. The first derivative measures local slope. The second tells us how quickly that slope changes.",
        terms: [
          ["Objective function", "Quantity being minimized or maximized."],
          ["Stationary point", "An input where the derivative vanishes."],
          [
            "Strict convexity",
            "The graph lies strictly below each chord between distinct inputs, ensuring at most one minimum.",
          ],
        ],
        steps: [
          [
            String.raw`f(x)=2x^2-8x+9,\quad f'(x)=4x-8`,
            "Differentiate the square, linear term and constant separately.",
          ],
          [
            String.raw`4x-8=0\Rightarrow x=2`,
            "Add eight and divide by four to locate the horizontal tangent.",
          ],
          [
            String.raw`f''(x)=4>0`,
            "The slope increases everywhere. It changes from negative to positive at 2, so this point minimizes cost.",
          ],
        ],
        why: [
          "Why check curvature if the slope vanishes?",
          "A horizontal tangent can also occur at a maximum or at a flat crossing. The consistently increasing slope settles the question for this quadratic.",
        ],
        check: [
          "What is the minimum cost?",
          "Substitute x = 2 into the original expression. Compute 8 − 16 + 9 = 1.",
        ],
        skill: "optimization.curvature",
      },
      {
        title: "Choosing a stable step size",
        text: "Gradient descent repeatedly moves opposite the current slope. The learning rate scales each step. A step can cross the minimum and still bring you closer.",
        terms: [
          ["Gradient", "Vector of partial derivatives. In one dimension it is the slope."],
          ["Learning rate α", "Read “alpha.” A positive multiplier on the gradient step."],
          ["Convergence", "Successive estimates approach a limiting value."],
        ],
        steps: [
          [
            String.raw`f(x)=x^2,\quad x_{k+1}=x_k-\alpha(2x_k)`,
            "The derivative is 2x. The subscript counts updates. Starting at x = 2 gives an initial cost of 4.",
          ],
          [
            String.raw`x_{k+1}=(1-2\alpha)x_k`,
            "With α = 0.75 the multiplier is −0.5. Starting at 2 gives −1, then 0.5. The corresponding costs fall from 4 to 1 to 0.25.",
          ],
          [
            String.raw`-1<1-2\alpha<1\Rightarrow 0<\alpha<1`,
            "The absolute multiplier must stay below one for every nonzero start to approach zero.",
          ],
        ],
        why: [
          "Why does a negative multiplier still work?",
          "It reverses the sign at each step. When its magnitude is less than one, each reversal lands closer to zero.",
        ],
        check: [
          "What happens at α = 1 starting from 3?",
          "The multiplier is −1. The points alternate between 3 and −3 indefinitely.",
        ],
        skill: "optimization.descent",
        visual: "descent",
      },
    ],
  },
  {
    subject: "Information theory",
    intro:
      "Use probability to measure the surprise of one observation and the average uncertainty of a source. The logarithm turns products of independent probabilities into sums.",
    chapters: [
      {
        title: "Measuring one event’s surprise",
        text: "A rare outcome conveys more surprise than an outcome you were almost certain to see. Negative logarithms assign larger positive values to smaller probabilities.",
        terms: [
          ["Self-information", "Surprise assigned to an event of probability p by −log p."],
          ["Bit", "Unit of information when logarithms use base two."],
          ["Nat", "Unit of information when logarithms use the natural base e."],
        ],
        steps: [
          [
            String.raw`I(1/4)=-\log_2(1/4)=2`,
            "One quarter equals two to the power −2. Negating that exponent gives two bits.",
          ],
          [
            String.raw`I(1/4\cdot1/2)=-\log_2(1/8)=3`,
            "An independent fair coin outcome adds one more bit.",
          ],
          [
            String.raw`\frac{d}{dp}[-\ln p]=-\frac1p`,
            "In nats, the slope is negative. Increasing probability decreases surprise.",
          ],
        ],
        why: [
          "Why use a logarithm?",
          "Independent probabilities multiply. A logarithm converts that product into a sum, so the information from successive independent observations adds.",
        ],
        check: [
          "What is the surprise of a certain event?",
          "Its probability is one. Every logarithm of one is zero, so it conveys zero bits.",
        ],
        skill: "information.surprise",
      },
      {
        title: "Averaging surprise across outcomes",
        text: "List the possible outcomes of a source. Weight each outcome’s surprise by the chance you actually encounter it. The result is Shannon entropy.",
        terms: [
          ["Shannon entropy H", "Expected self-information of a random outcome."],
          [
            "Binary entropy",
            "Entropy of a distribution with two outcomes of probabilities p and 1 − p.",
          ],
          [
            "Product rule",
            "The derivative of a product is the sum of each derivative times the other factor.",
          ],
        ],
        steps: [
          [
            String.raw`H=-p\log_2 p-(1-p)\log_2(1-p)`,
            "The two terms represent the average contributions of the two outcomes.",
          ],
          [
            String.raw`H(1/2)=\tfrac12(1)+\tfrac12(1)=1`,
            "Both fair-coin outcomes have one bit of surprise. Their weighted average is one bit.",
          ],
          [
            String.raw`\frac{d}{dp}[-p\ln p]=-\ln p-1`,
            "For one contribution measured in nats, differentiating p gives the logarithm term and differentiating ln p gives 1/p.",
          ],
        ],
        why: [
          "Why does a highly predictable source have low entropy?",
          "Its frequent outcome contributes almost no surprise. A rare outcome is surprising but receives a small probability weight.",
        ],
        check: [
          "A source produces four equally likely symbols. What is its entropy?",
          "Each symbol has probability 1/4 and surprise two bits. Four contributions of half a bit sum to two bits.",
        ],
        skill: "information.entropy",
      },
    ],
  },
  {
    subject: "Inference",
    intro:
      "An estimate depends on what the data say and what assumptions you add. Compare a penalty on the estimate with a prior distribution over possible values.",
    chapters: [
      {
        title: "Trading fit for stability",
        text: "A noisy measurement suggests a value of 8. If extreme estimates are costly, add a penalty for distance from zero. The minimum balances both costs.",
        terms: [
          ["Estimator", "A rule mapping observations to an estimated parameter."],
          ["Squared loss", "The square of the discrepancy between a prediction and a target."],
          [
            "Penalty weight",
            "A multiplier controlling how strongly an additional cost affects the solution.",
          ],
        ],
        steps: [
          [
            String.raw`J(x)=(x-8)^2+3x^2`,
            "The first term measures disagreement with the observation. The second penalizes large values.",
          ],
          [
            String.raw`J'(x)=2(x-8)+6x=8x-16`,
            "Differentiate each square. Setting the slope to zero gives x = 2.",
          ],
          [String.raw`J''(x)=8>0`, "The cost bends upward everywhere, confirming a minimum."],
        ],
        why: [
          "Why would I intentionally move away from the observation?",
          "When observations are noisy, fitting every fluctuation can create unstable estimates. Shrinkage can lower average error across repeated samples.",
        ],
        check: [
          "What happens if the penalty weight drops to one?",
          "Solve 2(x − 8) + 2x = 0. The estimate rises to 4, closer to the observation.",
        ],
        skill: "inference.shrinkage",
      },
      {
        title: "Finding a posterior peak",
        text: "A posterior distribution describes the uncertainty remaining after observing data. You can summarize it by its average or by the location of its highest density.",
        terms: [
          ["Mode", "A point where a probability mass or density reaches its maximum."],
          [
            "Maximum a posteriori estimate (MAP)",
            "A parameter value maximizing the posterior density or mass.",
          ],
          ["Log posterior score", "Derivative of the log posterior with respect to the parameter."],
        ],
        steps: [
          [
            String.raw`p\mid D\sim\mathrm{Beta}(3,5)`,
            "The posterior density is proportional to p² times (1 − p)⁴. Each exponent is its shape parameter minus one.",
          ],
          [
            String.raw`\frac{2}{p}-\frac{4}{1-p}=0`,
            "Differentiate the log density. Both shapes exceed one, giving an interior maximum.",
          ],
          [String.raw`2(1-p)=4p\Rightarrow p=1/3`, "Multiply by p(1 − p) and collect the p terms."],
        ],
        why: [
          "Why is the posterior mean different?",
          "The mean balances all the mass, including the longer tail. Here the mean is 3/8 while the density peaks at 1/3.",
        ],
        check: [
          "Where does a Beta(4,4) posterior peak?",
          "The derivative equation is 3/p = 3/(1 − p). Equal denominators give p = 1/2.",
        ],
        skill: "inference.map",
      },
    ],
  },
  {
    subject: "Stochastic processes",
    intro:
      "Follow a random system through time. First compute an average change over one step. Then find a distribution that remains unchanged as probability flows between states.",
    chapters: [
      {
        title: "Balancing a random walk",
        text: "A walker gains two meters with probability p and loses one meter otherwise. The drift describes the expected change in position per step.",
        terms: [
          ["Random walk", "A process built by adding successive random increments."],
          ["Increment", "The next position minus the current position."],
          ["Drift", "Expected increment per step under the stated conditions."],
        ],
        steps: [
          [
            String.raw`E[\Delta X]=2p+(-1)(1-p)=3p-1`,
            "Weight the gain and loss by their probabilities. The minus sign specifies a backward step.",
          ],
          [
            String.raw`3p-1=0\Rightarrow p=1/3`,
            "One forward gain of two balances two backward losses of one on average.",
          ],
        ],
        why: [
          "Does zero drift keep the walker still?",
          "Individual paths continue to move. Zero drift describes the average signed change, and the spread of possible positions can keep growing.",
        ],
        check: [
          "What is the drift if p = 1/2?",
          "Compute 3/2 − 1 = 1/2 meter forward per step on average.",
        ],
        skill: "processes.walk",
      },
      {
        title: "Balancing probability flow",
        text: "A machine can be in state A or B. Each step, one quarter of machines in A switch to B and one half of those in B switch to A. What long-run mix balances these flows?",
        terms: [
          [
            "Markov chain",
            "A process whose next-state probabilities depend only on the present state.",
          ],
          ["Transition probability", "Chance of moving to a specified state in one step."],
          ["Stationary distribution", "State probabilities left unchanged by one transition."],
        ],
        steps: [
          [String.raw`P(A)=x,\quad P(B)=1-x`, "Two states account for all the probability."],
          [
            String.raw`\frac{x}{4}=\frac{1-x}{2}`,
            "Multiply the fraction in each state by its chance of leaving. Equal flows keep the totals unchanged.",
          ],
          [
            String.raw`x=2(1-x)\Rightarrow x=2/3`,
            "Multiply by four and solve. Each direction moves one sixth of total probability per step.",
          ],
        ],
        why: [
          "How can the distribution stay fixed if machines keep switching?",
          "Equal amounts leave and enter each state. Individual machines can move while the overall proportions stay constant.",
        ],
        check: [
          "If each state has a one-third chance of leaving, what stationary mass sits in A?",
          "Solve x/3 = (1 − x)/3. Both states have probability 1/2.",
        ],
        skill: "processes.stationarity",
      },
    ],
  },
  {
    subject: "Game theory",
    intro:
      "An action’s value can depend on what someone else chooses. Calculate each option’s average payoff and ask when randomizing between them is rational.",
    chapters: [
      {
        title: "Making two actions equally attractive",
        text: "Your opponent chooses left with probability p and right otherwise. Action A pays 6 against left and zero against right. Action B pays zero against left and 3 against right.",
        terms: [
          ["Payoff", "Numerical value of an outcome to a player."],
          ["Mixed strategy", "A probability distribution over a player’s actions."],
          [
            "Indifference",
            "Two actions have equal expected payoff against the given opponent strategy.",
          ],
        ],
        steps: [
          [
            String.raw`E[A]=6p,\quad E[B]=3(1-p)`,
            "Only one opponent move pays for each action. Multiply that payoff by its chance.",
          ],
          [
            String.raw`6p=3(1-p)\Rightarrow 9p=3`,
            "Set the two expected payoffs equal. Expanding the right side gives 3 − 3p.",
          ],
          [
            String.raw`p=1/3,\quad E[A]=E[B]=2`,
            "At one third left, both actions earn two on average.",
          ],
        ],
        why: [
          "Whose mixing probability did we solve for?",
          "We chose the opponent’s probability that makes your actions tie. Solving for your own equilibrium mixture also needs the opponent’s payoffs.",
        ],
        check: [
          "Which action pays more if the opponent chooses left half the time?",
          "A pays 3 on average while B pays 1.5. Choose A.",
        ],
        skill: "games.indifference",
      },
    ],
  },
  {
    subject: "Mechanism design",
    intro:
      "The rules of a game shape incentives. Trace the payoff from telling the truth and compare it with the consequences of bidding higher or lower.",
    chapters: [
      {
        title: "Why a second-price auction rewards truthful bidding",
        text: "One item goes to the highest bidder. The winner pays the highest competing bid. Suppose your private value is 12 and your payoff is value received minus payment.",
        terms: [
          [
            "Private value",
            "The amount the item is worth to the bidder independently of others’ valuations.",
          ],
          [
            "Second-price auction",
            "An auction where the highest bidder wins and pays the second-highest bid.",
          ],
          [
            "Weakly dominant strategy",
            "A strategy that gives at least as much payoff as every alternative for each possible set of competing actions.",
          ],
        ],
        steps: [
          [
            String.raw`u_{\mathrm{win}}=12-b,\quad u_{\mathrm{lose}}=0`,
            "The letter b represents the highest rival bid. Losing costs nothing.",
          ],
          [
            String.raw`12-b=0\Rightarrow b=12`,
            "A rival bid of 12 makes you indifferent. Below 12 you prefer winning, and above 12 you prefer losing.",
          ],
        ],
        why: [
          "Why can bidding above my value hurt?",
          "If you bid 15 and the highest rival bid is 14, you win and pay 14 for an item worth 12. A truthful bid would have avoided the loss.",
        ],
        check: [
          "What can you lose by bidding 8 when the rival bids 10?",
          "You lose the item and earn zero. Bidding your value of 12 would win at price 10 and earn two.",
        ],
        skill: "games.auction",
      },
    ],
  },
  {
    subject: "Energy models",
    intro:
      "Picture a curve that assigns each possible input a cost. Low-cost regions receive more probability density. The slope of log density tells us which way to move an input to increase density.",
    chapters: [
      {
        title: "Differentiating a log density",
        text: "An energy function E assigns a number to each input. Exponentiating its negative gives positive weights. Dividing by their total integral turns those weights into a probability density.",
        terms: [
          [
            "Energy function",
            "A function assigning lower energy to inputs with higher model density.",
          ],
          ["Partition function Z", "The integral of the unnormalized weights over all inputs."],
          ["Input score", "Gradient of log density with respect to the input."],
        ],
        steps: [
          [
            String.raw`E(x)=2x^2,\quad p(x)=e^{-2x^2}/Z`,
            "Larger distances from zero increase the energy and reduce the density.",
          ],
          [
            String.raw`\ln p(x)=-2x^2-\ln Z`,
            "The logarithm changes division by Z into subtraction.",
          ],
          [
            String.raw`s(x)=\frac{d}{dx}\ln p(x)=-4x`,
            "Z is constant as the input changes. Differentiating leaves the negative energy gradient.",
          ],
        ],
        why: [
          "Which direction does the score point at x = 3?",
          "It equals −12, so a sufficiently small step left increases density. The sign gives direction and the magnitude measures local steepness.",
        ],
        check: [
          "What is the score for log density −5x² + c with constant c?",
          "The derivative of the constant is zero. The square contributes −10x.",
        ],
        skill: "energy.score",
      },
      {
        title: "Using a score to estimate a clean signal",
        text: "Observe a clean signal X plus independent Gaussian noise of mean zero. Call the noisy observation Y. The score of Y’s density can tell us how far to adjust a noisy reading.",
        terms: [
          [
            "Marginal density",
            "Density of the observation after averaging over possible clean signals.",
          ],
          ["Noise variance", "Expected squared noise amplitude when the noise has zero mean."],
          [
            "Tweedie’s formula",
            "For additive independent Gaussian noise, the conditional mean equals the observation plus noise variance times the marginal score.",
          ],
        ],
        steps: [
          [
            String.raw`\ln p_Y(y)=-y^2/8+c,\quad s_Y(y)=-y/4`,
            "Differentiate with respect to the measured value y. The constant c disappears.",
          ],
          [
            String.raw`E[X\mid Y=4]=4+1\cdot(-4/4)=3`,
            "With noise variance one, a reading of four receives a correction of minus one.",
          ],
        ],
        why: [
          "Why use the density of noisy observations?",
          "The score describes how plausible nearby measurements are after averaging over clean inputs and noise. That averaging is what connects the slope to the conditional mean here.",
        ],
        check: [
          "For the same model, what correction applies at y = −2?",
          "The score is −(−2)/4 = 0.5. Add 0.5 to −2 to estimate −1.5.",
        ],
        skill: "energy.denoising",
      },
    ],
  },
  {
    subject: "Representation learning",
    intro:
      "A representation is a set of features computed from an input. Check whether different inputs still produce distinguishable features and what a training objective can do when they do not.",
    chapters: [
      {
        title: "Recognizing collapse in a spread penalty",
        text: "Suppose a feature takes the two equally likely values −x and x. Its mean is zero and its variance is x². A penalty can encourage that variance to stay near one.",
        terms: [
          [
            "Representation collapse",
            "Different inputs produce identical or nearly identical learned features.",
          ],
          ["Variance target", "A desired amount of spread in a feature."],
          [
            "Stationary point",
            "A parameter setting where the gradient vanishes, which may still have high loss.",
          ],
        ],
        steps: [
          [
            String.raw`L(x)=(x^2-1)^2`,
            "Subtract the target variance of one from the actual variance, then square the mismatch.",
          ],
          [
            String.raw`L'(x)=2(x^2-1)(2x)=4x(x^2-1)`,
            "The outer square contributes twice the mismatch. The inner variance contributes 2x.",
          ],
          [
            String.raw`L'(0)=0,\quad L(0)=1`,
            "At zero both feature values collapse to zero. The gradient also vanishes even though the loss is positive.",
          ],
        ],
        why: [
          "Why might gradient descent stay collapsed?",
          "An update based only on this exact gradient takes a zero step at collapse. Nearby nonzero values can offer a direction of improvement that the exact point lacks.",
        ],
        check: [
          "Where does the penalty achieve zero?",
          "Solve x² = 1. Both 1 and −1 give unit variance and zero penalty.",
        ],
        skill: "representation.variance",
      },
    ],
  },
  {
    subject: "Bandits",
    intro:
      "A learner repeatedly chooses between uncertain options and observes only the selected reward. Measure the expected cost of trying an option whose average reward is lower.",
    chapters: [
      {
        title: "Turning reward gaps into regret",
        text: "Two machines have fixed average rewards of 0.8 and 0.6 points per play. Compare a sequence of choices with always playing the machine with the higher mean.",
        terms: [
          ["Arm", "One available action with an unknown reward distribution."],
          ["Reward gap Δ", "Best expected reward minus the selected arm’s expected reward."],
          [
            "Pseudo-regret",
            "Cumulative loss computed from arm means, with actual or expected selection counts as specified.",
          ],
        ],
        steps: [
          [
            String.raw`\Delta=0.8-0.6=0.2`,
            "Each play of the weaker arm costs one fifth of a point in expectation.",
          ],
          [
            String.raw`R=15(0.2)=3`,
            "Fifteen such plays accumulate three points of pseudo-regret. Plays of the better arm contribute zero.",
          ],
        ],
        why: [
          "Why try the weaker arm at all?",
          "The learner initially lacks the true means. Sampling another arm can reveal a better option or prevent a misleading early observation from determining every future choice.",
        ],
        check: [
          "How many weaker plays produce regret 4 with the same gap?",
          "Divide four by 0.2 to obtain 20 plays.",
        ],
        skill: "bandits.regret",
      },
    ],
  },
  {
    subject: "Reinforcement learning",
    intro:
      "When actions affect future opportunities, a single immediate reward tells only part of the story. Add the current reward to a discounted estimate of what comes next.",
    chapters: [
      {
        title: "Solving a recurring reward problem",
        text: "A process returns to the same state after paying three points every step. Count the next reward at half weight, the following one at quarter weight and continue halving.",
        terms: [
          [
            "State",
            "Information describing the current situation for predicting what happens next.",
          ],
          ["Discount factor γ", "Multiplier on rewards for each additional step into the future."],
          [
            "Bellman equation",
            "A recursive equation expressing value as expected immediate reward plus discounted next-state value.",
          ],
        ],
        steps: [
          [
            String.raw`V=3+3/2+3/4+\cdots`,
            "The first reward counts in full. Every later term is half the one before it.",
          ],
          [
            String.raw`V=3+\tfrac12 V`,
            "After the first reward the same future repeats, with every weight halved.",
          ],
          [
            String.raw`\tfrac12 V=3\Rightarrow V=6`,
            "Subtract half the value from both sides and double to obtain six points.",
          ],
        ],
        why: [
          "What goes wrong if the discount is one?",
          "Each positive reward would count in full forever. This continuing sum grows without bound, so the finite value calculation breaks down.",
        ],
        check: [
          "With reward 3 and discount 0.75, what is V?",
          "Solve V = 3 + 0.75V. The remaining 0.25V equals 3, giving V = 12.",
        ],
        skill: "rl.bellman",
      },
    ],
  },
  {
    subject: "Optimal control",
    intro:
      "Choose an action that changes a system while balancing how closely it reaches a target against how much effort the action costs.",
    chapters: [
      {
        title: "Balancing accuracy against effort",
        text: "A cart starts at zero. A command u moves it u meters. The target is six meters away. Squared distance penalizes missing the target, and squared effort penalizes large commands.",
        terms: [
          ["Control input", "A decision variable that affects how a system moves."],
          ["Tracking error", "Difference between the achieved state and the desired state."],
          [
            "Quadratic cost",
            "A cost made from terms of degree at most two, often weighted squared errors and efforts.",
          ],
        ],
        steps: [
          [
            String.raw`J(u)=(u-6)^2+2u^2`,
            "A miss contributes its squared distance. Effort costs twice the square of the command.",
          ],
          [
            String.raw`J'(u)=2(u-6)+4u=6u-12`,
            "Differentiate both costs with respect to the same command.",
          ],
          [
            String.raw`6u-12=0\Rightarrow u=2`,
            "The slope increases everywhere, so its zero is the unique minimum. Moving two meters leaves a four-meter gap.",
          ],
        ],
        why: [
          "Why intentionally stop short?",
          "Reaching six costs 72 in effort alone. Moving two costs 16 for the miss plus 8 for effort, a smaller total of 24 under this objective.",
        ],
        check: [
          "If the effort weight falls from two to one, what command minimizes cost?",
          "The derivative becomes 2(u − 6) + 2u. Solving 4u = 12 gives u = 3, a larger move toward the target.",
        ],
        skill: "control.quadratic",
      },
    ],
  },
];
