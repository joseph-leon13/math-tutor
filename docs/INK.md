# Reading ink

The notebook saves each change to IndexedDB before sending a crop. Spark reads
the edited line on pen lift. Desktop waits for **Check my work**. The line picker
lets you return to an earlier line and request a reading. For best results, leave
space between lines. Tall fractions, overlapping rows and stray marks can confuse
the grouping. The original strokes stay on the page.

Review the formula in **Ink read as**. Use **Fix reading** to edit the LaTeX.
Only **Confirm & check** submits that line to SymPy for the problem on the card.
The example steps in the tutor column are static. Edits in the reading bar are
temporary and do not rewrite the ink.

## API

`POST /api/v1/ink` takes the same `problem` object as `/check` and
`image_base64`, a single PNG crop in plain base64 without a URI prefix.
The maximum is 4 MiB of encoded text and 2048 pixels per side. The route checks
the PNG signature, dimensions, chunk framing and checksums. Image decoding runs
on the OCR host.

The response contains `raw_latex`, `normalized_latex`, `backend_id`,
`confidence`, `flags` and `needs_confirmation`. Confidence is the geometric
mean of token probabilities and is null if scores are unavailable. It does
not estimate the chance that the whole formula is right. Both local servers
returned token log probabilities with `logprobs=true` and `top_logprobs=1`.

An unprimed function label on a differentiation problem or an accented
label raises `prime_risk` and sets `needs_confirmation`. This triggers an
extra warning even at high confidence. A genuinely unprimed label can trigger
it too. The normalizer never supplies a prime or guesses a radical's scope.

## Handwriting baseline

Run `python3 ops/ink_eval.py` with the backend on port 8765. It reads
`backend/data/ink-eval/labels.json`, a list of PNG filename and expected
LaTeX pairs, and reports the answering host for each crop. The labels use
ASCII apostrophes for primes. Keep the original strokes, hand-selected PNGs
and labels in that git-ignored directory. The script only contacts the local
API and never changes routing.

The six hand-labeled lines from 2026-12-18 include three primed labels. Crops
were exported with the notebook renderer before tuning line grouping. They
exclude stray marks to the right. This measures OCR on isolated lines.

| OCR host | Exact after cleanup | Allowing equivalent prime spelling | Lost primes |
| -------- | ------------------- | ---------------------------------- | ----------- |
| Spark    | 2/6                 | 5/6                                | 0/3         |
| Desktop  | 4/6                 | 5/6                                | 0/3         |

Only the second metric folds explicit `^{\prime}` or `′` into `'`. Both
servers read the handwritten square root as `v` at about 94% token confidence.
Both dropped the prime on the separate rendered smoke-test image. The small
handwritten sample cannot establish a general error rate.

During the live failover check the Spark OCR container stopped, Desktop
answered all six requests and the tutor stayed on Spark. After the container
restarted, health returned both active roles to Spark.

## Comparing readings

After the original six-crop baseline, the local tutor vision models were tested as independent transcribers. On the handwritten radical, the primary tutor also returned a V. The desktop tutor returned the square root correctly, but changed 3x to 5x on the quadratic crop. The first reading remains the default.

The bar flags a possible v-shaped radical and asks you to check root and fraction grouping. Use **Second reading** for an uncertain line. `POST /api/v1/ink/alternatives` sends just the image and a transcription instruction through the gateway. The router prefers an eligible alternate tutor, falling back to the active tutor when it is the only one available. The request does not switch the current problem's active host. A second reading has no reported token confidence. **Use second reading** copies the transcription to the editable field. Only **Confirm & check** submits it.

For a stacked fraction split across rows, use **Group whole page** and tap Check. In Labs the whole page is always grouped and reading is manual. Highlight strokes are excluded. Keep one answer per page in that mode.
