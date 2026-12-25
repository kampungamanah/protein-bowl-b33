[![make.fun](https://make.fun/badge/u-bryanphan-one-bowl-five-minutes-best-high-protein-88478700.svg)](https://make.fun/bounty/u-bryanphan-one-bowl-five-minutes-best-high-protein-88478700) [![rank](https://make.fun/badge/u-bryanphan-one-bowl-five-minutes-best-high-protein-88478700/kampungamanah/protein-bowl-b33/rank.svg)](https://make.fun/bounty/u-bryanphan-one-bowl-five-minutes-best-high-protein-88478700) [![reward](https://make.fun/badge/u-bryanphan-one-bowl-five-minutes-best-high-protein-88478700/kampungamanah/protein-bowl-b33/reward.svg)](https://make.fun/bounty/u-bryanphan-one-bowl-five-minutes-best-high-protein-88478700)

# One Bowl, Five Minutes — Best High-Protein Snack Bowl

One vivid plain-text recipe line (max 180 characters) for the best
5-minute high-protein snack bowl from simple everyday ingredients.
Twelve original candidate bowls are drafted and scored in-program;
the winner is verified against a per-100g protein table before it is
written to `/output/entry.txt`.

## Winning line (173 characters)

> Whisk 200g Greek yogurt, 30g whey, 1 tbsp peanut butter, 100g cottage cheese, 1 banana, 10g chia in 4 min: 60g protein, thick, cold peanut-banana pudding with a chia crunch.

- 173 / 180 characters
- 6 quantified ingredients (grams, spoon, count)
- 4 minutes stated (≤ 5)
- 60g protein claimed

## Protein math (verified in code)

| Ingredient | Amount | Protein / 100g | Protein |
| --- | ---: | ---: | ---: |
| Greek yogurt | 200g | 10.0g | 20.00g |
| Whey powder | 30g | 80.0g | 24.00g |
| Peanut butter | 1 tbsp (16g) | 25.0g | 4.00g |
| Cottage cheese | 100g | 11.0g | 11.00g |
| Banana | 1 (120g) | 1.1g | 1.32g |
| Chia seeds | 10g | 17.0g | 1.70g |
| **Computed total** | | | **62.02g** |
| **Claimed in line** | | | **60g** |

Drift 3.3% — inside the 15% plausibility assert.

## Scoring

Each of the 12 candidates is scored on protein density (computed grams
per minute), total computed protein, number of quantified ingredients,
vivid texture/flavour markers, use of the 180-character space, and a
time penalty. The full ranked table (score, chars, computed vs claimed
protein, minutes, quantified count, vivid count) is printed on every
run, and asserts enforce: winner ≤180 chars and ≥150 chars, ≥5
quantified ingredients, minutes ≤5 and stated, protein grams stated
and within 15% of computed, ≥2 vivid markers; every candidate ≤180
chars, ≤5 minutes, ≥5 quantified ingredients.

## Run

```sh
python3 main.py
```

Stdlib only. Prints the ranked candidates and `WINNER: ...`, writes
the winning line to `/output/entry.txt`, exits 0.
