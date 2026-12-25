import type { Guide } from "./types";

export const math: Guide[] = [
  {
    subject: "Algebra",
    intro:
      "Start with what a symbol stands for. Then learn to read an expression, undo a calculation and check whether an answer really belongs to the original problem. These same moves appear when you solve for a model weight or trace a prediction through several layers.",
    chapters: [
      {
        title: "Reading a formula as a sequence of actions",
        text: "A variable is a name for a number that can change. Suppose a delivery costs 4 dollars plus 3 dollars per kilometre. Call the distance x. Writing 3x means multiply x by 3, and C(x) names the resulting cost after the flat fee is included. You can test your reading by choosing a distance and keeping the units attached.",
        terms: [
          ["Variable", "A symbol for a quantity whose value can vary."],
          [
            "Coefficient",
            "The number multiplying a variable or expression. In 3x the coefficient is 3.",
          ],
          ["C(x)", "Read “C of x.” The output of function C at input x."],
          ["Slope", "Change in output divided by change in input along a straight line."],
          ["Intercept", "The vertical intercept is the output at input zero."],
        ],
        steps: [
          [
            String.raw`C(x)=4+3x`,
            "Read from the operations. First calculate the distance charge, then add the fixed fee.",
          ],
          [
            String.raw`C(2)=4+3\cdot 2=4+6=10`,
            "Replace every occurrence of x by 2. A two-kilometre trip costs 10 dollars.",
          ],
          [
            String.raw`C(0)=4+3\cdot0=4`,
            "The cost at zero distance is the starting height of the graph, called the intercept.",
          ],
          [
            String.raw`C(3)-C(2)=13-10=3`,
            "One extra kilometre adds 3 dollars. This change per kilometre is the slope.",
          ],
        ],
        why: [
          "Why do parentheses appear after C?",
          "C is the name of the rule. C(2) asks for the output of that rule when its input is 2. Parentheses can also group arithmetic. In 3(2 + 1), the number 3 in front means multiplication.",
        ],
        check: [
          "A second company charges 7 dollars plus 2 dollars per kilometre. At 4 km which company costs less?",
          "The first charges 4 + 3 × 4 = 16 dollars. The second charges 7 + 2 × 4 = 15 dollars. The second is cheaper by one dollar.",
        ],
      },
      {
        title: "Signs, powers and parentheses",
        text: "An exponent tells you how many copies of the base to multiply. Parentheses decide exactly what belongs to that base. When inserting a negative value into a formula, putting the value in parentheses keeps its sign attached.",
        terms: [
          ["Base", "The whole expression being raised to a power."],
          [
            "Exponent",
            "The raised number in a power. A positive whole exponent counts repeated factors.",
          ],
          ["Distributive law", "Multiplication spreads over addition, so a(b + c) = ab + ac."],
          [
            "Like terms",
            "Terms with identical variable factors and exponents whose coefficients can be combined.",
          ],
        ],
        steps: [
          [
            String.raw`(-3)^2=(-3)(-3)=9`,
            "Both factors include the negative sign. Multiplying two negatives gives a positive.",
          ],
          [
            String.raw`-3^2=-(3\cdot3)=-9`,
            "Here the minus sign sits outside the square. Square 3 first, then take the opposite.",
          ],
          [
            String.raw`2(x-3)=2x-6`,
            "Distribute the outside factor to both terms. The second term is negative three, so its product is negative six.",
          ],
          [String.raw`(x+2)^2=(x+2)(x+2)`, "Squaring a sum makes two copies of the entire sum."],
          [
            String.raw`=x^2+2x+2x+4=x^2+4x+4`,
            "Multiply each term of the first copy by both terms of the second. The two cross products combine.",
          ],
        ],
        why: [
          "Can I square the two terms separately?",
          "Try x = 1. The square of 1 + 2 is 9. Squaring separately gives 1 + 4 = 5. The missing 4 comes from the two rectangles of area 1 × 2 that join the two smaller squares.",
        ],
        check: [
          "Expand (x − 3)², then check your expansion at x = −1.",
          "Multiplying (x − 3)(x − 3) gives x² − 3x − 3x + 9 = x² − 6x + 9. At −1 this is 1 + 6 + 9 = 16. The original gives (−4)² = 16.",
        ],
      },
      {
        title: "Solving an equation while keeping the balance",
        skill: "algebra.linear",
        text: "An equation claims that two quantities are equal. Solving it means finding every value that makes the claim true. A reliable move works in both directions, so you can trace your way back without gaining or losing possibilities.",
        terms: [
          [
            "Equation",
            "A claim that the expressions on opposite sides of the equals sign have the same value.",
          ],
          ["Solution set", "All allowed inputs that make an equation true."],
          ["Equivalent equations", "Equations with the same solution set on the stated domain."],
          ["Isolate", "Rewrite an equation to leave the unknown alone on one side."],
        ],
        steps: [
          [
            String.raw`2x+2=6`,
            "Two equal bags and two loose marbles contain six marbles altogether. Let x count the marbles in one bag.",
          ],
          [
            String.raw`2x+2-2=6-2`,
            "Remove two marbles from each side. Both totals decrease by the same amount.",
          ],
          [
            String.raw`2x=4`,
            "On the left, the added two and subtracted two cancel. Four marbles remain in the two bags.",
          ],
          [
            String.raw`\frac{2x}{2}=\frac{4}{2}\quad\Rightarrow\quad x=2`,
            "Divide both sides by the same nonzero number to isolate one bag.",
          ],
          [
            String.raw`2\cdot 2+2=6`,
            "Put the candidate back into the starting equation to verify it.",
          ],
        ],
        why: [
          "What if x appears on both sides?",
          "Subtract the same x term from both sides. For 5x + 1 = 2x + 10, subtract 2x to obtain 3x + 1 = 10. Subtract 1 and divide by 3 to obtain x = 3. Each original side now evaluates to 16.",
        ],
        check: [
          "Solve 4(x − 1) = x + 8.",
          "Distribute to get 4x − 4 = x + 8. Subtract x to get 3x − 4 = 8. Add 4 to get 3x = 12. Divide by 3 to get x = 4. Both sides of the original give 12.",
        ],
      },
      {
        title: "Clearing fractions without losing restrictions",
        skill: "algebra.fractions",
        text: "A fraction is a division. Before multiplying through an equation, record any value that would make a denominator zero. Those inputs are excluded even if the denominator later disappears.",
        terms: [
          ["Numerator", "The quantity above a fraction bar, which is being divided."],
          ["Denominator", "The quantity below a fraction bar, which must be nonzero."],
          ["Common multiple", "A number divisible by each of a collection of integers."],
          ["Domain", "The set of inputs where an expression or function is defined."],
        ],
        steps: [
          [
            String.raw`\frac{x}{3}+\frac{x}{6}=3`,
            "The first term takes one third of x, the second one sixth. Six is a common multiple of the two denominators.",
          ],
          [
            String.raw`6\cdot\frac{x}{3}+6\cdot\frac{x}{6}=6\cdot3`,
            "Multiply every term by six, including the right side.",
          ],
          [
            String.raw`2x+x=18\quad\Rightarrow\quad3x=18\quad\Rightarrow\quad x=6`,
            "Six divided by three is two. Six divided by six is one. Combine the two multiples of x, then divide by three.",
          ],
          [String.raw`\frac63+\frac66=2+1=3`, "The answer works in the original fractions."],
        ],
        why: [
          "Why write down an excluded value if it disappears later?",
          "In (x² − 1)/(x − 1), x = 1 would divide by zero. Factoring the numerator as (x − 1)(x + 1) lets you cancel only when x differs from 1. The simplified rule x + 1 still has a hole at the excluded input.",
        ],
        check: [
          "Solve 3/(x − 1) = 2 and state the excluded input.",
          "Exclude 1. Multiply both sides by x − 1 to obtain 3 = 2(x − 1). Divide by 2 and add 1. The answer is x = 5/2, which gives 3/(3/2) = 2.",
        ],
      },
      {
        title: "Following a function forward and backward",
        skill: "algebra.function_composition",
        text: "A function gives one output for each allowed input. Composition connects rules so that the first output becomes the next input. A small neural network uses this same sequence of operations. Working backward can branch if several inputs gave the same output.",
        terms: [
          ["Composition", "Applying a second function to the result of a first function."],
          ["f ∘ g", "Read “f composed with g.” Apply g first, then f."],
          ["Preimage", "The set of inputs mapping to a specified output or set of outputs."],
          [
            "Principal square root",
            "The nonnegative number whose square equals the given nonnegative input.",
          ],
        ],
        steps: [
          [
            String.raw`g(x)=x+1`,
            "Read this as “g of x equals x plus one.” The letter x stands for whatever number goes into g.",
          ],
          [
            String.raw`f(u)=u^2`,
            "Read this as “f of u equals u squared.” The letter u names the input to f. We use a different letter to keep the two inputs apart.",
          ],
          [
            String.raw`f(g(2))`,
            "Read this as “f of g of two.” The parentheses after a function name enclose its input. The whole expression g(2) is the input to f.",
          ],
          [String.raw`x=2`, "Start with the innermost parentheses. The number inside g is 2."],
          [String.raw`g(2)=2+1`, "Replace x with 2 on both sides of the rule for g."],
          [String.raw`g(2)=3`, "Add one to two. This finishes the inner calculation."],
          [
            String.raw`f(g(2))=f(3)`,
            "Replace just g(2) with its value, 3. The outer function still has a job to do.",
          ],
          [
            String.raw`u=3`,
            "The output of g is now the input to f. That is why u takes the value 3 even though x was 2.",
          ],
          [String.raw`f(3)=3^2`, "Replace u with 3 in the rule for f."],
          [String.raw`3^2=3\times3`, "The little 2 tells us to use two copies of 3 as factors."],
          [String.raw`3\times3=9`, "Three groups of three make nine."],
          [String.raw`f(g(2))=9`, "We started with 2, added one, then squared the result."],
          [
            String.raw`f(g(x))=f(x+1)`,
            "Now leave the starting number open. Whatever x is, g passes x + 1 to f.",
          ],
          [
            String.raw`f(x+1)=(x+1)^2`,
            "Here u is the whole sum x + 1. The parentheses on the right tell us the square applies to both terms together.",
          ],
          [
            String.raw`(x+1)^2=(x+1)(x+1)`,
            "Squaring a sum means multiplying the entire sum by another copy of itself.",
          ],
          [
            String.raw`(x+1)^2=9`,
            "Work backward. Which starting numbers give 9? Together they form the preimage, also called the inverse image, of 9.",
          ],
          [
            String.raw`3^2=9,\qquad (-3)^2=9`,
            "Both signs work because multiplying two negative numbers gives a positive number.",
          ],
          [
            String.raw`x+1=3\quad\text{or}\quad x+1=-3`,
            "The number we squared was x + 1. It could have been either 3 or −3.",
          ],
          [String.raw`x=3-1=2`, "Undo the addition of one in the first case."],
          [String.raw`x=-3-1=-4`, "Subtract one in the second case too. Both 2 and −4 lead to 9."],
        ],
        why: [
          "Is the square root of 9 also negative three?",
          "The square-root symbol selects the nonnegative root, so √9 is 3. The equation u² = 9 asks for all numbers whose square is 9 and has two answers. In general √(u²) is the absolute value of u.",
        ],
        check: [
          "Does swapping the order change the output at x = 2?",
          "Yes. Squaring first gives f(2) = 4, then adding one gives g(f(2)) = 5. Adding first gave f(g(2)) = 9.",
        ],
      },
      {
        title: "Factoring a quadratic to expose every root",
        skill: "algebra.quadratic",
        text: "A root is an input that gives output zero. The graph meets the horizontal axis there. Factoring rewrites a sum as a product, which lets you ask when either factor vanishes.",
        terms: [
          ["Quadratic", "A polynomial of degree two, of the form ax² + bx + c with a nonzero."],
          ["Root", "An input where the function takes value zero."],
          ["Factorization", "Writing an expression as a product of simpler expressions."],
          [
            "Zero-product property",
            "A product of real numbers is zero exactly when some factor is zero.",
          ],
        ],
        steps: [
          [String.raw`x^2-5x+6=0`, "The highest power is two, so this is a quadratic equation."],
          [
            String.raw`(x-a)(x-b)=x^2-(a+b)x+ab`,
            "Multiply out the proposed factors. Compare the middle term and the constant with the equation.",
          ],
          [
            String.raw`a+b=5,\qquad ab=6`,
            "The positive factor pairs of six are 1 and 6, or 2 and 3. Only 2 and 3 add to five.",
          ],
          [
            String.raw`(x-2)(x-3)=0`,
            "A product of real numbers equals zero exactly when at least one factor is zero.",
          ],
          [
            String.raw`x-2=0\ \text{or}\ x-3=0\quad\Rightarrow\quad x=2,\ x=3`,
            "Solve each small equation. Substituting either number makes one factor vanish.",
          ],
        ],
        why: [
          "Why can dividing by x be risky?",
          "In x² = 3x, dividing by x assumes x is nonzero. Instead subtract 3x and factor to get x(x − 3) = 0. This keeps both roots, 0 and 3.",
        ],
        check: [
          "Solve x² + x − 6 = 0.",
          "Find two numbers that add to 1 and multiply to −6. They are 3 and −2. Thus (x + 3)(x − 2) = 0 and the roots are −3 and 2.",
        ],
      },
      {
        title: "Exponents, reciprocals and logarithms",
        text: "Exponentials answer how much you have after repeated multiplication. Logarithms ask how many multiplications produced a given amount. This inverse relationship lets you solve growth equations and turn long products of probabilities into sums.",
        terms: [
          [
            "Exponential function",
            "A function such as 2ˣ with a positive constant base and a variable exponent.",
          ],
          ["Reciprocal", "The multiplicative inverse 1/a of a nonzero number a."],
          [
            "Logarithm",
            "The exponent needed to raise a given positive base other than one to a specified positive value.",
          ],
          ["ln x", "Read “natural log of x.” The exponent t that makes eᵗ = x."],
        ],
        steps: [
          [
            String.raw`2^3=2\cdot2\cdot2=8\quad\Longleftrightarrow\quad\log_2(8)=3`,
            "The little 2 names the base. The output of the logarithm is the exponent you need.",
          ],
          [
            String.raw`2^3\cdot2^2=2^{3+2}=32`,
            "Joining three copies of 2 and two more copies gives five copies.",
          ],
          [
            String.raw`2^0=1,\qquad 2^{-2}=\frac1{2^2}=\frac14`,
            "Moving down one exponent divides by the base. Continue past exponent zero to obtain reciprocals.",
          ],
          [
            String.raw`e\approx2.71828,\qquad \ln(e^t)=t`,
            "The natural logarithm uses the special base e. Its exponential has a convenient rate of change in calculus.",
          ],
          [
            String.raw`\ln(ab)=\ln a+\ln b\qquad(a,b>0)`,
            "Write a and b as powers of e. Multiplication adds the exponents, which the logarithm recovers.",
          ],
        ],
        why: [
          "Why must the input of a real logarithm be positive?",
          "A positive base raised to a real power is always positive. As the exponent becomes very negative, the output approaches zero without reaching it. There is no real exponent that produces zero or a negative result.",
        ],
        check: [
          "Solve 3e²ˣ = 12 exactly.",
          "Divide by 3 to get e²ˣ = 4. Take natural logs on both sides to get 2x = ln 4. Divide by 2 to get x = (ln 4)/2 = ln 2. Substitution gives 3 × 2² = 12.",
        ],
      },
    ],
  },
  {
    subject: "Calculus 1",
    intro:
      "A speedometer reports a rate at an instant. Calculus makes sense of such a rate by studying averages over shrinking intervals. We will build the derivative from two points, see where each differentiation rule comes from, then use those rules to adjust a prediction.",
    chapters: [
      {
        title: "From two points to a rate of change",
        text: "Imagine a cart whose distance from its start after t seconds is t² metres. Comparing the readings at two times gives an average speed. The same calculation gives the slope of the line joining two points on any graph. Use x as the starting input and h as a chosen step from it.",
        terms: [
          [
            "Δ",
            "Uppercase Greek delta. In Δx it means a change, computed as the ending value minus the starting value.",
          ],
          [
            "h",
            "A signed increment in the input. Positive h steps right and negative h steps left.",
          ],
          ["Secant line", "A straight line through two distinct points on a curve."],
          ["Difference quotient", "The quotient Δy/Δx of output change by nonzero input change."],
        ],
        steps: [
          [
            String.raw`f(x)=x^2,\qquad x=3,\qquad h=1`,
            "We start at second 3 and look one second ahead. The ending time is x + h = 4.",
          ],
          [
            String.raw`\Delta x=(x+h)-x=(3+1)-3=1`,
            "Subtract the earlier input from the later one. In general Δx equals h.",
          ],
          [
            String.raw`\Delta y=f(4)-f(3)=16-9=7`,
            "The cart travelled seven metres during that second.",
          ],
          [
            String.raw`\frac{\Delta y}{\Delta x}=\frac{7}{1}=7`,
            "The secant slope is seven metres per second. It averages the motion from second 3 to second 4.",
          ],
          [
            String.raw`h=0.1,\quad\frac{3.1^2-3^2}{0.1}=\frac{9.61-9}{0.1}=6.1`,
            "Looking only a tenth of a second ahead yields a different average. We are narrowing in on the rate at second 3.",
          ],
        ],
        why: [
          "Can h be negative, and why would I want that?",
          "Yes. A negative step samples the curve to the left. For h = −0.1, the output change is 2.9² − 3² = −0.59. Dividing by −0.1 gives 5.9. Both sides suggest a slope near 6.",
        ],
        check: [
          "At x = 2 with h = 0.5, what is the average rate for x²?",
          "The new input is 2.5. The output changes from 4 to 6.25. Divide the change of 2.25 by 0.5 to get 4.5.",
        ],
      },
      {
        title: "What a limit promises",
        text: "To ask what happens as h approaches zero, examine values with h very close to zero on either side. The limit exists when the outputs can be forced as close to one number as we want by making the nonzero step sufficiently small. A table can suggest the answer. An algebraic bound can establish it.",
        terms: [
          ["Limit", "The value approached by outputs as the input approaches a chosen point."],
          ["h → 0", "Read “h tends to zero.” Consider arbitrarily small nonzero steps."],
          ["ε", "Lowercase epsilon. A chosen positive tolerance for output error."],
          ["δ", "Lowercase delta. A positive bound on how close the input must be to the target."],
          ["Two-sided limit", "A limit shared by approaches from both sides of a point."],
        ],
        steps: [
          [
            String.raw`g(h)=6+h`,
            "This simple function makes it easy to measure exactly how close the output is to six.",
          ],
          [
            String.raw`g(-0.01)=5.99,\qquad g(0.01)=6.01`,
            "Both outputs miss six by one hundredth, on opposite sides.",
          ],
          [
            String.raw`|g(h)-6|=|(6+h)-6|=|h|`,
            "Absolute value measures distance regardless of sign. Here output error exactly equals the size of the input step.",
          ],
          [
            String.raw`0<|h|<0.001\ \Longrightarrow\ |g(h)-6|<0.001`,
            "If you demand an error below a thousandth, any nonzero step smaller than a thousandth works.",
          ],
          [
            String.raw`\delta=\varepsilon\quad\Rightarrow\quad\lim_{h\to0}(6+h)=6`,
            "This works for every positive tolerance ε by taking the input bound δ equal to ε. That proves the limit.",
          ],
        ],
        why: [
          "Does the function need a value at zero?",
          "No. A limit asks about nearby inputs. The ratio h/h equals 1 for every nonzero h, so its limit is 1 even though division by zero leaves a hole at h = 0. This distinction makes the derivative possible.",
        ],
        check: [
          "What happens to the limit of 6 + h if you redefine just its value at h = 0 to be 100?",
          "The limit stays 6. Every nearby nonzero input gives the same result as before. The modified function is discontinuous at zero because the assigned value differs from its limit.",
        ],
      },
      {
        title: "Why the derivative of x² is 2x",
        skill: "calc1.derivative_rules",
        visual: "secant",
        text: "Keep the starting input x fixed and let the second point move. The line between the points has a slope we can calculate for every nonzero h. If those slopes approach a single finite number, that number is the derivative at x. Follow the square, subtraction and division one operation at a time.",
        terms: [
          [
            "Derivative",
            "The limit of the difference quotient as the input step approaches zero, when the finite limit exists.",
          ],
          ["f′(x)", "Read “f prime of x.” The derivative of f evaluated at x."],
          ["dy/dx", "Read “dee y by dee x.” The rate of change of y with respect to x."],
          ["Tangent line", "The line through a point with slope given by the derivative there."],
          [
            "d/dx",
            "Read “differentiate with respect to x.” An operation applied to an expression.",
          ],
        ],
        steps: [
          [
            String.raw`f(x)=x^2,\qquad P=(x,x^2)`,
            "Pick any starting input x. Squaring it gives the vertical coordinate of the first point P.",
          ],
          [
            String.raw`Q=(x+h,f(x+h))=(x+h,(x+h)^2)`,
            "The new input is x + h. Replace every x in the rule with that whole expression.",
          ],
          [
            String.raw`\Delta x=(x+h)-x=h`,
            "Subtract the two horizontal coordinates. The copies of x cancel.",
          ],
          [
            String.raw`\Delta y=f(x+h)-f(x)=(x+h)^2-x^2`,
            "Subtract the old height from the new height. This is the vertical change, before dividing by the step.",
          ],
          [
            String.raw`\frac{\Delta y}{\Delta x}=\frac{(x+h)^2-x^2}{h},\qquad h\ne0`,
            "Divide rise by run. At this stage the two points must be distinct, because the denominator is h.",
          ],
          [String.raw`(x+h)^2=(x+h)(x+h)`, "The exponent 2 means two copies of the full sum."],
          [
            String.raw`(x+h)(x+h)=x(x+h)+h(x+h)`,
            "Multiply the second parenthesis by each term in the first one.",
          ],
          [
            String.raw`=x\cdot x+x\cdot h+h\cdot x+h\cdot h`,
            "Distribute each of those products once more to get all four terms.",
          ],
          [
            String.raw`=x^2+xh+xh+h^2=x^2+2xh+h^2`,
            "Multiplication commutes, so hx and xh are equal. Adding two copies of xh gives 2xh.",
          ],
          [
            String.raw`\frac{(x+h)^2-x^2}{h}=\frac{x^2+2xh+h^2-x^2}{h}`,
            "Put the expanded square back into the numerator. Keep the subtraction of the old height.",
          ],
          [
            String.raw`=\frac{2xh+h^2}{h}`,
            "The positive x² and negative x² cancel. Both remaining terms contain a factor of h.",
          ],
          [
            String.raw`=\frac{h(2x+h)}{h}=2x+h\qquad(h\ne0)`,
            "Factor out h from the entire numerator. Dividing the common factor by itself gives 1 because h is still nonzero.",
          ],
          [
            String.raw`f'(x)=\lim_{h\to0}\frac{f(x+h)-f(x)}{h}`,
            "Now ask for the instantaneous slope. This line is the definition of the derivative.",
          ],
          [
            String.raw`=\lim_{h\to0}(2x+h)=2x`,
            "Every nearby nonzero step gives 2x + h. Its distance from 2x is exactly the size of h. As h shrinks, x stays fixed.",
          ],
          [
            String.raw`f'(3)=2\cdot3=6,\qquad f(3)=3^2=9`,
            "At input 3, the slope is 6 and the height is 9. The prime distinguishes those two questions.",
          ],
        ],
        why: [
          "Was cancelling h just a trick to avoid dividing by zero?",
          "The quotient and 2x + h agree at every nonzero step. We only need those values for the limit. For example, at x = 3 the slopes at h = 0.001 and h = −0.001 are 6.001 and 5.999. No step requires evaluating 0/0. At the limit the tangent line has equation y − 9 = 6(x − 3).",
        ],
        check: [
          "At x = −2, find f(x), f′(x) and the secant slope for h = 0.1.",
          "The height is (−2)² = 4. The derivative gives 2(−2) = −4. The nearby slope is 2(−2) + 0.1 = −3.9. Directly, (3.61 − 4)/0.1 also gives −3.9.",
        ],
      },
      {
        title: "Two different places where 3x² appears",
        text: "In 3x² the three multiplies the square. In x³ the three counts factors of x. We can now see why differentiating the first gives 6x, while differentiating the second produces 3x².",
        terms: [
          ["Constant multiple rule", "A fixed multiplier can be carried outside differentiation."],
          [
            "Power rule",
            "For a positive integer n, the derivative of xⁿ is n times x raised to n − 1.",
          ],
          ["Linearity", "Differentiation preserves sums and multiplication by constants."],
          [
            "Constant function",
            "A rule that returns the same output at every input. Its slope is zero.",
          ],
        ],
        steps: [
          [
            String.raw`g(x)=3x^2,\quad g(x+h)-g(x)=3(x+h)^2-3x^2`,
            "The multiplier 3 appears in both heights, so it also multiplies the difference.",
          ],
          [
            String.raw`\frac{g(x+h)-g(x)}h=3\frac{(x+h)^2-x^2}h=3(2x+h)`,
            "Take out the factor of three. The remaining quotient is the one we just simplified.",
          ],
          [String.raw`g'(x)=\lim_{h\to0}(6x+3h)=6x`, "The vertical stretch triples every slope."],
          [
            String.raw`p(x)=x^3,\quad (x+h)^3=(x^2+2xh+h^2)(x+h)`,
            "For the cube, multiply the expanded square by one more copy of x + h.",
          ],
          [
            String.raw`=x^3+2x^2h+xh^2+x^2h+2xh^2+h^3`,
            "Multiply the square by x, then by h, and add the two groups.",
          ],
          [
            String.raw`=x^3+3x^2h+3xh^2+h^3`,
            "Combine like terms. There are three ways to select a single h from the three factors.",
          ],
          [
            String.raw`\frac{(x+h)^3-x^3}{h}=3x^2+3xh+h^2`,
            "Subtract the starting cube, then divide each remaining term by the nonzero h.",
          ],
          [
            String.raw`p'(x)=\lim_{h\to0}(3x^2+3xh+h^2)=3x^2`,
            "Only the term that had exactly one h before division survives.",
          ],
          [
            String.raw`\frac{d}{dx}x^n=nx^{n-1}`,
            "For n factors, any one can supply the single h. The other n − 1 factors supply x. This explains the positive-integer power rule.",
          ],
        ],
        why: [
          "Why is the derivative of a constant zero but the derivative of x one?",
          "For a fixed number c the difference c − c is zero, so every secant slope is zero. For f(x) = x the difference is (x + h) − x = h, so each secant slope is h/h = 1.",
        ],
        check: [
          "Differentiate 4x³ − 3x² + 2x − 7.",
          "Differentiate each term. Four times 3x² gives 12x², negative three times 2x gives −6x, 2x contributes 2 and the constant contributes zero. The result is 12x² − 6x + 2.",
        ],
      },
      {
        title: "The chain rule and changing units",
        skill: "calc1.chain_rule",
        text: "Suppose a square’s side u grows with time x. Its area changes for two reasons you can measure separately. One extra unit of side changes the area at a rate of 2u, and each unit of time changes the side at its own rate. Multiplying those rates gives area change per unit time.",
        terms: [
          ["Inner function", "The function evaluated first in a composition."],
          ["Outer function", "The rule applied to the result of the inner function."],
          [
            "Chain rule",
            "For a differentiable composition, multiply the outer derivative at the inner value by the inner derivative.",
          ],
          [
            "Backpropagation",
            "Computing derivatives through connected operations by passing sensitivities backward with the chain rule.",
          ],
        ],
        steps: [
          [
            String.raw`u=3x+1,\qquad y=u^2=(3x+1)^2`,
            "Name the intermediate value. Here the side grows by three units for each unit of time.",
          ],
          [
            String.raw`\frac{dy}{du}=2u,\qquad\frac{du}{dx}=3`,
            "First differentiate the square with respect to its own input. Separately differentiate the side with respect to time.",
          ],
          [
            String.raw`\frac{dy}{dx}=\frac{dy}{du}\frac{du}{dx}=2u\cdot3`,
            "The first rate has units of area per length. The second has units of length per time. Their product has units of area per time.",
          ],
          [
            String.raw`=6(3x+1)=18x+6`,
            "Replace u by 3x + 1. This gives the rate as a function of the original input.",
          ],
          [
            String.raw`(3x+1)^2=9x^2+6x+1`,
            "As a check, expand the original square and apply the power rule. You get the same slope.",
          ],
        ],
        why: [
          "Where does this show up in machine learning?",
          "Take a model prediction p = 3w + 1 and a squared error L = (p − 7)². A change in w affects L through p. The loss slope with respect to p is 2(p − 7), and the prediction slope with respect to w is 3. Multiplying gives dL/dw = 6(p − 7).",
        ],
        check: [
          "Differentiate (x² + 1)³.",
          "The outer rate is 3u² evaluated at u = x² + 1. The inner rate is 2x. Their product is 6x(x² + 1)².",
        ],
      },
      {
        title: "Why eˣ and ln x form a useful pair",
        text: "An exponential grows in proportion to its current height. The number e is the base for which that proportionality constant is exactly one. Its inverse, the natural logarithm, measures how far along the exponential curve an output lies.",
        terms: [
          [
            "Euler’s number e",
            "The positive base about 2.71828 whose exponential has slope one at zero.",
          ],
          ["Natural exponential", "The function exp(x) = eˣ, equal to its own derivative."],
          ["Inverse function", "A rule that undoes another function on the specified domain."],
          [
            "Implicit differentiation",
            "Differentiating an equation while treating dependent quantities as functions of the input.",
          ],
        ],
        steps: [
          [
            String.raw`\frac{e^{x+h}-e^x}{h}=e^x\frac{e^h-1}{h}`,
            "Use e raised to a sum as a product. The factor eˣ stays fixed as h changes.",
          ],
          [
            String.raw`\lim_{h\to0}\frac{e^h-1}{h}=1`,
            "This is the defining slope at zero for base e. For h = 0.001 the quotient is about 1.0005.",
          ],
          [
            String.raw`\frac{d}{dx}e^x=e^x\cdot1=e^x`,
            "Multiply the fixed height by the limiting rate.",
          ],
          [
            String.raw`\frac{d}{dx}e^{3x}=e^{3x}\cdot3`,
            "Use the chain rule. The exponent changes three times as fast as x.",
          ],
          [
            String.raw`y=\ln x\quad\Longleftrightarrow\quad e^y=x,\quad x>0`,
            "To differentiate the inverse, rewrite the logarithm as an exponential equation.",
          ],
          [
            String.raw`e^y\frac{dy}{dx}=1`,
            "Differentiate both sides with respect to x. The left side needs the chain rule because y depends on x.",
          ],
          [
            String.raw`\frac{dy}{dx}=\frac1{e^y}=\frac1x`,
            "Divide by the positive exponential, then use eʸ = x.",
          ],
        ],
        why: [
          "Why does a log loss punish a confident mistake so strongly?",
          "For a true class given probability p, the loss −ln p has slope −1/p. At p = 0.5 the slope is −2. At p = 0.01 the slope is −100. Near zero a small increase in the assigned probability can reduce this loss sharply.",
        ],
        check: [
          "Differentiate ln(1 + x²).",
          "The derivative of ln u is 1/u. Here u = 1 + x² has derivative 2x. Multiply to obtain 2x/(1 + x²). The logarithm is defined for every real x because its argument is at least one.",
        ],
      },
      {
        title: "The product rule, with a chain inside",
        skill: "calc1.product_rule",
        text: "Picture a rectangle whose width and height both change. The extra area includes two strips and a small corner. When the time interval shrinks, the corner contributes a vanishing amount to the rate. The strips explain the two terms of the product rule.",
        terms: [
          ["Product rule", "The derivative of uv is u′v + uv′."],
          ["Factor", "One of the expressions being multiplied."],
          [
            "Common factor",
            "A multiplier shared by every term in a sum and therefore removable from the sum by distribution.",
          ],
          [
            "Higher-order term",
            "A change that vanishes faster than a first power of the small input step.",
          ],
        ],
        steps: [
          [
            String.raw`(u+\Delta u)(v+\Delta v)-uv=v\Delta u+u\Delta v+\Delta u\Delta v`,
            "Expand the new area and subtract the old one. The last product is the small corner.",
          ],
          [
            String.raw`\frac{\Delta(uv)}h=v\frac{\Delta u}h+u\frac{\Delta v}h+\frac{\Delta u}h\Delta v`,
            "Divide by the time step. As h tends to zero, Δu/h approaches a finite rate and Δv tends to zero, so the corner term vanishes.",
          ],
          [
            String.raw`(uv)'=u'v+uv'`,
            "Each strip contributes one rate times the other factor’s current size.",
          ],
          [
            String.raw`f(x)=x^2e^{3x},\quad u=x^2,\quad v=e^{3x}`,
            "Identify the two factors before doing any differentiation.",
          ],
          [
            String.raw`u'=2x,\quad v'=e^{3x}\frac{d}{dx}(3x)=3e^{3x}`,
            "Use the power rule for u and the chain rule for v.",
          ],
          [
            String.raw`f'(x)=2xe^{3x}+x^2(3e^{3x})`,
            "In the first term hold the exponential fixed. In the second hold the square fixed.",
          ],
          [
            String.raw`f'(x)=xe^{3x}(2+3x)`,
            "Both terms contain x and e³ˣ. Pull out their product and keep what remains inside parentheses.",
          ],
        ],
        why: [
          "Why not multiply the two derivatives?",
          "Suppose both factors equal x. Multiplying their derivatives would give 1 × 1 = 1. The original product is x², which has slope 2x. The two strips each contribute x, so the product rule recovers 2x.",
        ],
        check: [
          "Find the derivative of x e⁻ˣ.",
          "The first term is 1 times e⁻ˣ. The second is x times −e⁻ˣ because the exponent has slope −1. Factoring gives (1 − x)e⁻ˣ.",
        ],
      },
      {
        title: "Sine and cosine as moving coordinates",
        skill: "calc1.trig",
        text: "On a circle of radius one, an angle x locates a point with horizontal coordinate cos x and vertical coordinate sin x. In radians, the angle equals the arc length travelled on this circle. At one radian per second the velocity has length one and points along the tangent.",
        terms: [
          [
            "Radian",
            "An angle subtending an arc equal in length to the radius. A full turn is 2π radians.",
          ],
          ["Unit circle", "The circle of radius one centered at the origin."],
          [
            "Angular frequency",
            "The rate at which the angle advances, often measured in radians per second.",
          ],
          ["Phase", "The angle specifying the current position within an oscillation."],
        ],
        steps: [
          [
            String.raw`P(x)=(\cos x,\sin x)`,
            "At angle zero the point is (1, 0). Turning counterclockwise initially takes it upward.",
          ],
          [
            String.raw`P'(x)=(-\sin x,\cos x)`,
            "Rotate the radius a quarter-turn counterclockwise to get the unit tangent. The horizontal rate is negative sine and the vertical rate is cosine.",
          ],
          [
            String.raw`\frac{d}{dx}\sin x=\cos x,\qquad\frac{d}{dx}\cos x=-\sin x`,
            "Read the rates one coordinate at a time. At zero the vertical rate is 1 and the horizontal rate is 0.",
          ],
          [
            String.raw`\frac{d}{dx}\sin(4x)=4\cos(4x)`,
            "An inner angle of 4x runs through the circle four times as fast. The chain rule supplies the multiplier.",
          ],
        ],
        why: [
          "Why do degrees change the derivative?",
          "One degree is π/180 radians. If x counts degrees then the height is sin(πx/180). The chain rule gives an extra multiplier of π/180 because each unit of x moves only that far around the unit circle.",
        ],
        check: [
          "Differentiate 2 cos(3x) and find the slope at x = 0.",
          "The outside factor 2 stays, cosine contributes negative sine and the inner rate is 3. The result is −6 sin(3x), which equals zero at x = 0.",
        ],
      },
      {
        title: "Dividing by a changing quantity",
        skill: "calc1.quotient",
        text: "A ratio changes when its numerator changes, when its denominator changes, or both. To derive the quotient rule, multiply through by the denominator and use the product rule on the resulting equation.",
        terms: [
          ["Quotient rule", "For v ≠ 0, the derivative of u/v is (u′v − uv′)/v²."],
          ["Reciprocal function", "The function that sends each nonzero input x to 1/x."],
          ["Stationary point", "A point in the domain where the derivative is zero."],
        ],
        steps: [
          [
            String.raw`y=\frac{u}{v}\quad\Longrightarrow\quad yv=u,\qquad v\ne0`,
            "The ratio is defined only where its denominator is nonzero.",
          ],
          [String.raw`y'v+yv'=u'`, "Both y and v depend on x. Differentiate their product."],
          [
            String.raw`y'=\frac{u'-yv'}{v}=\frac{u'v-uv'}{v^2}`,
            "Subtract yv′ and divide by v. Replace y by u/v and combine the fractions.",
          ],
          [
            String.raw`y=\frac{x}{1+x^2},\quad u'=1,\quad v'=2x`,
            "Here the denominator is positive everywhere.",
          ],
          [
            String.raw`y'=\frac{1(1+x^2)-x(2x)}{(1+x^2)^2}=\frac{1-x^2}{(1+x^2)^2}`,
            "Carry the minus sign through the numerator. The slope vanishes at x = 1 and x = −1.",
          ],
        ],
        why: [
          "Why is the second contribution negative?",
          "Keep the numerator fixed and positive. A larger positive denominator makes the quotient smaller. This reversal appears in the subtraction when isolating y′.",
        ],
        check: [
          "Find the slope of 1/(x + 2) at x = 0.",
          "The numerator derivative is zero and the denominator derivative is one. The slope is −1/(x + 2)². Evaluating at zero gives −1/4.",
        ],
      },
    ],
  },
  {
    subject: "Calculus 2",
    intro:
      "A speedometer gives a rate at one instant. An odometer keeps the running total. Integration connects those two views of a changing quantity.",
    chapters: [
      {
        title: "Add tiny trips to recover a distance",
        text: "Suppose your speed in metres per second equals the number of seconds since you started moving. How far do you travel in two seconds? Multiplying your final speed by two overestimates the trip. Break time into shorter intervals and use the speed at the end of each one.",
        terms: [
          ["Partition", "A division of an interval into smaller intervals."],
          [
            "Riemann sum",
            "A sum of sampled heights times interval widths. Each term is the signed area of a rectangle.",
          ],
          [
            "Definite integral",
            "The limiting signed accumulation between specified bounds, as the widest interval shrinks to zero.",
          ],
          ["Integrand", "The function being integrated. In ∫ v(t) dt, it is v(t)."],
        ],
        steps: [
          [
            String.raw`v(t)=t,\qquad 0\le t\le2`,
            "Plot time horizontally and speed vertically. The graph joins (0, 0) to (2, 2).",
          ],
          [
            String.raw`1\cdot1+2\cdot1=3`,
            "With one-second intervals the right endpoints give speeds of 1 and 2. Speed times time gives metres.",
          ],
          [
            String.raw`(0.5+1+1.5+2)\cdot0.5=2.5`,
            "Halving the width reduces the overestimate. Each speed now lasts for only half a second in the approximation.",
          ],
          [
            String.raw`\Delta t=\frac2n,\qquad t_k=k\Delta t=\frac{2k}{n}`,
            "For n equal intervals, count k from 1 to n to locate each right edge.",
          ],
          [
            String.raw`S_n=\sum_{k=1}^n\frac{2k}{n}\frac2n=\frac4{n^2}\frac{n(n+1)}2=2+\frac2n`,
            "The Σ symbol instructs us to add the terms. Pair the numbers 1 through n with their reverse. Every pair sums to n + 1, so the original sum is n(n + 1)/2.",
          ],
          [
            String.raw`\int_0^2 t\,dt=\lim_{n\to\infty} S_n=2`,
            "The extra 2/n shrinks to zero. The distance of two metres agrees with the area of a triangle of base two and height two.",
          ],
        ],
        why: [
          "What happens if I travel backwards?",
          "Velocity then becomes negative. Its integral gives signed displacement, so returning to your starting point gives zero. Integrating absolute velocity counts every metre travelled in either direction.",
        ],
        check: [
          "What do four left-endpoint rectangles give for this trip?",
          "Use speeds 0, 0.5, 1 and 1.5. Multiply their sum of 3 by 0.5 seconds to get 1.5 metres. Rising speed makes left endpoints underestimate.",
        ],
      },
      {
        title: "Undo a derivative",
        skill: "calc2.antiderivative",
        text: "Imagine you know the slope of a curve everywhere but have lost the curve itself. Finding an antiderivative recovers its shape. A single point on the curve settles its height.",
        terms: [
          [
            "Antiderivative",
            "A function F whose derivative equals the given function f on an interval.",
          ],
          [
            "Indefinite integral",
            "The family of antiderivatives on an interval, written ∫ f(x) dx.",
          ],
          [
            "Constant of integration",
            "The arbitrary vertical shift C left undetermined by the derivative.",
          ],
        ],
        steps: [
          [String.raw`F'(x)=6x^2+4`, "Look for a term that leaves a square after differentiation."],
          [
            String.raw`\frac{d}{dx}x^3=3x^2,\qquad \frac{d}{dx}(2x^3)=6x^2`,
            "Raise the exponent by one. Divide the desired coefficient by that new exponent to cancel the factor differentiation brings down.",
          ],
          [
            String.raw`\int(6x^2+4)\,dx=2x^3+4x+C`,
            "A linear term with slope four supplies the missing constant rate. Every choice of C differentiates to zero.",
          ],
          [
            String.raw`F(1)=9\implies2+4+C=9\implies C=3`,
            "Use the known point to choose one member of the family.",
          ],
          [
            String.raw`\int x^p\,dx=\frac{x^{p+1}}{p+1}+C,\qquad p\ne-1`,
            "For positive x this works for any real exponent except −1. Differentiate the right side to check.",
          ],
          [
            String.raw`\int\frac1x\,dx=\ln|x|+C\qquad(x\ne0)`,
            "At exponent −1 we would divide by zero. The logarithm supplies the needed derivative on either side of zero, with a separate constant possible on each interval.",
          ],
        ],
        why: [
          "Can a constant really matter if it disappears?",
          "Two tanks can fill at exactly the same rate while one always holds ten litres more. Their initial amounts determine that difference.",
        ],
        check: [
          "Find an antiderivative of 3√x that equals 4 at x = 0.",
          "Write √x as x raised to 1/2. Raise the exponent to 3/2 and divide 3 by 3/2 to get 2. The starting value supplies the constant 4, so the antiderivative is 2x√x + 4.",
        ],
      },
      {
        title: "Why endpoints can replace a long sum",
        text: "Start a running total A at time a and let its upper bound move. Extending the interval by a short time h adds a narrow strip. The average height of that strip approaches the current height when the rate is continuous.",
        terms: [
          [
            "Accumulation function",
            "An integral with a fixed starting point and a variable endpoint.",
          ],
          [
            "Fundamental theorem of calculus",
            "For a continuous rate, differentiating its accumulation recovers the rate. A definite integral equals the change in any antiderivative.",
          ],
          ["Evaluation bar", "The brackets [F(x)] from a to b mean F(b) minus F(a)."],
        ],
        steps: [
          [
            String.raw`A(x)=\int_a^x f(t)\,dt`,
            "The letter t labels positions inside the sum. The letter x sets the finish line.",
          ],
          [
            String.raw`\frac{A(x+h)-A(x)}h=\frac1h\int_x^{x+h} f(t)\,dt`,
            "The two totals share everything up to x. Dividing the remaining area by its width gives average height.",
          ],
          [
            String.raw`A'(x)=\lim_{h\to0}\frac{A(x+h)-A(x)}h=f(x)`,
            "Continuity makes nearby heights approach f(x), so their average approaches it too.",
          ],
          [
            String.raw`F'=f\implies A(x)=F(x)+C,\quad A(a)=0\implies C=-F(a)`,
            "Two functions with the same derivative on an interval differ by a constant. The starting total fixes that constant.",
          ],
          [
            String.raw`\int_1^3 2t\,dt=[t^2]_1^3=9-1=8`,
            "Use t² because its derivative is 2t. Evaluate the upper endpoint first and subtract the lower.",
          ],
        ],
        why: [
          "Where did the + C go?",
          "It appears once at each endpoint. Subtracting (1 + C) from (9 + C) leaves eight for every choice of C.",
        ],
        check: [
          "What is the derivative of the integral of cos t from 0 to x²?",
          "The derivative with respect to the endpoint is cosine. The endpoint moves at rate 2x. The chain rule gives 2x cos(x²).",
        ],
      },
      {
        title: "Recognise a chain rule in reverse",
        skill: "calc2.substitution",
        text: "A messy integral becomes familiar when one part describes the change in another. First circle a candidate inner expression. Differentiate it and check whether the remaining factors match, including any numerical multiplier.",
        terms: [
          ["Substitution", "Changing variables in an integral using the chain rule."],
          [
            "Differential",
            "In the change u = g(x), du = g′(x) dx records how the integration factor transforms.",
          ],
          [
            "Bounds of integration",
            "The starting and ending values expressed in the variable used for integration.",
          ],
        ],
        steps: [
          [
            String.raw`\int_0^1 2x(x^2+1)^2\,dx`,
            "The square wraps the expression x² + 1. The factor 2x is its derivative.",
          ],
          [String.raw`u=x^2+1,\qquad du=2x\,dx`, "Replace the whole group 2x dx together."],
          [
            String.raw`x=0\Rightarrow u=1,\qquad x=1\Rightarrow u=2`,
            "Translate both endpoints. This avoids mixing x bounds with a u integral.",
          ],
          [
            String.raw`\int_1^2u^2\,du=\left[\frac{u^3}3\right]_1^2=\frac{8-1}3=\frac73`,
            "Only a simple power remains.",
          ],
          [
            String.raw`\frac{d}{dx}\frac{(x^2+1)^3}{3}=(x^2+1)^2\cdot2x`,
            "For an indefinite integral substitute back and include + C. The chain rule verifies the choice.",
          ],
        ],
        why: [
          "What if I see x instead of 2x?",
          "Since du equals 2x dx, the group x dx equals half of du. Pull that half outside the integral. The same bounds would give 7/6.",
        ],
        check: [
          "Integrate 3 cos(3x + 1) with respect to x.",
          "Let u = 3x + 1. Then du = 3 dx, so integrate cos u to get sin u + C. Substitute back to get sin(3x + 1) + C.",
        ],
      },
      {
        title: "Move a derivative between factors",
        skill: "calc2.parts",
        text: "For a product like x times eˣ, substitution leaves an awkward extra factor. Differentiating x makes it simpler and integrating eˣ leaves it unchanged. The product rule lets us arrange exactly that exchange.",
        terms: [
          ["Integration by parts", "An identity that trades ∫ u dv for uv − ∫ v du."],
          [
            "Boundary term",
            "The product uv evaluated at the endpoints when integrating by parts over a fixed interval.",
          ],
          [
            "Probability density",
            "A nonnegative function with total integral one. Its integral over an interval gives the probability of landing there.",
          ],
        ],
        steps: [
          [String.raw`(uv)'=u'v+uv'`, "Begin with the ordinary product rule."],
          [
            String.raw`uv=\int u'v\,dx+\int uv'\,dx`,
            "Integrate both sides, absorbing constants into the antiderivatives.",
          ],
          [
            String.raw`\int u\,dv=uv-\int v\,du`,
            "Move the first integral to the other side. Write dv for v′ dx and du for u′ dx.",
          ],
          [
            String.raw`u=x,\quad du=dx,\quad dv=e^x\,dx,\quad v=e^x`,
            "Choose a factor whose derivative simplifies and a partner with an accessible antiderivative.",
          ],
          [
            String.raw`\int xe^x\,dx=xe^x-\int e^x\,dx=(x-1)e^x+C`,
            "The second integral is simpler. The product rule gives eˣ + (x − 1)eˣ = xeˣ when checking.",
          ],
        ],
        why: [
          "Where does this occur in machine learning?",
          "For a waiting time with probability density e⁻ˣ on x ≥ 0, the mean weights every possible time x by its density. That gives an integral of xe⁻ˣ. Such weighted averages also appear when computing expected prediction errors.",
        ],
        check: [
          "Integrate x cos x.",
          "Take u = x and dv = cos x dx. Then du = dx and v = sin x. Subtract the integral of sin x from x sin x to obtain x sin x + cos x + C.",
        ],
      },
    ],
  },
  {
    subject: "Calculus 3",
    intro:
      "A prediction error can depend on thousands of model parameters. Start with two so you can picture the error as height above a map. Which way should you move to reach lower ground?",
    chapters: [
      {
        title: "Take a slice through a surface",
        skill: "calc3.partial",
        text: "Let x measure eastward position and y measure northward position. The function f assigns a height to each location. To measure the slope heading east, stay on the same line of latitude. That holds y fixed even when it appears in a product with x.",
        terms: [
          ["Scalar field", "A rule assigning a single number to every point in a region."],
          [
            "Level curve",
            "All points in a plane where a scalar field has the same value, like a contour on a map.",
          ],
          [
            "Partial derivative",
            "A rate of change in one coordinate with the other coordinates held fixed. Read ∂f/∂x as partial f with respect to x.",
          ],
        ],
        steps: [
          [
            String.raw`f(x,y)=x^2+xy+2y^2,\qquad f(1,2)=1+2+8=11`,
            "The pair (1, 2) specifies the location. Eleven is the height there.",
          ],
          [
            String.raw`f(x,2)=x^2+2x+8`,
            "Freeze y at 2. This is a one-variable curve through the point.",
          ],
          [
            String.raw`\frac{d}{dx}f(x,2)=2x+2,\qquad 2(1)+2=4`,
            "Its slope at x = 1 is four units of height per unit east.",
          ],
          [
            String.raw`f_x=\frac{\partial f}{\partial x}=2x+y`,
            "Keep the fixed y symbolic instead. The term xy has slope y and the final term is constant in x.",
          ],
          [
            String.raw`f_y=\frac{\partial f}{\partial y}=x+4y,\quad f_y(1,2)=9`,
            "Now fix x and travel north. At the same point the terrain rises faster in this direction.",
          ],
        ],
        why: [
          "Why does the y in xy survive while y² disappears?",
          "A fixed value multiplying x is a slope. A fixed value added on its own shifts the whole graph vertically. Compare the derivative of 2x with that of 8.",
        ],
        check: [
          "What are the two partial derivatives of x²y at (3, 2)?",
          "Holding y fixed gives 2xy = 12. Holding x fixed gives x² = 9. Evaluate after taking each derivative.",
        ],
      },
      {
        title: "Use a gradient to improve a prediction",
        text: "A model predicts an output by multiplying an input by a weight w and adding a bias b. For one training example the input is 2 and the desired output is 5. We can measure the cost of a miss and use its slopes to adjust both knobs.",
        terms: [
          ["Parameter", "A value the model can adjust, such as a weight or bias."],
          [
            "Loss function",
            "A numerical cost assigned to a prediction error. The training objective often averages losses across examples.",
          ],
          [
            "Gradient",
            "The vector of first partial derivatives of a scalar function. The symbol ∇ is read nabla or del.",
          ],
          [
            "Learning rate",
            "The positive multiplier that sets the size of a gradient descent update.",
          ],
        ],
        steps: [
          [
            String.raw`\hat y=2w+b,\quad r=\hat y-5,\quad L=\tfrac12r^2`,
            "Read ŷ as y hat, the prediction. Squaring the signed error r penalises a miss on either side. The half simplifies differentiation.",
          ],
          [
            String.raw`L_w=r\frac{\partial r}{\partial w}=2r,\qquad L_b=r\frac{\partial r}{\partial b}=r`,
            "Apply the chain rule. A change in weight affects the prediction twice as much as the same change in bias.",
          ],
          [
            String.raw`(w,b)=(1,1)\implies r=-2,\quad L=2,\quad \nabla L=(-4,-2)`,
            "Both slopes are negative. Increasing either parameter a little will reduce this loss.",
          ],
          [
            String.raw`(w,b)_{\rm new}=(1,1)-0.1(-4,-2)=(1.4,1.2)`,
            "Subtract a small multiple of the gradient. Compute both changes at the original point.",
          ],
          [
            String.raw`\hat y=2(1.4)+1.2=4,\qquad L=\tfrac12(4-5)^2=0.5`,
            "Measure again. This step cut the loss from two to one half.",
          ],
        ],
        why: [
          "Why bother with many training examples?",
          "Every pair satisfying 2w + b = 5 fits this single example perfectly. Additional inputs test whether the slope and intercept describe a pattern that generalises.",
        ],
        check: [
          "What happens here with a learning rate of 1?",
          "The update gives (5, 3). The prediction jumps to 13, the error is 8 and the loss is 32. The downhill direction was useful locally, but the step went too far.",
        ],
      },
      {
        title: "Measure slope in any direction",
        skill: "calc3.directional",
        text: "Walking three metres east and four north takes five metres in a straight line. Divide both components by five to describe one metre along that path. This matters when comparing slopes. A longer stride can produce a bigger change on the same incline.",
        terms: [
          ["Unit vector", "A vector of length one."],
          [
            "Directional derivative",
            "The instantaneous rate of change along a specified direction. A unit direction gives change per unit distance.",
          ],
          [
            "Dot product",
            "Multiply matching components of two vectors and add the products. The result is a scalar.",
          ],
        ],
        steps: [
          [
            String.raw`f(x,y)=x^2+y^2,\qquad \nabla f(1,2)=(2,4)`,
            "Find the eastward and northward slopes at the starting point.",
          ],
          [
            String.raw`\|\mathbf v\|=\sqrt{3^2+4^2}=5,\quad \mathbf u=(3/5,4/5)`,
            "Divide the displacement vector by its Euclidean length.",
          ],
          [
            String.raw`(x(s),y(s))=(1+3s/5,\,2+4s/5)`,
            "The variable s measures distance from the start along the line, positive in the chosen direction.",
          ],
          [
            String.raw`\frac{df}{ds}=f_x\frac{dx}{ds}+f_y\frac{dy}{ds}`,
            "Changes through both coordinates contribute. The multivariable chain rule adds them.",
          ],
          [
            String.raw`D_{\mathbf u}f(1,2)=\nabla f\cdot\mathbf u=2\frac35+4\frac45=\frac{22}5`,
            "Each component of the gradient is weighted by the corresponding part of one step.",
          ],
        ],
        why: [
          "Why is the gradient the steepest uphill direction?",
          "For a differentiable function the slope is the dot product of gradient and unit direction. This equals gradient length times the cosine of the angle between them. Cosine reaches one when the two point together. A zero gradient gives zero slope in every direction.",
        ],
        check: [
          "Which direction gives zero first-order change here?",
          "Choose (−2, 1) and divide by √5. The weighted sum is (−4 + 4)/√5 = 0. You are moving tangent to the circular level curve.",
        ],
      },
      {
        title: "Distinguish a minimum from a saddle",
        text: "A flat tangent can hide very different terrain. Think of a bowl and a horse saddle. Both can have zero slope at the centre, yet at the saddle you can descend by turning sideways. Differentiate the slopes themselves to measure curvature.",
        terms: [
          [
            "Critical point",
            "For the smooth functions here, a point where every first partial derivative is zero.",
          ],
          [
            "Mixed partial derivative",
            "A derivative taken successively with respect to different variables.",
          ],
          ["Hessian", "The square matrix of second partial derivatives of a scalar function."],
          ["Saddle point", "A stationary point with nearby values both above and below its value."],
        ],
        steps: [
          [String.raw`f(x,y)=x^2-y^2,\quad \nabla f=(2x,-2y)`, "Differentiate along each axis."],
          [
            String.raw`\nabla f(0,0)=(0,0),\quad f(0,0)=0`,
            "Both first derivatives vanish at the origin.",
          ],
          [
            String.raw`f_{xx}=2,\quad f_{xy}=f_{yx}=0,\quad f_{yy}=-2`,
            "The eastward slope grows with x and is independent of y. The northward slope decreases with y.",
          ],
          [
            String.raw`H_f=\begin{pmatrix}2&0\\0&-2\end{pmatrix}`,
            "Arrange those rates in rows. Opposite diagonal signs here show opposite bending along the axes.",
          ],
          [
            String.raw`f(t,0)=t^2>0,\qquad f(0,t)=-t^2<0\quad(t\ne0)`,
            "Check the diagnosis by moving a tiny distance on each axis. This stationary point is a saddle.",
          ],
        ],
        why: [
          "Could training stop at a point like this?",
          "An exact gradient descent step at the centre would be zero. Examining curvature can reveal directions that lower loss even when the first derivatives vanish.",
        ],
        check: [
          "What changes if f = x² + y²?",
          "The Hessian has two positive diagonal entries and zero off-diagonal entries. Both squares are nonnegative and vanish together only at the origin, which is the unique global minimum.",
        ],
      },
    ],
  },
  {
    subject: "Calculus 4",
    intro:
      "Sometimes we know the rule for how a quantity changes before we know its value at later times. A differential equation describes that rule. Try to predict the direction of motion first, then solve the equation or approximate it step by step.",
    chapters: [
      {
        title: "Read a rate law as a prediction",
        text: "A tank starts with three litres. One pump adds two litres per minute. Another adds water at a rate of twice the current volume per minute. The same number two plays different roles. Ask what happens to each pump’s rate when the volume doubles.",
        terms: [
          [
            "Ordinary differential equation",
            "An equation involving an unknown function of one independent variable and one or more of its derivatives. Often abbreviated ODE.",
          ],
          [
            "State",
            "The value or collection of values describing the system at a particular time.",
          ],
          ["Initial condition", "A known state at a specified starting time."],
          [
            "Initial value problem",
            "A differential equation together with the initial information needed to select a solution.",
          ],
        ],
        steps: [
          [
            String.raw`y(0)=3,\qquad y'=\frac{dy}{dt}`,
            "Use t for minutes and y for litres. The prime gives the instantaneous filling rate in litres per minute.",
          ],
          [String.raw`y'=2\implies y(t)=2t+C`, "For the constant pump integrate the fixed rate."],
          [
            String.raw`y(0)=3\implies C=3,\quad y(1)=5`,
            "After one minute this pump has delivered two litres.",
          ],
          [
            String.raw`y'=2y,\qquad y'(0)=2\cdot3=6`,
            "For the proportional pump the coefficient has units of inverse minutes. Its initial rate is six litres per minute.",
          ],
          [
            String.raw`y=6\implies y'=12`,
            "By the time the volume doubles, the filling rate doubles too. Extrapolating the initial tangent for a full minute will underestimate growth.",
          ],
        ],
        why: [
          "How can y appear on both sides of a problem?",
          "The equation links the state to its slope at each instant. Checking a proposed solution means computing its derivative and testing that equality at every time, then checking the starting value.",
        ],
        check: [
          "Does y(t) = 3 + 6t solve y′ = 2y with y(0) = 3?",
          "The start and initial slope match. At t = 1 its derivative is still 6 while twice its value is 18. The equation fails there.",
        ],
      },
      {
        title: "Solve proportional growth and decay",
        skill: "calc4.growth",
        text: "If each unit contributes the same instantaneous growth rate, the total rate is proportional to the current amount. For a positive amount, dividing by the amount gives a constant relative rate. The derivative of a logarithm has exactly that shape.",
        terms: [
          [
            "Relative growth rate",
            "The instantaneous rate divided by the current nonzero amount, y′/y.",
          ],
          [
            "Separation of variables",
            "Rearranging an equation to integrate the state-dependent part separately from the time-dependent part.",
          ],
          [
            "Exponential decay",
            "Evolution proportional to e raised to a negative constant times elapsed time.",
          ],
          [
            "Half-life",
            "The time needed for an exponentially decaying positive amount to fall by half.",
          ],
        ],
        steps: [
          [
            String.raw`y'=ky,\quad y(0)=3,\qquad \frac{y'}{y}=k`,
            "Assume y stays positive. Dividing by y excludes the zero solution, which we can check separately.",
          ],
          [
            String.raw`\frac{d}{dt}\ln y(t)=\frac{y'(t)}{y(t)}`,
            "The derivative of ln at y is 1/y. Multiply by the inner derivative y′.",
          ],
          [
            String.raw`\ln y(t)=kt+C,\qquad \ln3=C`,
            "Integrate both sides with respect to time. Plug in time zero.",
          ],
          [
            String.raw`y(t)=e^{kt+\ln3}=3e^{kt}`,
            "Exponentiation undoes the natural logarithm. Split the sum in the exponent into a product.",
          ],
          [
            String.raw`k=2\implies y(t)=3e^{2t},\quad y'(t)=6e^{2t}=2y(t)`,
            "Differentiate to verify the proportional pump. At zero the exponential equals one.",
          ],
          [
            String.raw`k=-2\implies 3e^{-2T}=3/2\implies T=\frac{\ln2}2`,
            "For decay divide by 3, then take natural logarithms. Since ln(1/2) = −ln 2, the half-life is positive.",
          ],
        ],
        why: [
          "What if the initial value is negative or zero?",
          "The general formula y(t) = y(0)e^(kt) also works for negative values. Use ln|y| while separating variables and restore the initial sign. For a zero start the identically zero function solves the equation directly.",
        ],
        check: [
          "If y(t) = 2e^(5t), what are the initial value and the rate at time zero?",
          "The initial value is 2. The derivative is 10e^(5t), giving an initial rate of 10 and a relative rate of 5.",
        ],
      },
      {
        title: "Follow a slope one short step at a time",
        text: "Consider a model weight w moving downhill on the loss (w − 3)². Continuous motion would follow the negative derivative. A computer can sample this motion by advancing a short time along the current tangent, then measuring the slope again.",
        terms: [
          ["Equilibrium", "A constant state where the rate is zero."],
          [
            "Stable equilibrium",
            "A state for which sufficiently nearby starts remain nearby. Here they also move closer.",
          ],
          [
            "Euler’s method",
            "A numerical method that advances a state by the current rate times a chosen step size.",
          ],
          ["Step size", "The interval between consecutive updates, denoted h here."],
        ],
        steps: [
          [
            String.raw`L(w)=(w-3)^2,\qquad \frac{dw}{dt}=-L'(w)=-2(w-3)`,
            "If w is below three the rate is positive. If it is above three the rate is negative. At three the system stays put.",
          ],
          [
            String.raw`z=w-3\implies z'=-2z,\quad w(t)=3+(w(0)-3)e^{-2t}`,
            "Measure the gap from equilibrium. The gap follows exponential decay, giving us an exact answer for comparison.",
          ],
          [
            String.raw`w_{j+1}=w_j+h[-2(w_j-3)]`,
            "Euler’s method assumes the present rate holds through this short step. This update is also gradient descent with learning rate h.",
          ],
          [
            String.raw`h=0.25,\quad w_0=1,\quad w_1=1+0.25(4)=2`,
            "Start two units below the target. The current positive slope moves the weight up by one.",
          ],
          [
            String.raw`w_2=2+0.25(2)=2.5,\quad w(0.5)=3-2e^{-1}\approx2.264`,
            "Recompute the slope before the second step. The approximation moves faster than the exact solution because the actual rate keeps slowing.",
          ],
        ],
        why: [
          "Can a stable equation give an unstable computation?",
          "Yes. Subtract three from the Euler update and the gap is multiplied by 1 − 2h every step. With h greater than one this factor has magnitude greater than one. The numerical error can grow even as the exact gap decays.",
        ],
        check: [
          "What happens for h = 1 starting at w = 1?",
          "The first step reaches 5 and the second returns to 1. The gap flips sign without shrinking, so the approximation oscillates forever.",
        ],
      },
    ],
  },
  {
    subject: "Linear algebra",
    intro:
      "A list of numbers can locate a point, describe a movement or encode a feature vector for a model. We’ll build from one arrow to transformations of whole spaces, then use that geometry to fit data.",
    chapters: [
      {
        title: "Build an arrow from its components",
        text: "Start at the origin and walk three blocks east and four north. The vector (3, 4) records the displacement. You could draw the same movement from another starting point. In a model the axes might represent two measured features instead of compass directions.",
        terms: [
          ["Scalar", "A single number used here to scale an entire vector."],
          [
            "Vector",
            "An object that can be added and scaled. Its coordinates form an ordered list relative to a basis.",
          ],
          [
            "Basis",
            "An independent set of vectors whose combinations reach every vector in the space.",
          ],
          ["Euclidean norm", "The straight-line length of a vector, written with double bars."],
        ],
        steps: [
          [
            String.raw`\mathbf e_1=\binom10,\qquad\mathbf e_2=\binom01`,
            "Each standard basis vector travels one unit along one axis. Read the top entry first.",
          ],
          [
            String.raw`\mathbf v=3\mathbf e_1+4\mathbf e_2=\binom34`,
            "Multiply each basis vector by its corresponding coordinate and add.",
          ],
          [
            String.raw`\mathbf v+\binom{-1}{2}=\binom26`,
            "Add horizontal changes to horizontal changes and vertical changes to vertical changes.",
          ],
          [
            String.raw`\|\mathbf v\|=\sqrt{3^2+4^2}=5`,
            "Use the Pythagorean theorem. This length measures direct displacement even if you walked seven blocks.",
          ],
          [
            String.raw`\mathbf u=\frac{\mathbf v}{\|\mathbf v\|}=\binom{3/5}{4/5}`,
            "Dividing every coordinate by the length produces a unit arrow in the original direction.",
          ],
        ],
        why: [
          "Can I always divide by the norm?",
          "The zero vector has length zero and no unique direction. Its normalisation would require division by zero. Handle this case explicitly when comparing feature vectors.",
        ],
        check: [
          "Find the unit vector along (−6, 8).",
          "The length is √(36 + 64) = 10. Divide both components by ten to get (−3/5, 4/5). Its length is one.",
        ],
      },
      {
        title: "Compare directions with cosine similarity",
        visual: "vectors",
        text: "Suppose a search system represents a query and a document by vectors. Doubling every entry of a document vector makes it longer while keeping its direction. If alignment is the useful signal, compare the angle between the vectors.",
        terms: [
          [
            "Inner product",
            "A rule for measuring alignment. For ordinary real coordinate vectors the standard inner product is the dot product.",
          ],
          [
            "Orthogonal",
            "Having inner product zero. For nonzero Euclidean vectors this means perpendicular.",
          ],
          [
            "Cosine similarity",
            "The dot product of two nonzero vectors divided by the product of their lengths.",
          ],
          [
            "Embedding",
            "A vector representing an item such as a word or document in a chosen feature space.",
          ],
        ],
        steps: [
          [
            String.raw`\mathbf a=(3,4),\qquad\mathbf b=(2,0)`,
            "Take b along the horizontal axis. The horizontal part of a points the same way.",
          ],
          [
            String.raw`\mathbf a\cdot\mathbf b=3(2)+4(0)=6`,
            "Multiply corresponding entries and sum. The second coordinate contributes nothing here.",
          ],
          [String.raw`\|\mathbf a\|=5,\quad\|\mathbf b\|=2`, "Compute the lengths separately."],
          [
            String.raw`\cos\theta=\frac{\mathbf a\cdot\mathbf b}{\|\mathbf a\|\,\|\mathbf b\|}=\frac6{10}=0.6`,
            "Dividing removes the length factors. The positive score means the angle is less than a right angle.",
          ],
          [
            String.raw`\frac{\mathbf a\cdot(2\mathbf b)}{\|\mathbf a\|\,\|2\mathbf b\|}=\frac{12}{5\cdot4}=0.6`,
            "Doubling b doubles both the numerator and denominator. A negative scaling would reverse the direction.",
          ],
        ],
        why: [
          "Does a score of one mean the items are identical?",
          "It means the nonzero vectors point the same way. Their lengths can differ, and a representation can discard distinctions that matter to you. Whether length carries information depends on how the model learned its features.",
        ],
        check: [
          "How is (−4, 3) aligned with (3, 4)?",
          "Their dot product is −12 + 12 = 0. Both lengths are five. Cosine similarity is zero, so the vectors are orthogonal.",
        ],
      },
      {
        title: "Read a matrix as a transformation",
        text: "A matrix is a rectangular array of numbers. Think of each column as the destination of a basis arrow. If you know where the basis arrows go, linearity tells you where every combination of them goes.",
        terms: [
          [
            "Matrix shape",
            "The number of rows followed by the number of columns. A 2 × 3 matrix maps three coordinates to two.",
          ],
          [
            "Linear map",
            "A transformation that preserves vector addition and scalar multiplication.",
          ],
          [
            "Matrix product",
            "A matrix representing the composition of compatible linear maps. Each entry is a row dotted with a column.",
          ],
          [
            "Affine map",
            "A linear transformation followed by a fixed translation, as in a neural network layer before activation.",
          ],
        ],
        steps: [
          [
            String.raw`A=\begin{pmatrix}2&1\\0&3\end{pmatrix},\quad A\mathbf e_1=\binom20,\quad A\mathbf e_2=\binom13`,
            "The two columns encode the images of the horizontal and vertical unit arrows.",
          ],
          [
            String.raw`A\binom34=3\binom20+4\binom13=\binom{10}{12}`,
            "Apply the same coefficients to the new arrows.",
          ],
          [
            String.raw`\binom{2(3)+1(4)}{0(3)+3(4)}=\binom{10}{12}`,
            "Alternatively dot each row with the input. Each row gives one output coordinate.",
          ],
          [
            String.raw`B=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad BA=\begin{pmatrix}0&3\\2&1\end{pmatrix}`,
            "B swaps coordinates. Applying B after A swaps the rows of A. The rightmost factor acts first.",
          ],
          [
            String.raw`AB=\begin{pmatrix}1&2\\3&0\end{pmatrix}`,
            "Applying B first swaps the input coordinates, which swaps the columns of A. Order matters.",
          ],
        ],
        why: [
          "Why must the inside dimensions agree?",
          "Every output from the first transformation supplies one input to the next. A 2 × 3 matrix can multiply a 3 × 4 matrix because it consumes exactly three entries from each column. The result has two rows and four columns.",
        ],
        check: [
          "Apply A to (1, −1), then add the bias (2, 1).",
          "Subtract the second column from the first to get (1, −3). Adding the bias gives (3, −2). A nonzero bias sends the origin away from zero.",
        ],
      },
      {
        title: "Solve a system by eliminating variables",
        text: "Two measurements constrain unknowns x and y. The equations x + y = 5 and 2x + 3y = 12 must both hold. Put the coefficients in rows and carry the right-hand sides along with every operation.",
        terms: [
          [
            "Augmented matrix",
            "The coefficient matrix with the right-hand side attached as an extra column.",
          ],
          ["Pivot", "The leading nonzero entry of a nonzero row in echelon form."],
          [
            "Reduced row echelon form",
            "RREF has leading ones stepping rightward, zeros elsewhere in each pivot column and zero rows last.",
          ],
          [
            "Rank",
            "The number of independent columns, equal to the number of pivots in the coefficient matrix.",
          ],
          ["Null space", "The set of vectors that the matrix sends to zero."],
        ],
        steps: [
          [
            String.raw`\left[\begin{array}{cc|c}1&1&5\\2&3&12\end{array}\right]`,
            "The first two columns track x and y. The divider separates the measured totals.",
          ],
          [
            String.raw`R_2\gets R_2-2R_1`,
            "Subtract twice the first equation from the second. This keeps the same solutions because adding it back undoes the change.",
          ],
          [
            String.raw`\left[\begin{array}{cc|c}1&1&5\\0&1&2\end{array}\right]`,
            "Compute 2 − 2 = 0, 3 − 2 = 1 and 12 − 10 = 2. The second row now says y = 2.",
          ],
          [
            String.raw`R_1\gets R_1-R_2\quad\Longrightarrow\quad\left[\begin{array}{cc|c}1&0&3\\0&1&2\end{array}\right]`,
            "Clear the entry above the second pivot. Each unknown has a pivot, so the coefficient matrix has rank two.",
          ],
          [
            String.raw`(x,y)=(3,2),\quad 3+2=5,\quad 2(3)+3(2)=12`,
            "Read off the solution and test both original constraints.",
          ],
        ],
        why: [
          "What if one row becomes entirely zero?",
          "That equation supplies no further information. A consistent system with a missing variable pivot has a free variable. A row with all zero coefficients and a nonzero right-hand side instead asserts an impossibility.",
        ],
        check: [
          "What if the second equation were 2x + 2y = 10?",
          "Subtracting twice the first row leaves all zeros. Rank is one. Set y = t and x = 5 − t for any real t. The change (−1, 1) lies in the null space.",
        ],
      },
      {
        title: "When can you undo a map?",
        text: "A square matrix can stretch, shear, reflect or flatten a shape. If two distinct inputs collapse onto the same output, no operation on that output can tell which input you had. In two dimensions the area of the transformed unit square detects this collapse.",
        terms: [
          [
            "Determinant",
            "A signed volume scale factor for a square linear map. In the plane this measures signed area scaling.",
          ],
          ["Identity matrix", "The matrix I that leaves every input unchanged."],
          ["Inverse matrix", "A matrix A⁻¹ that undoes A in both orders, giving the identity."],
          ["Singular matrix", "A square matrix with determinant zero and no inverse."],
        ],
        steps: [
          [
            String.raw`A=\begin{pmatrix}1&1\\2&3\end{pmatrix},\qquad\det A=1(3)-1(2)=1`,
            "For a two-by-two matrix multiply along the main diagonal and subtract the other diagonal product.",
          ],
          [
            String.raw`A^{-1}=\frac1{\det A}\begin{pmatrix}3&-1\\-2&1\end{pmatrix}`,
            "For two dimensions swap the diagonal entries and negate the off-diagonal entries. Divide by the nonzero determinant.",
          ],
          [
            String.raw`A^{-1}A=\begin{pmatrix}3-2&3-3\\-2+2&-2+3\end{pmatrix}=I`,
            "Multiply to see why the recipe works. The off-diagonal terms cancel.",
          ],
          [
            String.raw`A^{-1}\binom5{12}=\binom{15-12}{-10+12}=\binom32`,
            "Undo the transformation to recover the solution from the previous chapter.",
          ],
        ],
        why: [
          "Why use row reduction if the inverse exists?",
          "When solving one system, elimination works directly on the given right-hand side. Forming every column of the inverse takes additional work. Elimination can also reveal the cause when a system has no unique solution.",
        ],
        check: [
          "Can the matrix with rows (1, 2) and (2, 4) be inverted?",
          "The determinant is 4 − 4 = 0. Both (0, 0) and (2, −1) map to zero, so an inverse could never recover a unique input.",
        ],
      },
      {
        title: "Find directions that only scale",
        skill: "linear.eigen",
        text: "Stretch the horizontal axis by three and reverse the vertical axis. Most arrows turn. An arrow lying on either axis stays on its original line. Eigenvectors capture those special directions and eigenvalues describe the scaling along them.",
        terms: [
          ["Eigenvector", "A nonzero vector v satisfying Av = λv for a square matrix A."],
          [
            "Eigenvalue",
            "The scalar λ, pronounced lambda, by which its eigenvector is multiplied. Zero is allowed.",
          ],
          [
            "Characteristic polynomial",
            "The polynomial det(λI − A). Its roots give the eigenvalues.",
          ],
        ],
        steps: [
          [
            String.raw`A=\begin{pmatrix}3&0\\0&-1\end{pmatrix},\quad A\binom10=3\binom10,\quad A\binom01=-\binom01`,
            "Read off the two scaling factors from the diagonal. A negative factor reverses the arrow.",
          ],
          [
            String.raw`A\mathbf v=\lambda\mathbf v\iff(\lambda I-A)\mathbf v=\mathbf0`,
            "Move everything to one side. The identity converts scalar multiplication to a matrix operation.",
          ],
          [
            String.raw`\mathbf v\ne\mathbf0\implies\det(\lambda I-A)=0`,
            "An invertible matrix would force v to be zero. We need a singular matrix to allow a nonzero solution.",
          ],
          [
            String.raw`\det\begin{pmatrix}\lambda-3&0\\0&\lambda+1\end{pmatrix}=(\lambda-3)(\lambda+1)=0`,
            "Compute the determinant. A zero product requires at least one zero factor.",
          ],
          [
            String.raw`\lambda=3\quad\text{or}\quad\lambda=-1`,
            "The characteristic equation recovers both axis scales. A practice exercise may use x as the unknown instead of λ.",
          ],
        ],
        why: [
          "Why exclude the zero vector?",
          "Every linear map sends zero to zero. The eigenvector equation with v = 0 would hold for every scalar, giving no information about the map.",
        ],
        check: [
          "What does applying A twice do to (1, 1)?",
          "The first application gives (3, −1), the second gives (9, 1). Each axis scale is squared. Repeated multiplication can quickly amplify one component.",
        ],
      },
      {
        title: "Fit observations by projection",
        skill: "linear.least_squares",
        text: "Two sensors report 3 and 1. We want one constant prediction x for both. The possible predictions (x, x) form a line through the origin. The closest point on that line gives the smallest sum of squared errors.",
        terms: [
          [
            "Design matrix",
            "The matrix of input features, one row per observation and one column per feature.",
          ],
          [
            "Residual",
            "Here the observed value minus the fitted value. State the sign convention when using residuals.",
          ],
          [
            "Orthogonal projection",
            "The closest point in a subspace. The remaining error is perpendicular to every direction in that subspace.",
          ],
          [
            "Normal equations",
            "The least squares conditions AᵀAx = Aᵀb, where Aᵀ interchanges rows and columns.",
          ],
        ],
        steps: [
          [
            String.raw`\mathbf a=(1,1),\quad\mathbf b=(3,1),\quad\mathbf r=\mathbf b-x\mathbf a=(3-x,1-x)`,
            "One design column a repeats the prediction. Subtract it after scaling by x.",
          ],
          [
            String.raw`L(x)=\|\mathbf r\|^2=(3-x)^2+(1-x)^2`,
            "Squaring the length gives both misses a positive cost whenever they are nonzero.",
          ],
          [
            String.raw`L'(x)=-2(3-x)-2(1-x)=-2\mathbf a\cdot\mathbf r`,
            "Apply the chain rule to each square. Each inner expression has derivative −1.",
          ],
          [
            String.raw`\mathbf a\cdot\mathbf r=0\implies(3-x)+(1-x)=0\implies x=2`,
            "Set the slope to zero. The second derivative is four, so this is the unique minimum.",
          ],
          [
            String.raw`\mathbf r=(1,-1),\quad(1,1)\cdot(1,-1)=0`,
            "The residual is perpendicular to the line. Moving along the line adds a second leg to a right triangle, increasing squared distance.",
          ],
        ],
        why: [
          "What if the design column has different entries?",
          "For any nonzero column a, expand a · (b − xa) = 0. The coefficient is (a · b)/(a · a). With multiple columns the residual must be orthogonal to each one. That gives the normal equations.",
        ],
        check: [
          "Project (3, 4) onto the line through (1, 2).",
          "The coefficient is (3 + 8)/(1 + 4) = 11/5. The projection is (11/5, 22/5). The residual (4/5, −2/5) has zero dot product with (1, 2).",
        ],
      },
      {
        title: "Separate direction and stretch with SVD",
        text: "A rectangular matrix can change the number of coordinates. Its singular value decomposition describes what happens along perpendicular input directions. This gives a way to keep the strongest patterns in a data matrix while discarding smaller ones.",
        terms: [
          ["Transpose", "The matrix formed by exchanging rows and columns, written Aᵀ."],
          ["Orthonormal", "A collection of unit vectors with pairwise zero dot products."],
          [
            "Singular value decomposition",
            "SVD expresses A as UΣVᵀ, with orthonormal output and input directions and nonnegative stretch factors.",
          ],
          [
            "Singular values",
            "Nonnegative square roots of the eigenvalues of AᵀA, listed in descending order up to the smaller matrix dimension.",
          ],
        ],
        steps: [
          [
            String.raw`A=\begin{pmatrix}0&2\\3&0\\0&0\end{pmatrix}`,
            "Two input coordinates produce three outputs. The first column points along the second output axis and the second along the first.",
          ],
          [
            String.raw`A^\top A=\begin{pmatrix}9&0\\0&4\end{pmatrix}`,
            "Dot each column with itself and with its neighbour. The squared lengths are nine and four. The cross terms vanish.",
          ],
          [
            String.raw`\sigma_1=\sqrt9=3,\qquad\sigma_2=\sqrt4=2`,
            "Take square roots. The coordinate axes already give orthonormal input directions, so V is the identity.",
          ],
          [
            String.raw`A=\begin{pmatrix}0&1\\1&0\\0&0\end{pmatrix}\begin{pmatrix}3&0\\0&2\end{pmatrix}I_2`,
            "Divide each original column by its stretch to get a unit output direction. This is the reduced SVD. Multiplying the factors recreates A.",
          ],
          [
            String.raw`A_1=\begin{pmatrix}0&0\\3&0\\0&0\end{pmatrix}`,
            "Set the smaller stretch to zero. The rank-one approximation preserves the dominant direction and loses the other entirely.",
          ],
        ],
        why: [
          "How does this help with machine learning?",
          "For a feature matrix with each column centred around its mean, the leading right singular vectors give principal directions of variation. Projecting onto a few of them reduces dimension. A small-variance feature can still matter for prediction, so test the reduced representation on held-out examples.",
        ],
        check: [
          "What are the singular values of the diagonal matrix with entries −5 and 2?",
          "Multiplication by its transpose gives diagonal entries 25 and 4. Take square roots to obtain 5 and 2. The sign reversal is represented by a direction vector.",
        ],
      },
    ],
  },
];
