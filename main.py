#!/usr/bin/env python3
"""One bowl, five minutes: draft, score, and verify high-protein snack bowls.

Stdlib only. Every candidate is an original one-line recipe (<=180 chars).
Protein claims are checked against a small per-100g protein table; the
winner must claim within 15% of the computed total.
"""
import os
import re

# Protein grams per 100 g of ingredient (typical label values).
PROTEIN_PER_100G = {
    "greek_yogurt": 10.0,
    "whey_powder": 80.0,
    "peanut_butter": 25.0,
    "cottage_cheese": 11.0,
    "banana": 1.1,       # one banana counted as 120 g
    "chia_seeds": 17.0,
    "rolled_oats": 13.0,
    "milk": 3.3,
    "egg": 13.0,         # one egg counted as 50 g
    "tuna": 26.0,
    "hummus": 8.0,
    "cheddar": 25.0,
    "tofu": 8.0,
    "edamame": 11.0,
    "cooked_chicken": 31.0,
    "skyr": 11.0,
    "almonds": 21.0,
    "honey": 0.3,
    "cucumber": 0.7,
    "tomato": 0.9,
    "sweetcorn": 3.2,
    "black_beans": 9.0,
    "feta": 14.0,
    "olive_oil": 0.0,
    "lemon_juice": 0.4,
    "hot_sauce": 0.5,
    "soy_sauce": 8.0,
    "sesame_seeds": 18.0,
    "berries": 0.7,
    "granola": 10.0,
    "cinnamon": 4.0,
    "rice_cakes": 7.0,
    "sardines": 25.0,
    "mayo": 1.0,
    "mustard": 4.0,
    "pickles": 0.5,
    "apple": 0.3,
    "cocoa_powder": 20.0,
    "raisins": 3.0,
}

VIVID_MARKERS = [
    "thick", "cold", "crunch", "silky", "tangy", "creamy", "crisp",
    "warm", "spicy", "salty", "sweet", "fudgy", "bright", "zesty",
    "chewy", "melty", "smoky", "nutty", "fresh", "glossy",
]

