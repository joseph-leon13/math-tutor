"""One graded skill per chapter of the introductory machine learning guide."""

from fractions import Fraction

import numpy as np

from .stats_model import ML as lesson


def _exact(a: int, b: int = 1) -> str:
    value = Fraction(a, b)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return sign + rf"\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def _dataset(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"An email dataset has {10 * n} rows. Reserve 20% for testing. How many rows "
            "remain for training?",
            str(8 * n),
        )
    if n < 8:
        return (
            f"Of {10 * n} reviewed messages, reserve 10% of all rows for validation and 20% "
            "of all rows for testing. How many training rows remain?",
            str(7 * n),
        )
    return (
        f"Each of {n} senders contributed 12 messages. Keep senders together to prevent "
        "leakage. Hold out two senders for testing and two different senders for validation. "
        "How many messages train the model?",
        str(12 * (n - 4)),
    )


def _linear(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A transfer of size {n} MB takes 2 seconds per MB plus 1 second of overhead "
            "according to a fitted line. Find its predicted duration in seconds.",
            str(2 * n + 1),
        )
    if n < 8:
        return (
            f"A line predicts 3 seconds per MB plus 2 seconds of overhead. A {n} MB transfer "
            "takes 10 seconds. Find the signed residual, observed minus predicted, in "
            "seconds.",
            str(8 - 3 * n),
        )
    return (
        "A line predicts 2 seconds per MB plus 1 second of overhead. Two transfers of 1 MB "
        f"and {n} MB took 4 seconds and 7 seconds respectively. What is the mean squared "
        "error in seconds squared?",
        _exact(1 + (2 * n - 6) ** 2, 2),
    )


def _bias(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            "A neuron computes 3 times its input plus a bias. Its score at input 2 is "
            f"{6 + n}. Find the bias.",
            str(n),
        )
    if n < 8:
        return (
            f"A neuron has weights (2, −3) and input ({n}, 2). Its score before activation is "
            "4. Find its bias.",
            str(10 - 2 * n),
        )
    return (
        f"A neuron computes weight times input plus bias. Inputs 1 and 3 give scores {n + 2} "
        f"and {n + 6} respectively. Find the bias.",
        str(n),
    )


def _logistic(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"The spam score z gives exp(−z) = {n}. Find the spam probability 1/(1 + exp(−z)).",
            _exact(1, n + 1),
        )
    if n < 8:
        return (
            f"The spam logit z equals ln({n}). Find the spam probability exp(z)/(1 + exp(z)).",
            _exact(n, n + 1),
        )
    return (
        f"A spam model starts at logit ln({n}). A new feature adds ln(2) to the logit. Find "
        "the probability of legitimate mail, the complement of sigmoid of the new score.",
        _exact(1, 2 * n + 1),
    )


def _log_loss(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A reviewed spam email was assigned spam probability exp(−{n}). Find its "
            "natural-log loss.",
            str(n),
        )
    if n < 8:
        return (
            f"A legitimate email was assigned spam probability 1 − exp(−{n}). Find its "
            "natural-log loss.",
            str(n),
        )
    return (
        f"One spam email receives spam probability exp(−{n}). A legitimate email receives "
        f"spam probability 1 − exp(−{n + 3}). Find their mean natural-log loss.",
        _exact(2 * n + 3, 2),
    )


def _training(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"The weight is 5 and its loss gradient is {n}. Use learning rate 1/2. Find the "
            "weight after one gradient descent step.",
            _exact(10 - n, 2),
        )
    if n < 8:
        return (
            f"A logistic model with weight 1 predicts probability 1/2 for feature {n} and "
            "label 0. The weight gradient is (probability − label) times feature. Find the "
            "new weight after one gradient descent step at learning rate 1/2.",
            _exact(4 - n, 4),
        )
    return (
        "A logistic model starts at weight and bias zero. Its two examples have (feature, "
        f"label) pairs ({n}, 1) and (2, 0). Both probabilities start at 1/2. Average the "
        "gradients (probability − label) times feature. What weight results from one batch "
        "update at learning rate 1/2?",
        _exact(n - 2, 8),
    )


