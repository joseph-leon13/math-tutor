"""Nine neural-network lessons with exact arithmetic and vectorized experiments."""

from fractions import Fraction

import numpy as np

from .stats_model import Neural as lesson


def _exact(top: int, bottom: int) -> str:
    q = Fraction(top, bottom)
    if q.denominator == 1:
        return str(q.numerator)
    sign = "-" if q < 0 else ""
    return rf"{sign}\frac{{{abs(q.numerator)}}}{{{q.denominator}}}"


def _pixels(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A scanner records ink darkness {17 * n} on a scale from 0 (blank) to 255 "
            "(fully inked). Find its normalized value on a linear scale from 0 to 1.",
            _exact(n, 15),
        )
    if n <= 7:
        return (
            f"A different scanner records brightness {17 * n}, with 0 black and 255 white. "
            "Your network expects darkness between 0 (white) and 1 (black). "
            "What input value should it receive?",
            _exact(15 - n, 15),
        )
    return (
        f"A 2 by 2 darkness grid has top row ({17 * n}, 255) and bottom row ({17 * n}, 0). "
        "Divide each value by 255 and flatten by rows. Find the dot product with "
        "weights (1/2, −1/2, 1/2, −1/2). There is no bias.",
        _exact(2 * n - 15, 30),
    )


def _initialize(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A fully connected layer receives {n} inputs and has two output units. "
            "How many scalar weights must be initialized, excluding biases?",
            str(2 * n),
        )
    if n <= 7:
        return (
            f"Each of three dense neurons reads {n} inputs. Count all trainable numbers "
            "including a separate bias for each neuron.",
            str(3 * (n + 1)),
        )
    return (
        f"A batch of 32 images is flattened to {n} inputs per image. A dense hidden layer "
        "has four units and feeds two dense outputs. Each receiving unit has one bias. "
        "How many distinct trainable scalar parameters are initialized for this network?",
        str(4 * (n + 1) + 10),
    )


def _activation(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A neuron has weight 2, input {n} and bias −3. Apply ReLU to its weighted "
            "sum including the bias. What activation does it send?",
            str(2 * n - 3),
        )
    if n <= 7:
        return (
            f"The pre-activation z is ln({n}), a natural logarithm. Find the exact "
            "sigmoid activation σ(z) = 1/(1 + exp(−z)).",
            _exact(n, n + 1),
        )
    return (
        f"A sigmoid neuron has input s, weight 2 and bias ln({n}). Find the derivative "
        "of its activation with respect to s at s = 0.",
        _exact(2 * n, (n + 1) ** 2),
    )


def _forward(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A single hidden ReLU receives input {n}, weight 2 and zero bias. A linear "
            "output takes the hidden activation with weight 1 and adds bias 1. "
            "Find the final prediction.",
            str(2 * n + 1),
        )
    if n <= 7:
        return (
            f"A hidden sigmoid has weighted sum 0 including bias. Its output feeds a "
            f"linear neuron with weight {n} and no bias. Find the final prediction.",
            _exact(n, 2),
        )
    return (
        f"Input s = {n} feeds two hidden units. Their activations are ReLU(s − 6) "
        "and ReLU(9 − s). In that order a linear output uses weights 4 and −1 and "
        "adds bias 5. Find its prediction.",
        str(4 * (n - 6) - max(0, 9 - n) + 5),
    )


def _loss(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A classifier predicts p = {n}/10 for a row with target 1. "
            "Compute the signed error using target minus prediction.",
            _exact(10 - n, 10),
        )
    if n <= 7:
        return (
            f"A classifier predicts p = {n}/10 for target 0. Compute the half squared "
            "error on this row.",
            _exact(n * n, 200),
        )
    return (
        f"Two examples have (prediction, target) pairs ({n}/10, 0) and (4/5, 1). "
        "The objective is the mean of their half squared errors. Find its value.",
        _exact(n * n + 4, 400),
    )


