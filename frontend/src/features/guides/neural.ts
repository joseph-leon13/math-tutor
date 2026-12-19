import { neuralSubject } from "./links";
import type { Guide } from "./types";
const f = String.raw;
export const neural: Guide = {
  subject: neuralSubject,
  intro:
    "Build a network from the first pixel to a second prediction. The reading notes use PDF pages from Tariq Rashid’s Make Your Own Neural Network.",
  chapters: [
    {
      skill: "nn.pixels",
      title: "From handwriting to input numbers",
      text: "Imagine a tiny square of paper with four regions. Can we detect ink on the left? First decide how to represent the page. We will store the darkness of each region as a number. A model can only learn from distinctions kept in those numbers.",
      terms: [
        [
          "Input layer",
          "The values passed into the first learned calculation. The input nodes here simply present the numbers.",
        ],
        ["Feature vector x", "An ordered list of input measurements."],
        [
          "Target t",
          "The desired output supplied by a label. We use 1 for a left stroke and 0 for no left stroke.",
        ],
        ["Flattening", "Rearranging a grid into a single list in a fixed order."],
      ],
      steps: [
        [
          f`D=\begin{bmatrix}255&0\\255&0\end{bmatrix}`,
          "Here 255 means fully inked and 0 means blank. Read the top row left to right, then the bottom row.",
        ],
        [
          f`x=(255,0,255,0)/255=(1,0,1,0)`,
          "Divide every measurement by 255 so each lies between zero and one. The target is recorded separately.",
        ],
        [
          f`z=0.5x_1-0.5x_2+0.5x_3-0.5x_4`,
          "Try a hand-built detector. Give the two left regions positive weights and the right regions negative weights.",
        ],
        [
          "z=0.5(1)-0.5(0)+0.5(1)-0.5(0)=1",
          "Each dark region on the left contributes one half. In a trained network the multipliers would be learned.",
        ],
      ],
      why: [
        "Why bother preserving the order?",
        "The first weight always acts on the first input. If training reads by row and prediction reads by column, the same drawing sends ink to different connections.",
      ],
      check: [
        "What happens with all four regions dark?",
        "The two halves on the left sum to 1. The two on the right subtract 1. The score is zero. This measures contrast.",
      ],
      visual: "pixels",
      pages: "43–52, 102–104",
    },
    {
      skill: "nn.initialize",
      title: "Initialize the connections",
      text: "Give two input values to two hidden neurons. Draw a line for every connection. At creation we allocate a separate number for every line. A random number generator supplies the starting weights. Save these values before the first prediction.",
      terms: [
        [
          "Dense / fully connected layer",
          "Every unit receives a connection from every input to the layer.",
        ],
        ["Fan-in", "The count of incoming connections to one neuron."],
        [
          "Weight matrix W",
          "A table of multipliers. Here each row belongs to a receiving unit and each column to a sending unit.",
        ],
        [
          "Bias vector b",
          "One adjustable offset per receiving unit. Zero is a possible initial value.",
        ],
        [
          "Seed",
          "A starting value for a pseudorandom generator that can reproduce a sequence of draws.",
        ],
      ],
      steps: [
        [
          f`2\ \text{inputs}\times2\ \text{units}=4\ \text{weights}`,
          "Each of the two hidden units has fan-in two. Add two biases for six trainable numbers.",
        ],
        [
          f`W=\begin{bmatrix}0.5&-0.2\\0.1&0.4\end{bmatrix},\quad b=\begin{bmatrix}0\\0\end{bmatrix}`,
          "Use these illustrative draws. Positive and negative weights let an input raise one score and lower another.",
        ],
        [
          f`x=\begin{bmatrix}1\\0.5\end{bmatrix},\quad z_1=0.5(1)-0.2(0.5)+0=0.4`,
          "Pair the first row with the inputs. The second product is −0.1. Adding it to 0.5 gives 0.4.",
        ],
        [
          "z_2=0.1(1)+0.4(0.5)+0=0.3",
          "The second unit reads the same inputs through the second row.",
        ],
        [
          f`z=Wx+b=\begin{bmatrix}0.4\\0.3\end{bmatrix}`,
          "The matrix expression abbreviates the two calculations. Each bias shifts the corresponding score.",
        ],
      ],
      why: [
        "Where did the random range come from?",
        "It is a design choice. Summing many independent inputs can increase score variance. One common approach scales the standard deviation of the starting weights with 1/√fan-in. The appropriate scale depends on the activation and architecture. Replacing the weights with new draws every pass would erase learning.",
      ],
      check: [
        "With three inputs and two hidden units, what shape is W?",
        "There are two receiving rows and three sending columns. That is 2 × 3, plus two biases.",
      ],
      visual: "dense",
      pages: "49–56, 64–69, 103–104, 132–133",
    },
    {
      skill: "nn.activation",
      title: "Choose an activation",
      text: "A neuron has a raw score z. The activation function turns that score into a signal a for the next layer. Compare two choices on the same score. Moving the slider also shows how fast the signal changes.",
      terms: [
        ["Sigmoid σ(z)", "Read “sigmoid of z.” A smooth curve approaching 0 and 1 at its ends."],
        [
          "Rectified linear unit (ReLU)",
          "Read “ree-loo.” It replaces negative scores with zero and passes positive scores through.",
        ],
        ["Saturation", "A region where changing the score barely affects the activation."],
        ["Local derivative", "The slope of this one operation at its current input."],
      ],
      steps: [
        [
          f`\sigma(z)=\frac{1}{1+e^{-z}}`,
          "The constant e is approximately 2.71828. At z = 1, the negative exponent gives 1/e ≈ 0.36788.",
        ],
        [f`\sigma(1)\approx1/(1+0.36788)\approx0.73106`, "Add one, then divide one by the total."],
        [
          f`\sigma'(z)=\sigma(z)(1-\sigma(z))`,
          "The prime means derivative. To get the slope, multiply the output by the distance from that output to one.",
        ],
        [
          "0.73106(1-0.73106)\\approx0.19661",
          "A tiny increase of 0.01 in z raises this activation by roughly 0.00197.",
        ],
        [
          f`\operatorname{ReLU}(-1)=0,\quad\operatorname{ReLU}(1)=1`,
          "ReLU has slope zero on the negative side and one on the positive side. Its corner at zero has no unique derivative.",
        ],
      ],
      why: [
        "What does adding bias do to this curve?",
        "If z = wx + b then the sigmoid reaches its midpoint when wx + b = 0. With w = 1 and b = −2 that happens at x = 2. The midpoint moved because we added an offset.",
      ],
      check: [
        "What is the sigmoid slope at z = 0?",
        "The output is 1/(1+1) = 0.5. Multiplying 0.5 by 1 − 0.5 gives 0.25.",
      ],
      visual: "activation",
      pages: "43–47, 95–96",
    },
    {
      pages: "52–71",
      visual: "network",
      skill: "nn.forward",
      title: "Neurons, layers and the forward pass",
      text: "Build a network with one input x = 1, one hidden neuron and one output neuron. Both neurons use a sigmoid. The target is 1. Two sets of trainable weights make this a two-layer network when we count trainable layers.",
      terms: [
        [
          "Neuron / unit",
          "A computation that combines inputs with weights and a bias, then applies an activation.",
        ],
        [
          "Activation function",
          "A rule applied to the raw score. ReLU returns the larger of zero and z. A sigmoid returns a smooth S-shaped response.",
        ],
        ["Hidden layer", "Intermediate units whose outputs feed later layers."],
        [
          "Forward pass",
          "Compute predictions from inputs using current parameters. During training we save intermediate values.",
        ],
        [
          "Summation ∑",
          "Capital sigma means add the indicated terms. The subscript is a counting index.",
        ],
      ],
      steps: [
        [
          f`z=\sum_{i=1}^n w_ix_i+b=w_1x_1+\cdots+w_nx_n+b`,
          "For one neuron, pair each input with its own weight and add the products. Below we have one connection per layer, so the subscripts now label layers.",
        ],
        ["z_1=0.5(1)+0=0.5", "Multiply the single input by the first weight. Add the first bias."],
        [
          f`h=\sigma(0.5)=1/(1+0.60653)\approx0.62246`,
          "The hidden activation h becomes the next input.",
        ],
        ["z_2=0.8(0.62246)+0\\approx0.49797", "The second weight scales the hidden activation."],
        [
          f`p=\sigma(z_2)\approx0.62198`,
          "The second sigmoid gives the final prediction. No weights have changed yet.",
        ],
      ],
      why: [
        "Why insert an activation between layers?",
        "Without it, multiplying (ax + b) by c and adding d gives (ca)x + (cb + d). That is still a single straight line. A nonlinear activation lets a network represent bends.",
      ],
      check: [
        "What if w₂ = 0 and b₂ = 0?",
        "The output score is 0 regardless of h. The sigmoid then returns 0.5.",
      ],
    },

    {
      skill: "nn.loss",
      title: "From error to a cost function",
      text: "The network just predicted about 0.622 for a target of 1. We need a number that gets smaller when the prediction improves. Choose a loss before working backward, because that choice changes the derivative.",
      terms: [
        [
          "Signed error",
          "Here target minus prediction, t − p. Reversing this convention reverses the sign.",
        ],
        ["Half squared error", "Half the square of the gap on one observation."],
        ["Cost J", "Here the average loss across training examples."],
        [
          "Binary cross-entropy",
          "Negative natural log of the probability assigned to the correct class.",
        ],
      ],
      steps: [
        [
          "E=t-p=1-0.622=0.378",
          "The prediction is too low. If a different row missed by −0.378, the signed errors would add to zero.",
        ],
        [
          f`L=\tfrac12 E^2=\tfrac12(0.378)^2\approx0.07144`,
          "Squaring makes either direction count. Using the unrounded value of p gives 0.07145.",
        ],
        [
          f`J=\frac{L_1+L_2}{2}=\frac{0.07145+0.02}{2}=0.045725`,
          "If a second row has loss 0.02, add the losses and divide by the two examples.",
        ],
        [
          f`\frac{\partial L}{\partial p}=\tfrac12\cdot2(p-t)=p-t`,
          "Rewrite the square as (p − t)². The power rule brings down 2, which cancels the half. The derivative is negative here.",
        ],
      ],
      why: [
        "Why does another tutorial get a different slope?",
        "For target one, cross-entropy is −ln p. Its slope with respect to p is −1/p. Multiplying by p(1−p) leaves p−1. For half squared error the slope with respect to p already equals p−1, so the sigmoid factor remains.",
      ],
      check: [
        "What is the penalty if p equals the target?",
        "The gap is zero. Squaring it and dividing by two still gives zero.",
      ],
      visual: "loss",
      pages: "90–96",
    },
    {
      pages: "91–101, 140",
      skill: "nn.backprop",
      title: "Backpropagation through two layers",
      text: "Keep the previous prediction. This time use half the squared error so you can see each sigmoid slope. Backpropagation computes gradients. The optimizer then uses them to change both weights and both biases.",
      terms: [
        [
          "Computational graph",
          "Operations connected by arrows showing which values depend on which others.",
        ],
        [
          "Backpropagation",
          "Apply the chain rule backward through the graph. Add contributions when a value feeds several paths.",
        ],
        ["Delta δ", "Here δ is the derivative of loss with respect to a layer’s pre-activation."],
        [
          "Optimizer",
          "The algorithm that uses gradients to update parameters. Here it is plain gradient descent.",
        ],
        [
          "Transpose (ᵀ)",
          "Swap rows and columns. For a column of deltas and a column of inputs, δxᵀ forms a grid of weight derivatives.",
        ],
      ],
      steps: [
        [
          f`L=\tfrac12(p-1)^2\approx0.07145`,
          "Half cancels the factor of two when differentiating. The slope with respect to p is p − 1 ≈ −0.37802.",
        ],
        [
          f`\delta_2=(p-1)p(1-p)\approx-0.37802(0.23512)\approx-0.08888`,
          "The output sigmoid contributes p(1−p). With squared loss this factor stays in the chain.",
        ],
        [
          f`\partial L/\partial w_2=\delta_2 h\approx-0.05532`,
          "The second weight multiplies h. Its derivative carries that input along.",
        ],
        [
          f`\partial L/\partial h=\delta_2 w_2\approx-0.08888(0.8)=-0.07110`,
          "Follow the other input to the same multiplication. Use the original weight of 0.8.",
        ],
        [
          f`\delta_1=\delta_2 w_2 h(1-h)\approx-0.07110(0.23500)\approx-0.01671`,
          "Multiply by the hidden sigmoid slope. Since x = 1, the first weight derivative is δ₁ times 1.",
        ],
        [
          f`w_1'=0.5-0.5(-0.01671)\approx0.50835`,
          "Here a prime labels an updated value. The second 0.5 is the learning rate.",
        ],
        [
          f`w_2'=0.8-0.5(-0.05532)\approx0.82766`,
          "Update the second weight using the gradient already calculated.",
        ],
        [
          f`b_1'=0-0.5\delta_1\approx0.00835,\quad b_2'=0-0.5\delta_2\approx0.04444`,
          "Each bias adds directly to its score, so its gradient is the layer delta. Run the new network and the prediction rises to 0.63712.",
        ],
      ],
      why: [
        "Why is this different from multiplying the raw error by 0.8?",
        "The hidden unit changes the output score. That score passes through another sigmoid before it affects squared loss. Skipping its derivative would overstate the effect here. With sigmoid and binary cross-entropy, the output delta simplifies to p − y instead.",
      ],
      check: [
        "What if the input x is zero?",
        "The first weight derivative δ₁x becomes zero. The bias derivative δ₁ can still be nonzero.",
      ],
      visual: "network",
    },

    {
      skill: "nn.matrix_update",
      title: "Read the matrix update on page 99",
      text: "Start with one link from hidden unit j to output unit k. Use a sigmoid output and half squared error. Here O means the activation already computed, so O(1−O) uses that stored value directly. This is a new numerical example.",
      terms: [
        ["Δw", "Read “delta w.” The amount added to a stored weight."],
        ["α", "Alpha, the learning rate."],
        ["Eₖ", "Target minus actual output at unit k."],
        ["Hadamard product ⊙", "Multiply matching entries of equal-shaped arrays."],
        ["Outer product", "A column times a row, giving one entry for every pair of units."],
      ],
      steps: [
        [
          f`\Delta w_{kj}=\alpha E_k O_k(1-O_k)O_j`,
          "We write destination k first. Read from left to right as step size, signed error, output slope and incoming signal.",
        ],
        [
          "E_k=1-0.8=0.2,\\quad O_k(1-O_k)=0.8(0.2)=0.16",
          "Assume output 0.8 and target 1. The error and the slope are different quantities.",
        ],
        [
          "0.1(0.2)=0.02,\\quad 0.02(0.16)=0.0032",
          "Multiply by the learning rate, then the sigmoid slope.",
        ],
        [
          f`\Delta w_{kj}=0.0032(0.6)=0.00192`,
          "The hidden unit sent 0.6. The result is a change to this connection.",
        ],
        [
          "w_{\\rm new}=0.5+0.00192=0.50192",
          "We defined E as target minus output, so we add the change. This is equivalent to subtracting the gradient.",
        ],
        [
          f`\Delta W=\alpha[E\odot O\odot(1-O)]h^\mathsf{T}`,
          "For all output units at once, form a column of scaled corrections. Transpose the incoming activations h into a row.",
        ],
        [
          f`\begin{bmatrix}0.0032\\-0.01\end{bmatrix}\begin{bmatrix}0.6&0.2\end{bmatrix}=\begin{bmatrix}0.00192&0.00064\\-0.006&-0.002\end{bmatrix}`,
          "Add a second illustrative correction and a second input. Each cell is one row value times one column value. The top left reproduces our single link.",
        ],
      ],
      why: [
        "How does this connect to the book’s hidden error?",
        "Page 140 sends the raw output error through transposed output weights as a teaching approximation. Exact backpropagation for this squared loss sends the output delta, which includes the output sigmoid slope. Use the original weights throughout that backward pass.",
      ],
      check: [
        "Why is the transpose needed?",
        "Two incoming activations stored as a 2 × 1 column become a 1 × 2 row. The 2 × 1 correction column times that row yields a 2 × 2 grid.",
      ],
      pages: "96–101, 139–141",
    },
    {
      pages: "83–91",
      skill: "nn.curve",
      title: "Read a training curve",
      text: "Plot update number horizontally and cost vertically. To see exactly how a run can diverge, use a one-weight cost with its minimum at zero. A real neural network has many parameters and a more complicated surface.",
      terms: [
        ["Epoch", "One traversal of the training dataset."],
        ["Mini-batch", "A subset of examples used to estimate a gradient for one update."],
        ["Hyperparameter", "A setting you choose, such as a learning rate or batch size."],
        ["Divergence", "Updates move increasingly far from a solution."],
        ["Overfitting", "Training performance improves while generalization suffers."],
      ],
      steps: [
        [f`J(w)=w^2,\quad J'(w)=2w`, "At w = 2 the cost is 4 and the slope is 4."],
        [f`w'=w-\alpha(2w)=(1-2\alpha)w`, "Factor out w to see how the step scales it."],
        ["2-0.25(4)=1,\\quad J(1)=1", "With rate 0.25 the distance halves."],
        [
          "2-1.25(4)=-3,\\quad J(-3)=9",
          "With rate 1.25 we cross zero and land farther away. The next weight is 4.5.",
        ],
      ],
      why: [
        "Does a loss spike prove the rate is too high?",
        "Check for unusual batches, invalid inputs and large gradients. Retry the same batches with a smaller rate. Separately compare training and validation loss to detect overfitting.",
      ],
      check: [
        "What happens at rate 1?",
        "The multiplier is −1. The sign flips every time and the cost stays constant.",
      ],
      visual: "descent",
    },

    {
      skill: "nn.training",
      title: "Put the training loop into Python",
      text: "Translate the two-layer example one operation at a time. Run the code with standard Python. The initial values are fixed so you can compare every line with the visual walkthrough.",
      terms: [
        ["Inference", "Using the current parameters to predict."],
        ["Training step", "One computation of gradients followed by a parameter update."],
        [
          "Automatic differentiation",
          "Software tracks operations and applies derivative rules to compute gradients. The example does this by hand.",
        ],
      ],
      steps: [
        [
          "x=1,\\quad t=1,\\quad\\alpha=0.5",
          "Set a target and learning rate outside the loop. Create the four parameters once.",
        ],
        [
          f`h=\sigma(w_1x+b_1),\quad p=\sigma(w_2h+b_2)`,
          "Inside the loop, evaluate the hidden and output units.",
        ],
        [
          f`\delta_2=(p-t)p(1-p),\quad\delta_1=w_2\delta_2 h(1-h)`,
          "Compute both deltas before changing either weight.",
        ],
        [
          f`p_1\approx0.62198,\quad p_2\approx0.63712`,
          "Print predictions before each update. The next iteration uses both updated weights and both updated biases.",
        ],
      ],
      why: [
        "Why train on just one row?",
        "It makes the arithmetic inspectable. For a real model, train on varied examples, check validation data and reserve separate test cases. A decreasing loss on one row only shows the update helped that row.",
      ],
      check: [
        "Where would random initialization go?",
        "Replace the initial weight assignments before the loop. Keep them outside the loop so subsequent iterations preserve learning.",
      ],
      pages: "132–142",
      code: "from math import exp\n\ndef sigmoid(z):\n    return 1 / (1 + exp(-z))\n\nx, t, rate = 1, 1, 0.5\nw1, b1, w2, b2 = 0.5, 0, 0.8, 0\nfor step in range(5):\n    h = sigmoid(w1*x + b1)\n    p = sigmoid(w2*h + b2)\n    loss = (p-t)**2 / 2\n    print(step + 1, p, loss)\n    d2 = (p-t)*p*(1-p)\n    d1 = w2*d2*h*(1-h)\n    w1, b1 = w1-rate*d1*x, b1-rate*d1\n    w2, b2 = w2-rate*d2*h, b2-rate*d2",
    },
  ],
};