def _tree(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A tree leaf has {n} spam and {5 - n} legitimate messages. Estimate the spam "
            "probability from the observed fraction with no smoothing.",
            _exact(n, 5),
        )
    if n < 8:
        return (
            f"A tree leaf has one spam and {n} legitimate messages. Compute its binary Gini "
            "impurity 2p(1 − p), where p is the spam fraction.",
            _exact(2 * n, (n + 1) ** 2),
        )
    return (
        f"A tree splits {n + 4} messages into a pure leaf of {n} legitimate messages and "
        "another leaf with two spam and two legitimate. Find the size-weighted average of "
        "the child Gini impurities. For spam fraction p, Gini is 2p(1 − p).",
        _exact(2, n + 4),
    )


def _ensemble(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"Three regression trees predict {n}, {n + 1} and {n + 5} seconds. What does a "
            "forest averaging their predictions return in seconds?",
            str(n + 2),
        )
    if n < 8:
        return (
            f"A boosted model predicts 10 seconds. Its next tree predicts a correction of {n} "
            "seconds. With learning rate 1/2, find the updated prediction in seconds.",
            _exact(20 + n, 2),
        )
    return (
        f"A model starts at 2 seconds on an example whose target is {4 * n} seconds. Each new "
        "tree predicts the full current residual (target minus prediction). Apply half of "
        "each correction. What is the prediction after two successive trees?",
        _exact(6 * n + 1, 2),
    )


def _clustering(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A one-dimensional k-means cluster contains {n - 1}, {n} and {n + 4}. Find its "
            "updated centroid.",
            str(n + 1),
        )
    if n < 8:
        return (
            f"K-means has centers 0 and 10. Assign readings 1, 2, {n + 1} and 10 to the "
            "nearest center. Find the updated right centroid.",
            _exact(n + 11, 2),
        )
    return (
        f"The current cluster contains {n} readings with mean 12. Its most distant reading, "
        "30, is flagged as noise and removed. Find the new centroid of the remaining "
        "readings.",
        _exact(12 * n - 30, n - 1),
    )


def _embeddings(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            "A retrieval system scores by dot product. Find the score of a query (2, 1) and "
            f"document ({n}, 3).",
            str(2 * n + 3),
        )
    if n < 8:
        return (
            f"Two embeddings have lengths 3 and 4 and dot product {n}. Compute their cosine "
            "similarity.",
            _exact(n, 12),
        )
    return (
        f"A query has length 2. Document A has length 5 and dot product {n} with the query. "
        "Document B has length 4 and dot product 6 with the query. Find the cosine "
        "similarity margin, score A minus score B.",
        _exact(2 * n - 15, 20),
    )


def _evaluation(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A filter flags {n} spam and {5 - n} legitimate messages. Find its precision "
            "among flagged messages.",
            _exact(n, 5),
        )
    if n < 8:
        return (
            f"A filter flags {n} spam and two legitimate messages. It misses three spam "
            "messages. Find its recall among actual spam messages.",
            _exact(n, n + 3),
        )
    return (
        f"At a spam cutoff of 0.7 inclusive, scores of 0.9 occur on {n} spam and 5 legitimate "
        "emails. Scores of 0.7 occur on 2 spam and 1 legitimate email. Scores of 0.4 occur "
        "on 1 spam and 5 legitimate emails. Find F1 = 2TP/(2TP + FP + FN).",
        _exact(2 * (n + 2), 2 * (n + 2) + 7),
    )