def _backprop(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A hidden ReLU sends {n} into a sigmoid output. Prediction is 1/2 and "
            "target is 1. For half squared error find the derivative of loss with "
            "respect to the weight connecting them.",
            _exact(-n, 8),
        )
    if n <= 7:
        return (
            f"A hidden sigmoid activation of 1/2 feeds a sigmoid output through weight "
            f"{n}. The output bias makes the prediction 1/2. For target 0 and half squared "
            "error find the loss derivative with respect to the hidden pre-activation.",
            _exact(n, 32),
        )
    return (
        f"A single input 3 feeds a hidden sigmoid whose activation is 1/2. Its two outgoing "
        f"weights are {n} and 2. Biases make both sigmoid outputs 1/2. Targets in order "
        "are 1 and 0. The loss is the sum of both half squared errors. Find the gradient "
        "with respect to the input-to-hidden weight.",
        _exact(3 * (2 - n), 32),
    )


def _matrix_update(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A column of output corrections already scaled by the learning rate is "
            f"({n}/10, −1/5). The incoming activation vector is (1/4, 1/2). "
            "For the outer product update, find the change added to row 1, column 2.",
            _exact(n, 20),
        )
    if n <= 7:
        return (
            f"Hidden unit 2 sends {n}/10 to sigmoid output 1. That output is 1/2 with "
            "target 0. For half squared loss and learning rate 1, what signed change "
            "is added to weight W₁₂?",
            _exact(-n, 80),
        )
    return (
        f"Two examples have signed correction at output 2 already scaled by the learning "
        f"rate of {n}/20 and −1/5 respectively. Their activations at hidden unit 1 are "
        "1/2 and 1/4. Add the average of the two outer-product changes to W₂₁, "
        "which starts at 1. What is the new weight?",
        _exact(80 + n - 2, 80),
    )


def _curve(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"Start at weight {n} with cost J(w) = w². What weight remains after one "
            "gradient descent step with learning rate 1/4?",
            _exact(n, 2),
        )
    if n <= 7:
        return (
            f"Start at weight {n} with cost J(w) = w². Take one gradient descent step "
            "at rate 3/4. Find the new cost.",
            _exact(n * n, 4),
        )
    return (
        f"For J(w) = w², start with weight {n}. Take a step with rate 1/4 followed by "
        "one with rate 5/4, recomputing the gradient after the first step. "
        "What cost would you plot after both steps?",
        _exact(9 * n * n, 16),
    )


def _training(n: int) -> tuple[str, str]:
    if n <= 4:
        return (
            f"A linear unit predicts w times input 1, with initial w = {n}, no bias "
            "and target 2. Implement one gradient descent step on half squared error at "
            "rate 1/2. What prediction does the next forward pass print for the same input?",
            _exact(n + 2, 2),
        )
    if n <= 7:
        return (
            f"A linear regression loop starts at w = {n}. Each iteration predicts w on "
            "input 1 and takes a gradient descent step on half squared error with target "
            "−1 and rate 1/2. What prediction is printed just before the third update?",
            _exact(n - 3, 4),
        )
    return (
        f"A two-layer linear network has input 1, no biases, hidden weight a = 2 and "
        f"output weight b = {n}. It predicts ba and the target is 0. Compute both "
        "gradients of half squared error before updating either weight. With rate 1/8 "
        "what does the next forward pass predict after one simultaneous update?",
        _exact(8 * n - n**3, 8),
    )


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-z))


def _train_step(x: np.ndarray) -> np.ndarray:
    """Independent copies of a two-layer network, one training row per copy."""
    hidden = _sigmoid(0.5 * x)
    output = _sigmoid(0.8 * hidden)
    d2 = (output - 1) * output * (1 - output)
    d1 = 0.8 * d2 * hidden * (1 - hidden)
    next_hidden = _sigmoid((0.5 - 0.5 * d1 * x) * x - 0.5 * d1)
    return _sigmoid((0.8 - 0.5 * d2 * hidden) * next_hidden - 0.5 * d2)