# Each candidate: line, [(ingredient_key, grams), ...], claimed protein g,
# minutes. Quantities in the line are grams / spoons / counts; grams here
# are the edible-weight equivalents used for the protein math
# (1 tbsp peanut butter = 16 g, 1 banana = 120 g, 1 egg = 50 g,
#  1 tbsp chia = 12 g, 1 tsp honey = 7 g, 1 tsp oil = 5 g).
CANDIDATES = [
    {
        "line": "Whisk 200g Greek yogurt, 30g whey, 1 tbsp peanut butter, 100g cottage cheese, 1 banana, 10g chia in 4 min: 60g protein, thick, cold peanut-banana pudding with a chia crunch.",
        "ingredients": [("greek_yogurt", 200), ("whey_powder", 30),
                        ("peanut_butter", 16), ("cottage_cheese", 100),
                        ("banana", 120), ("chia_seeds", 10)],
        "claimed_protein": 60, "minutes": 4,
    },
    {
        "line": "Stir 170g skyr, 25g whey, 40g oats, 100g berries, 15g almonds, 1 tsp honey in 3 min: 44g protein, creamy, tangy, chewy oat bowl with a nutty crunch.",
        "ingredients": [("skyr", 170), ("whey_powder", 25),
                        ("rolled_oats", 40), ("berries", 100),
                        ("almonds", 15), ("honey", 7)],
        "claimed_protein": 44, "minutes": 3,
    },
    {
        "line": "Mash 145g tuna, 2 eggs, 1 tbsp mayo, 1 tsp mustard, 50g pickles, 2 rice cakes in 5 min: 52g protein, salty, creamy tuna salad piled on a crisp crunch.",
        "ingredients": [("tuna", 145), ("egg", 100), ("mayo", 15),
                        ("mustard", 5), ("pickles", 50), ("rice_cakes", 18)],
        "claimed_protein": 52, "minutes": 5,
    },
    {
        "line": "Blend 200g cottage cheese, 30g whey, 10g cocoa, 1 banana, 15g peanut butter, 1 tsp honey in 4 min: 54g protein, silky, cold, fudgy chocolate pudding.",
        "ingredients": [("cottage_cheese", 200), ("whey_powder", 30),
                        ("cocoa_powder", 10), ("banana", 120),
                        ("peanut_butter", 15), ("honey", 7)],
        "claimed_protein": 54, "minutes": 4,
    },
    {
        "line": "Toss 150g cooked chicken, 100g edamame, 1 tbsp soy sauce, 5g sesame, 100g cucumber, 1 tsp hot sauce in 4 min: 58g protein, warm, salty, spicy crunch.",
        "ingredients": [("cooked_chicken", 150), ("edamame", 100),
                        ("soy_sauce", 15), ("sesame_seeds", 5),
                        ("cucumber", 100), ("hot_sauce", 5)],
        "claimed_protein": 58, "minutes": 4,
    },
    {
        "line": "Crumble 200g tofu, 100g edamame, 1 tbsp soy sauce, 5g sesame, 1 tsp hot sauce, 80g sweetcorn in 5 min: 31g protein, warm, spicy, chewy savoury scramble.",
        "ingredients": [("tofu", 200), ("edamame", 100),
                        ("soy_sauce", 15), ("sesame_seeds", 5),
                        ("hot_sauce", 5), ("sweetcorn", 80)],
        "claimed_protein": 31, "minutes": 5,
    },
    {
        "line": "Layer 200g Greek yogurt, 40g granola, 100g berries, 15g almonds, 1 tsp honey, 1 tsp cinnamon in 3 min: 28g protein, thick, cold, sweet berry crunch.",
        "ingredients": [("greek_yogurt", 200), ("granola", 40),
                        ("berries", 100), ("almonds", 15),
                        ("honey", 7), ("cinnamon", 2)],
        "claimed_protein": 28, "minutes": 3,
    },
    {
        "line": "Whisk 3 eggs, 50g cheddar, 100g cottage cheese, 80g tomato, 1 tsp hot sauce, 1 tsp olive oil in 5 min: 43g protein, warm, melty, spicy egg scramble bowl.",
        "ingredients": [("egg", 150), ("cheddar", 50),
                        ("cottage_cheese", 100), ("tomato", 80),
                        ("hot_sauce", 5), ("olive_oil", 5)],
        "claimed_protein": 43, "minutes": 5,
    },
    {
        "line": "Spoon 150g hummus, 2 eggs, 50g feta, 100g cucumber, 80g tomato, 1 tsp lemon juice in 4 min: 33g protein, creamy, bright, salty Mediterranean bowl.",
        "ingredients": [("hummus", 150), ("egg", 100), ("feta", 50),
                        ("cucumber", 100), ("tomato", 80),
                        ("lemon_juice", 5)],
        "claimed_protein": 33, "minutes": 4,
    },
    {
        "line": "Mash 200g black beans, 50g cheddar, 80g sweetcorn, 1 tsp hot sauce, 50g tomato, 100g Greek yogurt in 5 min: 41g protein, warm, smoky, creamy bean bowl.",
        "ingredients": [("black_beans", 200), ("cheddar", 50),
                        ("sweetcorn", 80), ("hot_sauce", 5),
                        ("tomato", 50), ("greek_yogurt", 100)],
        "claimed_protein": 41, "minutes": 5,
    },
    {
        "line": "Flake 120g sardines, 2 eggs, 1 tbsp mayo, 1 tsp mustard, 50g pickles, 1 tsp lemon juice in 4 min: 44g protein, salty, zesty, creamy fish salad bowl.",
        "ingredients": [("sardines", 120), ("egg", 100), ("mayo", 15),
                        ("mustard", 5), ("pickles", 50),
                        ("lemon_juice", 5)],
        "claimed_protein": 44, "minutes": 4,
    },
    {
        "line": "Stir 200ml milk, 40g oats, 30g whey, 15g peanut butter, 1 apple, 10g raisins in 3 min: 39g protein, thick, sweet, nutty apple-pie oat bowl, chewy.",
        "ingredients": [("milk", 200), ("rolled_oats", 40),
                        ("whey_powder", 30), ("peanut_butter", 15),
                        ("apple", 150), ("raisins", 10)],
        "claimed_protein": 39, "minutes": 3,
    },
]