def _convolution(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A CNN applies the horizontal filter [−1, 1] to ink intensities [1, {n}]. "
            "Multiply matching entries without flipping and sum. Find the response with zero "
            "bias.",
            str(n - 1),
        )
    if n < 8:
        return (
            f"A CNN uses the kernel [[−1, 1], [−1, 1]] without flipping on patch [[1, {n}], "
            "[2, 4]]. Sum matching products and add bias −1. Find the score before "
            "activation.",
            str(n),
        )
    return (
        f"Slide the CNN kernel [−1, 1] across [3, 1, {n + 2}, 2] without flipping, stride "
        "one, no padding or bias. Take matching dot products and replace negative responses "
        "by zero. What is the maximum pooled response?",
        str(n + 1),
    )


def _attention(n: int) -> tuple[str, str]:
    if n < 5:
        return (
            f"A query assigns weights 1/4 and 3/4 to scalar values 2 and {2 * n}. Find the "
            "attention output.",
            _exact(2 + 6 * n, 4),
        )
    if n < 8:
        return (
            f"An attention head has already exponentiated two scores, giving 1 and {n}. "
            "Normalize by their sum and mix the respective scalar values 0 and 2. Find the "
            "output.",
            _exact(2 * n, n + 1),
        )
    return (
        f"One query has scaled scores 0, ln({n}) and ln(20), with scalar values 1, 4 and 10 "
        "respectively. A causal mask excludes the third token. Apply softmax over allowed "
        "scores only. Find the mixed value.",
        _exact(1 + 4 * n, n + 1),
    )