def _first_gradient(x: np.ndarray) -> np.ndarray:
    hidden = _sigmoid(0.5 * x)
    output = _sigmoid(0.8 * hidden)
    return (output - 1) * output * (1 - output) * 0.8 * hidden * (1 - hidden) * x


LESSONS = (
    lesson(
        "nn.pixels",
        "From handwriting to input numbers",
        1,
        (),
        "A feature vector represents each drawing by a fixed sequence of measurements.",
        "Training and prediction must use the same pixel order, direction of brightness and scale.",
        "A two-pixel row of darkness values (255, 51) becomes (1, 1/5) when divided by 255.",
        _pixels,
        "Which endpoint of this scanner’s scale means fully inked?",
        "Divide darkness by 255. For a brightness reading subtract its normalized value from one.",
        "Treat x as brightness offsets from 128. Clip 128+x to [0, 255] with np.clip and "
        "return normalized darkness.",
        lambda x: 1 - np.clip(128 + x, 0, 255) / 255,
        "Can a detector distinguish a left stroke from a right stroke if it receives only the "
        "sum of pixel values?",
        "Equal totals can come from opposite sides of the image. Without position information "
        "even a perfectly trained detector cannot separate those inputs.",
        "Write down the two left entries and the two right entries separately.",
        "After normalization, subtract the mean darkness on the right from the mean darkness "
        "on the left.",
    ),
    lesson(
        "nn.initialize",
        "Initialize the connections",
        1,
        ("nn.pixels",),
        "A dense layer stores a weight for each input-to-unit connection and usually one bias "
        "per receiving unit.",
        "With receiving units in rows, each row of W has one entry per input. Initialize once "
        "and reuse these parameters across examples.",
        "A layer with five inputs and two units stores ten weights and two biases. Each unit "
        "has fan-in five.",
        _initialize,
        "How many incoming connections does one receiving neuron need?",
        "Multiply inputs by receiving units. If biases are requested, add one per receiving unit.",
        "Use fixed draws (0.5, −0.25) as weights and 0.1 as bias. For each input pair (x, "
        "x²), return the initial raw score.",
        lambda x: 0.5 * x - 0.25 * x**2 + 0.1,
        "Why can identical hidden neurons stay identical during gradient descent?",
        "When incoming parameters, outgoing connections and training signals are symmetric, "
        "both gradients match. Different initial draws can break that symmetry.",
        "Draw a separate weight grid for each pair of consecutive layers.",
        "Count (inputs + 1) × outputs in each dense layer, then add the layer counts. Every "
        "row of the batch uses the same parameters.",
    ),
    lesson(
        "nn.activation",
        "Choose an activation",
        1,
        ("nn.initialize",),
        "An activation converts a weighted sum into the signal sent onward. Its local slope "
        "controls sensitivity to that sum.",
        "ReLU returns max(0,z). For sigmoid output a, the derivative with respect to z is a(1 "
        "− a).",
        "At z = ln 3 the sigmoid output is 3/4. Its slope is (3/4)(1/4) = 3/16.",
        _activation,
        "First identify the score immediately before the activation.",
        "For ReLU, keep only the positive part. For a sigmoid with z = ln k, use exp(−z) = 1/k.",
        "Return the sigmoid slope at each score x. Compute a = 1/(1+np.exp(−x)) once, then "
        "use a in the derivative.",
        lambda x: _sigmoid(x) * (1 - _sigmoid(x)),
        "Why can a sigmoid near one transmit a very small gradient?",
        "Its local derivative contains the factor 1 − a, which approaches zero near one. The "
        "chain rule scales the incoming gradient by that small derivative.",
        "The requested derivative starts before the weighted sum. Which factor connects s to z?",
        "Evaluate a at s = 0. Multiply a(1 − a) by the derivative of the affine score with "
        "respect to s.",
    ),
    lesson(
        "nn.forward",
        "Neurons, layers and the forward pass",
        1,
        ("nn.activation",),
        "A forward pass computes a prediction by passing each layer’s activations into the "
        "next layer.",
        "Each layer applies its own weights, biases and activation. A linear output passes "
        "its score through unchanged.",
        "A hidden ReLU receives score −2 and sends zero. A linear readout with weight 3 and "
        "bias 4 then produces 3 × 0 + 4 = 4.",
        _forward,
        "What number leaves the hidden activation?",
        "Apply the hidden nonlinearity first. Multiply that result by the output weight and "
        "add the output bias. A sigmoid at zero gives 1/2.",
        "For each x compute h = sigmoid(0.5x), then return sigmoid(0.8h). Use sigmoid(z) = "
        "1/(1+np.exp(−z)).",
        lambda x: _sigmoid(0.8 * _sigmoid(0.5 * x)),
        "What expressive power do two affine layers have without a hidden nonlinearity?",
        "Substituting h = ax + b into ch + d gives (ca)x + cb + d. A single affine function "
        "represents that same mapping.",
        "Evaluate both hidden scores before multiplying either by its output weight.",
        "Replace each negative hidden score by zero separately. Form the weighted sum of "
        "those two activations and add the output bias once.",
    ),
    lesson(
        "nn.loss",
        "From error to a cost function",
        1,
        ("nn.forward",),
        "A loss scores one prediction against its target. A cost can average these losses "
        "over a batch.",
        "With signed error E = target minus prediction, half squared loss is E²/2. Its "
        "derivative with respect to prediction is −E.",
        "For target 1 and prediction 3/4, the signed error is 1/4. Squaring and halving gives "
        "a loss of 1/32.",
        _loss,
        "Does the question ask for a signed difference or a penalty?",
        "Subtract the prediction from the target. To obtain half squared loss, square that "
        "difference and divide by two.",
        "For sigmoid predictions p = 1/(1+np.exp(−x)) and target 1, return the individual "
        "half squared losses without averaging.",
        lambda x: 0.5 * (1 - _sigmoid(x)) ** 2,
        "Why does an average signed error of zero fail to establish good predictions?",
        "Equal overestimates and underestimates cancel in a signed sum. Squaring each gap "
        "preserves a positive penalty for either direction.",
        "Keep the two observations separate until both losses are computed.",
        "For two examples, average their half squared losses. Equivalently divide the sum of "
        "their squared gaps by four.",
    ),
    lesson(
        "nn.backprop",
        "Backpropagation through two layers",
        1,
        ("nn.loss",),
        "Backpropagation computes loss derivatives by following the chain rule backward "
        "through saved forward values.",
        "For half squared loss and sigmoid prediction p, the output delta is (p − t)p(1 − p). "
        "A weight gradient multiplies the destination delta by the source activation.",
        "With p = 1/2 and t = 1 the output delta is −1/8. A source activation of 1/4 gives "
        "weight gradient −1/32.",
        _backprop,
        "Compute the derivative with respect to the output score before moving back a connection.",
        "Multiply p − t by p(1 − p). For an output weight multiply by the input it received. "
        "For a hidden delta multiply by the original outgoing weight and by h(1 − h).",
        "For each input x use h = sigmoid(0.5x), p = sigmoid(0.8h) and target 1. Return the "
        "derivative of half squared loss with respect to the first weight 0.5.",
        _first_gradient,
        "Can a hidden bias have a nonzero gradient when its input feature is zero?",
        "The gradient for the input weight includes that zero input. The bias is added "
        "directly to the score and receives the hidden delta even when the feature is zero.",
        "List both paths from the hidden unit to the loss. Do their output deltas have the "
        "same sign?",
        "Add the two products of output delta and original outgoing weight. Multiply the sum "
        "by the hidden sigmoid slope and the original input.",
    ),
    lesson(
        "nn.matrix_update",
        "Read the matrix update on page 99",
        1,
        ("nn.backprop",),
        "A column of destination corrections times a row of source activations forms the "
        "outer product of weight changes.",
        "For half squared loss and sigmoid outputs, use α(t − p)p(1 − p) as the signed "
        "correction to add after scaling by the source activation.",
        "For output correction −0.02 and source activation 0.3, the connection changes by "
        "−0.006. A weight of 0.5 becomes 0.494.",
        _matrix_update,
        "Read the first index as the receiving output and the second as the incoming hidden unit.",
        "Select the correction from the requested row and the activation from the requested "
        "column. Multiply them, applying the learning rate exactly once.",
        "For each source activation x, return the signed output weight change for target 1, "
        "sigmoid output 0.75, half squared loss and learning rate 0.2.",
        lambda x: 0.2 * (1 - 0.75) * 0.75 * (1 - 0.75) * x,
        "Why does a two-element correction vector paired with three inputs give six weight "
        "changes?",
        "Each of the two outputs has a separate connection from every input. The outer "
        "product creates one entry for each of the six pairs.",
        "Find the row-2 column-1 change for each example separately.",
        "Multiply each correction by its own source activation. Average the two products, "
        "then add that signed change to the old weight.",
    ),
    lesson(
        "nn.curve",
        "Read a training curve",
        1,
        ("nn.matrix_update",),
        "A training curve plots a chosen cost against successive updates. Its vertical values "
        "depend on both the objective and the learning rate.",
        "For J(w) = w², gradient descent multiplies w by 1 − 2α. From any nonzero start, cost "
        "shrinks when the absolute multiplier is below one.",
        "With rate 0.75 a weight of 4 becomes −2. The cost falls from 16 to 4 despite the "
        "sign change.",
        _curve,
        "Which quantity is requested after the step, the parameter or its squared cost?",
        "Subtract the learning rate times 2w from the current weight. Square the updated "
        "weight only when a cost is requested.",
        "For each starting weight x, run three gradient descent steps on J(w) = w² at rate "
        "0.75. Return the final costs.",
        lambda x: (x * (1 - 2 * 0.75) ** 3) ** 2,
        "If training loss falls while validation loss rises, what might be happening?",
        "Overfitting can improve agreement with the training examples while performance on "
        "unseen cases worsens. Compare the same held-out set over several updates.",
        "The second gradient depends on the first updated weight.",
        "Multiply the starting weight by each successive factor 1 − 2α. Evaluate the squared "
        "cost after the second multiplication.",
    ),
    lesson(
        "nn.training",
        "Put the training loop into Python",
        1,
        ("nn.curve",),
        "A training iteration runs a forward pass, evaluates loss, computes gradients, then "
        "updates the stored parameters.",
        "Compute every gradient using one consistent parameter snapshot. The next forward "
        "pass uses the updated values.",
        "For input 1, target 0 and linear prediction w = 4, half squared error gives gradient "
        "4. At rate 1/4 the next prediction is 3.",
        _training,
        "Mark whether each printed prediction appears before or after the update.",
        "On input 1 with prediction w and target t, replace w by w − α(w − t). Keep the "
        "resulting value for the next iteration.",
        "For each x independently start with sigmoid layers h = σ(0.5x), p = σ(0.8h) and zero "
        "biases. Use target 1 and half squared error. Update both weights and both biases "
        "simultaneously at rate 0.5, then return each new prediction.",
        _train_step,
        "What breaks if the program changes the output weight before calculating the hidden "
        "gradient?",
        "The new weight belongs to a different forward computation. Combining it with the old "
        "activations generally gives a gradient inconsistent with the original loss.",
        "For prediction ab, which original factor remains when differentiating with respect to a?",
        "Compute error e = ab − target. The gradients are eb for a and ea for b. Subtract the "
        "scaled gradients simultaneously before multiplying the new weights.",
    ),
)
