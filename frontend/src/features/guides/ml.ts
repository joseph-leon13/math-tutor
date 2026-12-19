import { mlSubject } from "./links";
import type { Guide } from "./types";
const f = String.raw;
export const ml: Guide = {
  subject: mlSubject,
  intro:
    "Follow one email from a row of data to a prediction. Compare trees, clustering, search and vision algorithms. Continue to Neural networks for training.",
  chapters: [
    {
      skill: "ml.dataset",
      title: "Turn a question into a dataset",
      text: "Should this email go to spam? Collect past messages with human decisions. Each message becomes one row. Each column records something you can measure before the decision. Learning from examples with known answers is supervised learning.",
      terms: [
        [
          "Observation / sample",
          "One example, here one email. A dataset is a collection of observations.",
        ],
        ["Feature (x)", "An input measurement. The plural vector x can hold several measurements."],
        [
          "Label / target (y)",
          "The answer you want to predict. Here 1 means spam and 0 means legitimate.",
        ],
        [
          "Classification vs regression",
          "Classification predicts a category. Regression predicts a numerical quantity such as delivery time.",
        ],
        [
          "Data leakage",
          "Information reaches training or evaluation that would be unavailable when making a real prediction.",
        ],
      ],
      steps: [
        [
          f`x=(4,2),\quad y=1`,
          "Count four occurrences of “free” and two links. A reviewer marked this message as spam. Leave that decision out of the inputs.",
        ],
        [
          f`X=\begin{bmatrix}4&2\\0&1\\1&0\end{bmatrix},\quad y=\begin{bmatrix}1\\0\\0\end{bmatrix}`,
          "Stack three messages. Capital X is the feature matrix with three rows and two columns. Each label lines up with one row.",
        ],
        [
          "60+20+20=100",
          "For 100 emails, use the first 60 for training, the next 20 for validation to choose settings, and the last 20 for a final test. Keep copies of the same thread together.",
        ],
      ],
      why: [
        "Why split before cleaning?",
        "A missing count and a count of zero have different meanings. If you replace missing counts with the median, learn that median from training rows alone. Reuse it on future rows.",
      ],
      check: [
        "Would the folder chosen by the reviewer be a good feature?",
        "It gives away the label. At arrival the reviewer has yet to act.",
      ],
    },
    {
      skill: "ml.linear",
      title: "A straight line and its cost",
      text: "Estimate delivery time from attachment size. Plot size on the horizontal axis and seconds on the vertical axis. A fitted line gives one predicted height for each size. The vertical gaps tell you how well the line fits.",
      terms: [
        ["Linear regression", "Fits a weighted sum plus an intercept to predict a quantity."],
        ["Coefficient / weight (w)", "A multiplier. Here it measures extra seconds per megabyte."],
        ["Intercept / bias (b)", "The predicted height at input zero."],
        ["Prediction (ŷ)", "Read “y hat.” A model’s estimate of y."],
        ["Residual", "Observed value minus predicted value."],
        [
          "Loss and cost function",
          "Loss scores an example. A cost or objective often averages losses and may add a penalty. Usage varies.",
        ],
        [
          "Mean squared error (MSE)",
          "The average of squared prediction errors. Squaring makes large misses count more.",
        ],
      ],
      steps: [
        [f`\hat y=wx+b=2x+1`, "Start with one second of fixed delay and two seconds per megabyte."],
        [
          f`\hat y(1)=2(1)+1=3,\quad \hat y(3)=2(3)+1=7`,
          "At 1 MB and 3 MB the line predicts 3 and 7 seconds.",
        ],
        [
          "4-3=1,\\quad 5-7=-2",
          "Suppose the actual times were 4 and 5. The second prediction was two seconds too high.",
        ],
        [
          f`J=\frac{1^2+(-2)^2}{2}=\frac{1+4}{2}=2.5`,
          "Square each residual, add, then divide by the two rows. Smaller cost on these rows means a closer fit.",
        ],
      ],
      why: [
        "Where did 2 and 1 come from?",
        "Those are trial values. Fitting means searching for w and b that minimize a chosen cost on the training data. For ordinary least squares we minimize the sum of squared residuals.",
      ],
      check: [
        "Keep b = 1 and try w = 1. Is that better?",
        "The predictions become 2 and 4. Residuals 2 and 1 give (4 + 1)/2 = 2.5 again. Two different lines can tie.",
      ],
    },
    {
      skill: "ml.bias",
      title: "Where does the bias come from?",
      text: "When you create a neuron, you reserve space for a multiplier w and an offset b. Your program assigns starting values. You can choose zero for b or sample it from a distribution. During prediction the neuron reads that stored number. Training can change it.",
      terms: [
        ["Parameter", "A stored number that training can adjust, such as a weight or bias."],
        [
          "Initialization",
          "Choosing the starting parameter values before learning. Different layers and libraries can choose different defaults.",
        ],
        ["Affine map", "Multiply and add an offset. In one dimension this is wx + b."],
        ["Pre-activation (z)", "The score before the activation function acts on it."],
        ["Decision boundary", "Inputs where the chosen classification rule changes its answer."],
      ],
      steps: [
        [
          "w=0.5,\\quad b=-1",
          "Set these two numbers once when constructing the model. We chose them to make the arithmetic visible.",
        ],
        ["z=wx+b=0.5(4)-1=2-1=1", "The message supplies x = 4. The model supplies w and b."],
        [
          "0=0.5x-1\\quad\\Rightarrow\\quad 1=0.5x\\quad\\Rightarrow\\quad x=2",
          "Find the input where the score crosses zero. Add one to both sides and divide by 0.5. A sigmoid will turn this score into 50%.",
        ],
        [
          "wx+b=wx+b\\cdot 1",
          "You can draw a constant input of 1 with a weight b. It explains why the bias has an effect even when x is zero. Software can simply add b.",
        ],
      ],
      why: [
        "Why randomize weights if biases can start at zero?",
        "Identical hidden units with identical incoming and outgoing weights can receive identical updates. Distinct random weights break that symmetry. Zero bias still lets those units respond differently to the same input.",
      ],
      check: [
        "If x = 0 and b = −1, what score do you get?",
        "Any weight times zero gives zero. Add −1 to get z = −1. A zero input still allows a learned baseline.",
      ],
      visual: "bias",
    },
    {
      skill: "ml.logistic",
      title: "Logistic regression and the sigmoid",
      text: "Return to the spam message. The score z = 1 can be any real number as the inputs change. To estimate the probability of spam, logistic regression passes the score through an S-shaped function.",
      terms: [
        [
          "Logit / log-odds",
          "For probability p, the logit is ln(p/(1−p)). In logistic regression it is the raw score z.",
        ],
        [
          "Sigmoid σ",
          "Say “sigma.” Here the logistic function converts a real score to a number between zero and one.",
        ],
        ["Euler’s number e", "A constant about 2.71828, the base of natural logarithms."],
        ["Threshold", "A cutoff used to turn a probability into a class decision."],
      ],
      steps: [
        [
          f`p=\sigma(z)=\frac{1}{1+e^{-z}}`,
          "Read the denominator first. Negate the score, raise e to that power, then add one.",
        ],
        [
          f`e^{-1}=\frac{1}{e^1}\approx\frac{1}{2.71828}\approx0.36788`,
          "A negative exponent takes the reciprocal. That is where 0.37 comes from.",
        ],
        [
          f`p=\frac{1}{1+0.36788}=\frac{1}{1.36788}\approx0.73106`,
          "The model estimates a 73.1% chance of spam. That estimate needs checking against real outcomes.",
        ],
        [
          f`\frac{p}{1-p}\approx\frac{0.73106}{0.26894}\approx2.718`,
          "The odds are about 2.718 to one. Taking their natural log gives back the score of 1.",
        ],
      ],
      why: [
        "Why call this regression?",
        "The model fits a linear expression for the log-odds. You can use the probability directly or apply a threshold for classification.",
      ],
      check: ["What probability comes from z = 0?", "e⁰ = 1, so 1/(1 + 1) = 0.5."],
    },
    {
      skill: "ml.log_loss",
      title: "Log loss and the size of a mistake",
      text: "Suppose the reviewer confirms spam. Two models both flagged the email, one at 51% and one at 99%. A yes/no score treats them equally. Log loss measures how much probability each model assigned to the observed outcome.",
      terms: [
        [
          "Natural logarithm (ln)",
          "Read “natural log.” ln(q) asks which exponent makes e raised to that power equal q.",
        ],
        [
          "Binary cross-entropy (BCE)",
          "Log loss for two possible labels. It uses the probability assigned to the true class.",
        ],
        [
          "Likelihood",
          "The probability of the observed labels under a proposed model, viewed as a function of its parameters.",
        ],
      ],
      steps: [
        [
          "y=1:\\quad L=-\\ln(p)=-\\ln(0.73106)\\approx0.31326",
          "For spam use p. Because e raised to roughly −0.31326 gives 0.73106, its log is negative. The leading minus makes the penalty positive.",
        ],
        [
          "y=0:\\quad L=-\\ln(1-p)\\approx-\\ln(0.26894)\\approx1.31326",
          "If the same message were legitimate, use the remaining probability.",
        ],
        [
          f`L=-[y\ln p+(1-y)\ln(1-p)]`,
          "This combines both cases. Substituting y = 1 multiplies the second term by zero. Substituting y = 0 switches off the first.",
        ],
        [
          "-\\ln(0.01)\\approx4.605,\\quad -\\ln(0.99)\\approx0.010",
          "Assigning only 1% probability to what happened incurs a much larger penalty. Loss is measured here in natural log units.",
        ],
      ],
      why: [
        "Why a logarithm?",
        "For independent examples, likelihoods multiply. Taking logs turns products into sums. Maximizing that sum gives the same fit as minimizing its negative.",
      ],
      check: [
        "What does a loss of 0.313 mean in percent?",
        "Loss itself is a penalty. Undo the minus and log with exp(−0.313) ≈ 0.731 to recover about 73.1% assigned to the observed class.",
      ],
    },
    {
      skill: "ml.training",
      title: "Trace one training step by hand",
      text: "For our spam message, ask how the loss changes as we turn up one parameter. Follow the dependencies from the loss through the probability and score to the weight. This is the chain rule.",
      terms: [
        [
          "Partial derivative ∂L/∂w",
          "Read “partial L with respect to w.” The local rate of change of loss when only w varies.",
        ],
        [
          "Gradient ∇L",
          "Read “gradient of L.” The vector of all the partial derivatives in parameter order.",
        ],
        ["Learning rate α", "Say “alpha.” The chosen multiplier on the gradient in this update."],
        ["Gradient descent", "Subtract a scaled gradient from the current parameters."],
      ],
      steps: [
        [
          f`\frac{dL}{dp}=-\frac1p,\quad\frac{dp}{dz}=p(1-p)`,
          "For y = 1, differentiate −ln p. The sigmoid derivative follows from differentiating (1 + e⁻ᶻ)⁻¹. The two negative signs cancel, leaving e⁻ᶻ/(1 + e⁻ᶻ)².",
        ],
        [
          f`\frac{dL}{dz}=-\frac1p\,p(1-p)=-(1-p)=p-1`,
          "Multiply the two rates. The p factors cancel. For y = 0 the product is p(1−p)/(1−p) = p. Both cases equal p − y.",
        ],
        [
          f`\frac{\partial z}{\partial w}=x,\quad\frac{\partial z}{\partial b}=1`,
          "From z = wx + b, changing w by one adds x to the score. Changing b by one adds one.",
        ],
        [
          f`\frac{\partial L}{\partial w}=(p-y)x\approx(-0.26894)4=-1.07576`,
          "The negative sign means a small increase in w decreases loss here.",
        ],
        [
          f`w_{\rm new}=0.5-0.1(-1.07576)\approx0.60758`,
          "Subtract the scaled slope. Subtracting a negative number increases the weight.",
        ],
        [
          f`b_{\rm new}=-1-0.1(-0.26894)\approx-0.97311`,
          "Use the same original p to change the stored bias. That is where its next value comes from.",
        ],
      ],
      why: [
        "Does a steep log loss always make a huge update?",
        "The derivative with respect to p can be huge. Multiplication by the sigmoid slope gives p − y, bounded in magnitude by one. Feature size and learning rate still affect the final step.",
      ],
      check: [
        "How does the same email score now?",
        "4 × 0.60758 − 0.97311 ≈ 1.45721. The sigmoid gives about 0.811. We still need held-out examples to test generalization.",
      ],
      code: "from math import exp, log\nx, y, w, b = 4, 1, 0.5, -1\nfor step in range(5):\n    p = 1 / (1 + exp(-(w*x + b)))\n    loss = -log(p if y else 1-p)\n    print(step, w, b, p, loss)\n    dw, db = (p-y)*x, p-y\n    w, b = w-0.1*dw, b-0.1*db",
    },

    {
      skill: "ml.tree",
      title: "Learn a decision tree",
      text: "Use four emails with counts 0, 1, 3, 4 and labels 0, 0, 1, 1. A decision tree chooses questions that split a mixed group into purer groups. Try moving the dividing line.",
      terms: [
        ["Root", "First question in the tree."],
        ["Split / branch", "A condition and one of the routes determined by its answer."],
        ["Leaf", "A terminal group that supplies a prediction."],
        [
          "Gini impurity",
          "One minus the sum of squared class fractions. Zero means every row in the node has the same class.",
        ],
      ],
      steps: [
        [
          "G=1-(2/4)^2-(2/4)^2=0.5",
          "Half of the four emails are spam. The other half are legitimate.",
        ],
        ["x\\le2:\\quad G_L=1-1^2-0^2=0", "Both emails on the left are legitimate."],
        ["x>2:\\quad G_R=1-0^2-1^2=0", "Both on the right are spam."],
        [
          "0.5-[(2/4)0+(2/4)0]=0.5",
          "Subtract the size-weighted impurity of the children from the parent. Larger reduction is better.",
        ],
      ],
      why: [
        "What shape does this make on a chart?",
        "With word count on the horizontal axis and links on the vertical, a count question draws a vertical line. A links question draws a horizontal one. Repeated questions carve rectangles.",
      ],
      check: [
        "What about a count of 200?",
        "It lands in the same right leaf as 4. A constant leaf cannot extend a rising trend beyond its last split.",
      ],
      visual: "tree",
    },
    {
      skill: "ml.ensemble",
      title: "Random forests and gradient boosting",
      text: "A single deep tree can change dramatically if a few examples change. A forest averages many randomized trees. Boosting builds a sequence of corrections. Compare them on a delivery-time prediction.",
      terms: [
        ["Ensemble", "A predictor built from multiple models."],
        [
          "Bootstrap sample",
          "Draw training rows with replacement so some repeat and others are absent.",
        ],
        [
          "Random forest",
          "Trees trained with randomness in examples and candidate features. Combine their predictions.",
        ],
        [
          "Gradient boosting",
          "Add models that fit the negative gradient of the current loss. For half squared error these targets are residuals.",
        ],
      ],
      steps: [
        [
          f`\hat y_{\rm forest}=(4+6+5)/3=5`,
          "Three regression trees predict 4, 6 and 5 seconds. Average their outputs.",
        ],
        [
          "r=y-\\hat y=7-5=2",
          "In a separate boosted model start at 5. A training time of 7 leaves a residual of 2.",
        ],
        [
          "5+0.3(2)=5.6",
          "Suppose a small tree predicts a correction of 2 here. A learning rate of 0.3 applies only 0.6.",
        ],
        ["7-5.6=1.4", "The next tree trains on the updated residuals across all rows."],
      ],
      why: [
        "Which one should I try?",
        "Compare both on the same validation rows. Forests let you fit trees independently. Boosting can refine small errors, but excessive rounds can fit noise.",
      ],
      check: [
        "If the next tree predicts 1.4, what changes?",
        "Add 0.3 × 1.4 = 0.42 to 5.6 to get 6.02.",
      ],
    },
    {
      skill: "ml.clustering",
      title: "Clustering by distance and density",
      text: "Group unlabeled requests by a measurement. K-means finds representative centers. Density-based methods look for groups of closely connected observations and can leave isolated observations unassigned.",
      terms: [
        ["Unsupervised learning", "Find patterns without supplied target labels."],
        ["Centroid", "Coordinate-wise mean of the members of a group."],
        [
          "K-means",
          "Alternate assigning points to the nearest center and recomputing means to reduce within-group squared distances.",
        ],
        [
          "HDBSCAN",
          "Hierarchical density-based spatial clustering of applications with noise. Builds a hierarchy across density levels and extracts stable clusters.",
        ],
      ],
      steps: [
        [
          "X=\\{1,2,8,9,20\\},\\quad k=2",
          "Choose two starting centers at 1 and 9. Here the feature is request length.",
        ],
        [
          "|8-1|=7,\\quad |8-9|=1",
          "Assign 8 to the second center because its distance is smaller.",
        ],
        [
          "(1+2)/2=1.5,\\quad (8+9+20)/3\\approx12.33",
          "Recompute centers. The isolated 20 pulled the second mean upward.",
        ],
        [
          "(1.5+12.33)/2\\approx6.92",
          "The new midpoint still separates the same groups. Assignments have stabilized.",
        ],
      ],
      why: [
        "Why would groups look strange?",
        "Check whether one feature dominates distances by its units. K-means must assign every outlier. Density methods can flag noise, but results depend on neighborhood and minimum cluster sizes.",
      ],
      check: [
        "Remove 20. Where is the right centroid now?",
        "(8 + 9)/2 = 8.5. A single outlier moved the original center by nearly four units.",
      ],
      visual: "clusters",
    },
    {
      skill: "ml.embeddings",
      title: "Embeddings and nearest-neighbor search",
      text: "A retrieval system maps a query and documents into lists of numbers. Compare directions when the embedding model uses cosine similarity. Test against labeled relevant examples before deciding a cutoff.",
      terms: [
        ["Embedding", "A learned numerical representation of an item."],
        ["L2 norm", "Euclidean length. Square each coordinate, sum, then take the square root."],
        [
          "Cosine similarity",
          "Dot product divided by the product of lengths for two nonzero vectors.",
        ],
        [
          "HNSW",
          "Hierarchical navigable small world graph. Search sparse upper layers for a starting neighborhood, then explore candidates in denser layers.",
        ],
        ["Recall at k", "Fraction of the relevant items retrieved among the first k results."],
      ],
      steps: [
        [
          f`q=(1,0),\quad a=(3,4),\quad b=(1,0)`,
          "Suppose b is a perfect directional match. Document a has a larger length.",
        ],
        [f`q\cdot a=1(3)+0(4)=3,\quad q\cdot b=1`, "Raw dot product ranks a first."],
        [
          f`\|a\|=\sqrt{3^2+4^2}=5,\quad \cos(q,a)=3/(1\cdot5)=0.6`,
          "Divide by both lengths. The cosine with b is 1, so now b wins.",
        ],
        [
          "3/4=0.75",
          "If four documents are relevant and three appear in your first five, recall at five is 75%.",
        ],
      ],
      why: [
        "Why do unrelated documents all score near 0.7?",
        "Vectors may concentrate in similar directions. Compare known matches and nonmatches. Check normalization and metric choice, then compare approximate retrieval with an exhaustive search to isolate index errors.",
      ],
      check: [
        "Does doubling a change its cosine?",
        "No. Both the dot product and its length double, so the factors cancel.",
      ],
      visual: "vectors",
    },
    {
      skill: "ml.evaluation",
      title: "Evaluate a classifier",
      text: "Each email has a predicted probability p and a reviewed label y. Flag it if p reaches the threshold. Count outcomes before choosing a metric. A system that lets every email through can look accurate when spam is rare.",
      terms: [
        [
          "Confusion matrix",
          "Counts of predicted versus true classes. TP and TN are correct alarms and correct dismissals. FP and FN are false alarms and misses.",
        ],
        ["Precision", "Among flags, the fraction that really are spam."],
        ["Recall / sensitivity", "Among spam messages, the fraction caught."],
        ["F1 score", "Harmonic mean of precision and recall."],
        [
          "ROC AUC",
          "Area under the receiver operating characteristic curve. Probability a random positive outranks a random negative, counting ties as half.",
        ],
        [
          "Calibration",
          "Predictions near 80% should be correct about 80% of the time for the predicted event.",
        ],
      ],
      steps: [
        [
          "TP=3,\\quad FP=1,\\quad FN=1,\\quad TN=3",
          "At a threshold of 0.5 in the example below, four emails are flagged. Three really are spam.",
        ],
        [f`\text{Precision}=\frac{TP}{TP+FP}=\frac34`, "The denominator counts flags."],
        [f`\text{Recall}=\frac{TP}{TP+FN}=\frac34`, "This denominator counts true spam."],
        [f`F_1=\frac{2TP}{2TP+FP+FN}=\frac{6}{8}=0.75`, "This form uses counts directly."],
      ],
      why: [
        "Will raising the cutoff improve precision?",
        "It removes some flags. Precision improves only if the discarded ones were disproportionately false. Try 0.8. Choose a cutoff on validation data and check it once on separate test data.",
      ],
      check: [
        "At 0.8 how many real spam messages are missed?",
        "The positives at 0.7, 0.6 and 0.3 fall below the threshold. Three are missed.",
      ],
      visual: "threshold",
    },
    {
      skill: "ml.convolution",
      title: "Convolutions on handwriting",
      text: "Imagine grayscale ink as a grid, with 1 for dark ink and 0 for white space. A convolutional neural network (CNN) can learn a small grid of weights that responds to an edge anywhere on the page.",
      terms: [
        ["Kernel / filter", "A small array of weights reused at each position."],
        ["Stride", "Distance the window moves each step."],
        ["Feature map", "The grid of responses made by one filter."],
        ["Receptive field", "The input region capable of affecting a particular output."],
      ],
      steps: [
        [
          f`X=\begin{bmatrix}0&1&1\\0&1&1\end{bmatrix},\quad K=\begin{bmatrix}-1&1\\-1&1\end{bmatrix}`,
          "Place the filter over the first two columns. Use the common neural-network convention of matching entries without flipping the filter.",
        ],
        ["(-1)0+1(1)+(-1)0+1(1)=2", "Each row changes from white to ink. Both contribute one."],
        [
          "(-1)1+1(1)+(-1)1+1(1)=0",
          "Slide right by one. Both columns are ink, so each difference vanishes.",
        ],
        [f`[2,0]`, "These two responses form the output map with no padding and zero bias."],
      ],
      why: [
        "Who chose the edge detector?",
        "We picked this one by hand. During training the same weight participates at many positions, so backpropagation sums its gradient contributions from those positions.",
      ],
      check: [
        "What if both columns are white?",
        "Every product is zero. The filter responds to a change across columns.",
      ],
    },
    {
      skill: "ml.attention",
      title: "Transformers and self-attention",
      text: "A transformer represents tokens as vectors with position information. In one attention head a token compares its query with allowed keys, then mixes the corresponding values. Work through one query with two visible tokens.",
      terms: [
        ["Token", "One unit from a tokenizer, possibly part of a word."],
        [
          "Query, key and value (Q, K, V)",
          "Learned projections. A query scores keys, and the scores determine the mixture of values.",
        ],
        [
          "Softmax",
          "Exponentiate each score and divide by their sum to make positive weights totaling one.",
        ],
        [
          "Causal mask",
          "Prevents a token from using later positions when predicting the next token.",
        ],
        ["KV cache", "Stored keys and values from earlier positions reused during decoding."],
      ],
      steps: [
        [
          f`q=1,\quad k_1=0,\quad k_2=1`,
          "Use one coordinate per key so the usual divisor √dₖ is √1 = 1. Scaling helps control score size as dimension grows.",
        ],
        ["qk_1=0,\\quad qk_2=1", "Dot products in one dimension are ordinary multiplication."],
        [
          f`a_1=\frac{e^0}{e^0+e^1}\approx0.269,\quad a_2=1-a_1\approx0.731`,
          "Softmax converts both scores into relative weights.",
        ],
        [
          "0.269(2)+0.731(6)=0.538+4.386=4.924",
          "Mix the values 2 and 6. This is one head’s output for the query.",
        ],
      ],
      why: [
        "Is this already the next word?",
        "No. A transformer combines heads and uses further transformations, including feed-forward layers and residual connections. A language model converts its final representation into vocabulary scores.",
      ],
      check: [
        "What if both scores equal 1?",
        "Both numerators are e and the denominator is 2e. Each weight is ½ so the mixture is 4.",
      ],
    },
  ],
};