LESSONS = (
    lesson(
        "ml.dataset",
        "Turn a question into a dataset",
        1,
        (),
        "Each row represents an example. Features must be available when the prediction is made.",
        "Reserve separate validation and test examples before learning preprocessing rules "
        "from training rows.",
        "With 50 messages, holding back 10 for testing and 5 for validation leaves 35 "
        "training rows.",
        _dataset,
        "Which rows are unavailable when the model fits its parameters?",
        "Multiply each reserved fraction by the original total. Subtract both reserved "
        "counts from the total.",
        "Standardize each feature x using a previously fitted training mean of 2 and "
        "standard deviation of 3.",
        lambda x: (x - 2) / 3,
        "Why might a random message split overstate performance on new senders?",
        "A model can recognize repeated sender details. Keeping a sender in one split tests "
        "transfer to unseen people.",
        "Which senders remain after both reservations?",
        "Subtract held-out senders from the sender count. Multiply the remaining count by "
        "messages per sender.",
    ),
    lesson(
        "ml.linear",
        "A straight line and its cost",
        1,
        ("ml.dataset",),
        "A fitted line predicts an output by multiplying the feature by its slope and adding "
        "an intercept.",
        "A residual here is observed minus predicted. Mean squared error averages squared "
        "residuals over observations.",
        "Predictions of 3 and 5 against targets 5 and 4 leave residuals 2 and −1. The mean "
        "squared error is (4 + 1)/2 = 2.5.",
        _linear,
        "Which part of the prediction stays the same at every file size?",
        "Multiply size by seconds per MB and add overhead once. For a residual subtract that "
        "prediction from the observation.",
        "Return the squared error for each input x when a line predicts 2x + 1 and the "
        "observed target is 4.",
        lambda x: (4 - (2 * x + 1)) ** 2,
        "Could two opposite residuals hide a poor fit?",
        "Yes. Errors of 10 and −10 average to zero. Squaring first gives a mean squared "
        "error of 100.",
        "What does the model predict for each of the two transfers?",
        "Pair each prediction with its own observed duration. Square each difference before "
        "averaging the two costs.",
    ),
    lesson(
        "ml.bias",
        "Where does the bias come from?",
        1,
        ("ml.linear",),
        "A bias shifts a neuron's score by a constant independent of its input.",
        "Work with scores before activation. The bias equals the score when all features are zero.",
        "Weights (2, 1) on input (3, 4) contribute 6 + 4 = 10. A score of 7 requires bias −3.",
        _bias,
        "How much of the score do the weighted inputs explain?",
        "Multiply each input by its own weight. Subtract the sum of these products from the "
        "observed score.",
        "For each input x return a neuron's score before activation with weight −2 and bias 3.",
        lambda x: 3 - 2 * x,
        "Can two neurons start with zero bias and still produce different scores?",
        "Yes. Different weights can give different weighted sums on the same nonzero input.",
        "Which unknown disappears when you subtract the two scores?",
        "Divide the score change by the input change to recover the weight. Substitute in "
        "either observation and isolate the bias.",
    ),
    lesson(
        "ml.logistic",
        "Logistic regression and the sigmoid",
        1,
        ("ml.bias",),
        "The sigmoid converts a real score into a probability between zero and one.",
        "For binary outcomes the other class has probability one minus this probability.",
        "A score of ln 3 gives odds exp(ln 3) = 3. Three parts positive and one part "
        "negative give probability 3/4.",
        _logistic,
        "Does the given exponential use the score or its negative?",
        "Use 1/(1 + exp(−z)) or multiply top and bottom by exp(z) to get exp(z)/(1 + exp(z)).",
        "For each logit x return its sigmoid probability using NumPy's exponential.",
        lambda x: 1 / (1 + np.exp(-x)),
        "Why does adding the same amount to a logit change probabilities by different amounts?",
        "Sigmoid is steep near zero and nearly flat at either extreme. Equal shifts change "
        "the odds by the same factor.",
        "What happens when you exponentiate a sum of natural logarithms?",
        "Multiply the two odds factors. Divide the resulting odds by one plus those odds, "
        "then take the complement.",
    ),
    lesson(
        "ml.log_loss",
        "Log loss and the size of a mistake",
        1,
        ("ml.logistic",),
        "Log loss is the negative natural logarithm of the probability assigned to the "
        "observed class.",
        "For a negative label use one minus the positive class probability. A probability of "
        "zero on the true label gives infinite loss.",
        "A legitimate email with predicted spam probability 1 − exp(−2) receives true-class "
        "probability exp(−2). Its loss is 2.",
        _log_loss,
        "Which outcome did the reviewer actually observe?",
        "Select the probability of that outcome. The natural logarithm undoes exp, and the "
        "leading minus reverses the sign.",
        "Compute positive-label log loss for each logit x, using the sigmoid probability and "
        "natural logarithm.",
        lambda x: np.logaddexp(0, -x),
        "Why does a confident wrong prediction hurt more than a hesitant one?",
        "As the observed class probability approaches zero, its logarithm decreases without "
        "bound. The negative logarithm grows.",
        "Do the two reported spam probabilities refer to the same observed class?",
        "Take the spam probability for the first message and the legitimate probability for "
        "the second. Average their individual negative logs.",
    ),
    lesson(
        "ml.training",
        "Trace one training step by hand",
        1,
        ("ml.log_loss",),
        "Gradient descent adjusts a parameter by subtracting the learning rate times its "
        "loss derivative.",
        "With sigmoid and binary log loss the derivative with respect to a weight is "
        "(predicted probability − label) times its feature.",
        "For probability 1/4, label 1 and feature 4, the gradient is −3. At rate 1/2 a "
        "weight of 1 rises to 2.5.",
        _training,
        "Does the derivative point toward increasing or decreasing loss?",
        "Use the supplied gradient or compute it from probability, label and feature. "
        "Subtract the scaled gradient from the old weight.",
        "For each feature x compute the weight after one step from zero weight and bias, "
        "label 1 and learning rate 0.2. The initial probability is 0.5.",
        lambda x: -0.2 * (0.5 - 1) * x,
        "Why does a zero feature give no direct gradient for its weight?",
        "That weight contributes its value times zero to the score. The bias can still "
        "receive a gradient because it enters additively.",
        "Which example contributes a negative weight gradient?",
        "Use the same starting probability for both examples. Average the signed gradients "
        "before subtracting the scaled mean from zero.",
    ),
    lesson(
        "ml.tree",
        "Learn a decision tree",
        1,
        ("ml.training",),
        "A binary tree routes examples to leaves. Class proportions at a leaf describe the "
        "mixture there.",
        "Gini impurity equals twice the product of the two class fractions and vanishes at a "
        "pure leaf.",
        "A leaf with one spam and three legitimate messages has spam fraction 1/4. Its Gini "
        "impurity is 2 × 1/4 × 3/4 = 3/8.",
        _tree,
        "How many examples reach this leaf in total?",
        "Divide spam count by leaf size to find p. For impurity multiply p by its complement "
        "and double the product.",
        "For each feature x return spam probability 0.2 if x is below 1 and 0.8 otherwise. "
        "Use a vectorized split.",
        lambda x: np.where(x < 1, 0.2, 0.8),
        "Why can a perfectly pure training leaf be unreliable?",
        "A leaf containing one observation is pure by construction. Its estimated "
        "probability may vary widely with a new sample.",
        "Should a tiny leaf contribute as much as a large leaf?",
        "Compute each child's impurity separately, multiply by its share of all messages, "
        "then sum the weighted impurities.",
    ),
    lesson(
        "ml.ensemble",
        "Random forests and gradient boosting",
        1,
        ("ml.tree",),
        "A regression forest averages individual predictions. Boosting adds a sequence of "
        "scaled corrections.",
        "For squared-error boosting each new tree can learn residuals from the current model.",
        "From a prediction of 6, a tree correction of −2 at learning rate 1/4 shifts the "
        "prediction to 6 − 0.5 = 5.5.",
        _ensemble,
        "Are the trees giving full predictions or corrections to an existing prediction?",
        "Average full predictions for the forest. In boosting add the correction multiplied "
        "by the learning rate.",
        "Return the boosted prediction for each x if the current prediction is 3, the next "
        "tree predicts −2 for x below 0 and 4 otherwise, and the rate is 0.25.",
        lambda x: 3 + 0.25 * np.where(x < 0, -2, 4),
        "Why might a forest of identical trees fail to improve on one tree?",
        "Identical trees make the same errors. Averaging helps when at least some errors "
        "vary across the trees.",
        "How much of the original gap remains after the first correction?",
        "Move halfway to the target. Recompute the residual from that intermediate "
        "prediction, then add half of the new residual.",
    ),
    lesson(
        "ml.clustering",
        "Clustering by distance and density",
        1,
        ("ml.ensemble",),
        "K-means alternates between assigning points to their closest centers and averaging "
        "each assigned group.",
        "Use comparable feature scales for distances. An extreme observation can move a "
        "centroid substantially.",
        "Centers 0 and 8 divide a number line at 4. Readings 1, 5 and 9 give a new right "
        "centroid of (5 + 9)/2 = 7.",
        _clustering,
        "Which observations belong to the group whose center you need?",
        "If centers are given, compare distances to the original centers first. Average just "
        "the observations assigned to the requested group.",
        "For each x return its closest center among −1 and 2 using absolute distance. "
        "Resolve ties toward −1.",
        lambda x: np.where(np.abs(x + 1) <= np.abs(x - 2), -1, 2),
        "Why might a density method leave an isolated observation unassigned?",
        "It may have too few neighbors to form a dense region and lie outside every dense "
        "cluster's reach.",
        "Can you recover the original sum of the readings from the mean?",
        "Multiply mean by count. Subtract the removed value from the sum and divide by the "
        "remaining count.",
    ),
    lesson(
        "ml.embeddings",
        "Embeddings and nearest-neighbor search",
        1,
        ("ml.clustering",),
        "An embedding represents an item with coordinates. A dot product measures alignment "
        "while retaining length factors.",
        "For nonzero embeddings divide the dot product by both lengths to obtain cosine "
        "similarity.",
        "The vectors (3, 4) and (1, 0) have dot product 3 and lengths 5 and 1. Their cosine "
        "similarity is 3/5.",
        _embeddings,
        "Does the requested score include normalization?",
        "Add products of matching coordinates for the dot product. For cosine divide by the "
        "product of the two lengths.",
        "For each x return the cosine similarity between (x, 1) and (1, 0).",
        lambda x: x / np.sqrt(x**2 + 1),
        "Can doubling a document embedding change its retrieval rank?",
        "Doubling changes its dot product with a fixed query. Its cosine stays the same "
        "since its length also doubles.",
        "Which length changes from one candidate to the other?",
        "Normalize each dot product by its own pair of lengths. Subtract B's normalized "
        "score from A's.",
    ),
    lesson(
        "ml.evaluation",
        "Evaluate a classifier",
        1,
        ("ml.embeddings",),
        "Precision asks how many flags were correct. Recall asks how many actual positives "
        "were flagged.",
        "Use flagged count as precision's denominator and actual positive count as recall's. "
        "A zero denominator requires an explicit convention.",
        "Four true flags, one false flag and two misses give precision 4/5 and recall 4/6.",
        _evaluation,
        "Are you considering all flags or all real spam?",
        "Divide true positives by true positives plus false positives for precision, or by "
        "true positives plus false negatives for recall.",
        "For each model score x return 1 if its sigmoid probability is at least 0.75 and 0 "
        "otherwise.",
        lambda x: (1 / (1 + np.exp(-x)) >= 0.75).astype(int),
        "Could a model with high accuracy catch no spam?",
        "Yes. If only one in a hundred messages is spam, marking every message legitimate "
        "gives 99% accuracy and zero recall.",
        "Which score groups are flagged when equality counts?",
        "Sum spam above or at threshold for TP and legitimate mail there for FP. Count "
        "missed spam below threshold for FN. Substitute into the F1 formula.",
    ),
    lesson(
        "ml.convolution",
        "Convolutions on handwriting",
        1,
        ("ml.evaluation",),
        "A CNN filter applies the same local weights at every valid location, allowing a "
        "pattern to trigger across the image.",
        "Use the neural network convention of matching entries without reversing the kernel. "
        "Add the bias once per output position.",
        "The filter [−1, 1] on [2, 5] gives −2 + 5 = 3. Reversing the intensities changes "
        "the sign.",
        _convolution,
        "Which entries of the patch receive negative weights?",
        "Multiply corresponding entries and add all products. Include any bias once after the sum.",
        "For each x apply [−1, 1] without flipping to [2, x], add bias 1 and return the ReLU "
        "output, which clips negative scores to zero.",
        lambda x: np.maximum(0, x - 1),
        "What happens if both pixels under [−1, 1] brighten by the same amount?",
        "The two contributions cancel exactly. The filter detects a local difference and "
        "ignores a uniform shift.",
        "How many adjacent pairs fit in four positions?",
        "Compute right minus left in each consecutive pair. Clip negative scores to zero and "
        "keep the largest response.",
    ),
    lesson(
        "ml.attention",
        "Transformers and self-attention",
        1,
        ("ml.convolution",),
        "An attention head mixes values using normalized weights from a query's "
        "compatibility with allowed keys.",
        "Softmax exponentiates each allowed score and divides by the sum of the allowed "
        "exponentials. The weights sum to one.",
        "Scores 0 and ln 3 give exponentials 1 and 3. With values 2 and 6 the output is (2 + "
        "18)/4 = 5.",
        _attention,
        "Are the supplied numbers already weights, or do they still need to sum to one?",
        "Normalize exponentials by their sum if necessary. Multiply each value by the "
        "matching weight and add.",
        "For each x use scores 0 and x with respective values 2 and 6. Return the attention "
        "output after softmax.",
        lambda x: (2 + 6 * np.exp(x)) / (1 + np.exp(x)),
        "Does adding a constant to every visible score change the output?",
        "No. The exponentials acquire the same positive multiplier, which cancels between "
        "the numerator and denominator.",
        "Which tokens can this query actually see?",
        "Exclude the masked score and value completely. Exponentiate the remaining scores, "
        "normalize and form the weighted sum.",
    ),
)