QUANTITY_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s?(?:g|ml|tbsp|tsp)\b|\b\d+\s+(?:banana|eggs?|apple|rice cakes)\b"
)


def computed_protein(candidate):
    return sum(PROTEIN_PER_100G[key] * grams / 100.0
               for key, grams in candidate["ingredients"])


def quantified_count(candidate):
    # Exclude the "NNg protein" claim itself; count ingredient amounts only.
    line = re.sub(r"\b\d+g protein\b", "", candidate["line"])
    return len(QUANTITY_RE.findall(line))


def vivid_count(candidate):
    low = candidate["line"].lower()
    return sum(1 for word in VIVID_MARKERS if word in low)


def score(candidate):
    """Protein density first, then quantified depth, speed, vividness."""
    protein = computed_protein(candidate)
    density = protein / candidate["minutes"]          # g protein per minute
    return (
        density * 10
        + protein * 1.5
        + quantified_count(candidate) * 4
        + vivid_count(candidate) * 3
        + min(len(candidate["line"]), 180) / 20.0     # use the space
        - candidate["minutes"] * 2
    )


def main():
    assert len(CANDIDATES) >= 10, "need at least 10 candidates"
    ranked = sorted(CANDIDATES, key=score, reverse=True)

    print(f"Candidates drafted: {len(CANDIDATES)}")
    print(f"{'#':>2} {'score':>7} {'chars':>5} {'prot_calc':>9} "
          f"{'claim':>5} {'min':>3} {'quant':>5} {'vivid':>5}  line")
    for i, cand in enumerate(ranked, 1):
        print(f"{i:>2} {score(cand):7.1f} {len(cand['line']):5d} "
              f"{computed_protein(cand):9.1f} {cand['claimed_protein']:5d} "
              f"{cand['minutes']:3d} {quantified_count(cand):5d} "
              f"{vivid_count(cand):5d}  {cand['line']}")

    winner = ranked[0]
    line = winner["line"]
    calc = computed_protein(winner)

    # --- Winner gates -------------------------------------------------
    assert len(line) <= 180, f"line too long: {len(line)} chars"
    assert 150 <= len(line) <= 180, f"use the space: {len(line)} chars"
    assert quantified_count(winner) >= 5, "need >=5 quantified ingredients"
    assert winner["minutes"] <= 5, "must take <=5 minutes"
    assert f"{winner['minutes']} min" in line, "minutes must be stated"
    assert f"{winner['claimed_protein']}g protein" in line, \
        "protein grams must be stated"
    drift = abs(winner["claimed_protein"] - calc) / calc
    assert drift <= 0.15, \
        f"protein claim implausible: claimed {winner['claimed_protein']}g " \
        f"vs computed {calc:.1f}g ({drift:.1%} drift)"
    assert vivid_count(winner) >= 2, "need a vivid texture/flavour turn"
    # Every candidate must at least respect the brief cap and clock.
    for cand in CANDIDATES:
        assert len(cand["line"]) <= 180, cand["line"]
        assert cand["minutes"] <= 5, cand["line"]
        assert quantified_count(cand) >= 5, cand["line"]

    print()
    print("Winner protein math:")
    for key, grams in winner["ingredients"]:
        print(f"  {key:<16} {grams:>4}g x {PROTEIN_PER_100G[key]:5.1f}g/100g"
              f" = {PROTEIN_PER_100G[key] * grams / 100.0:5.2f}g")
    print(f"  computed total = {calc:.2f}g, claimed = "
          f"{winner['claimed_protein']}g, drift = {drift:.1%} (<=15% OK)")
    print(f"Winner: {len(line)} chars, {quantified_count(winner)} "
          f"quantified ingredients, {winner['minutes']} min, "
          f"{vivid_count(winner)} vivid markers")

    out_path = "/output/entry.txt"
    try:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "output", "entry.txt")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(line + "\n")
    print(f"Wrote winner to {out_path}")
    print(f"WINNER: {line}")


if __name__ == "__main__":
    main()
