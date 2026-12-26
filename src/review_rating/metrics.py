"""Measure ratings in the way that ordered stars need, with an interval for each number.

What it does: average miss, agreement, honesty of the chances, and the effect of leaving some texts to a person.
Who calls it: study.py and language_model.py.
What it returns: plain dictionaries of rounded numbers, ready for docs/results.json.

    truth, ratings, products -> one 5x5 table per product -> draw products 1,000 times -> value, low, high
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Sequence accepts lists and tuples without copying them.
from collections.abc import Sequence

# numpy counts and draws thousands of samples at once.
import numpy as np

# The answer record and the array type.
from review_rating.models import Floats, Rating

# The stars of the scale.
from review_rating.records import STARS

# Distance between any two stars, as a 5x5 table.
DISTANCE = np.abs(np.subtract.outer(np.array(STARS), np.array(STARS))).astype(np.float64)
# Number of draws for the intervals; more draws change only the third decimal.
DRAWS = 1000


# Works on many tables at once: the last two axes are truth and prediction.
def mean_miss(tables: Floats) -> Floats:
    """Return the average distance in stars (MAE)."""
    # Each cell counts with its distance.
    return np.asarray((tables * DISTANCE).sum(axis=(-2, -1)) / tables.sum(axis=(-2, -1)))


# Agreement over chance, where a miss by four counts sixteen times a miss by one.
def kappa(tables: Floats) -> Floats:
    """Return Cohen's quadratic weighted kappa."""
    # Square the distance, one of the weights that Cohen (1968) discusses.
    cost = DISTANCE**2
    # Row totals and column totals.
    truth, given = tables.sum(axis=-1), tables.sum(axis=-2)
    # Cost that two independent people with the same totals would have.
    chance = np.einsum("...i,...j,ij->...", truth, given, cost) / tables.sum(axis=(-2, -1))
    # Cost that was observed.
    seen = np.asarray((tables * cost).sum(axis=(-2, -1)))
    # When both always give the same single star there is no disagreement to explain.
    return np.asarray(1 - np.divide(seen, chance, out=np.zeros_like(seen), where=chance > 0))


# Rows of one product are alike, so whole products are drawn, not single rows.
def score(truth: Sequence[int], given: Sequence[int], products: Sequence[int]) -> dict[str, float]:
    """Return MAE and kappa, each with a 95% interval."""
    # Give each product a row number.
    names, place = np.unique(np.array(products), return_inverse=True)
    # One table of counts per product.
    tables = np.zeros((len(names), 5, 5))
    # Each review adds one to its cell.
    np.add.at(tables, (place, np.array(truth) - 1, np.array(given) - 1), 1)
    # A fixed seed gives the same interval in every run.
    draw = np.random.default_rng(7)
    # How often each product appears in each draw.
    times = draw.multinomial(len(names), np.full(len(names), 1 / len(names)), size=DRAWS)
    # Sum the tables of the drawn products.
    drawn = np.einsum("dp,pij->dij", times.astype(np.float64), tables)
    # The result is one flat dictionary.
    result: dict[str, float] = {"reviews": len(truth), "products": len(names)}
    # Both measures follow the same three steps.
    for name, measure in (("mae", mean_miss), ("kappa", kappa)):
        # The value on all the data.
        result[name] = round(float(measure(tables.sum(axis=0))), 3)
        # The middle 95% of the draws.
        low, high = np.percentile(measure(drawn), [2.5, 97.5])
        # Three decimals are more than the interval deserves, and enough to compare runs.
        result |= {f"{name}_low": round(float(low), 3), f"{name}_high": round(float(high), 3)}
    # Ready for JSON.
    return result


# Two intervals can overlap while one model is better on the same texts, so the pair is compared directly.
def gain(truth: Sequence[int], old: Sequence[int], new: Sequence[int], products: Sequence[int]) -> dict[str, float]:
    """Return how many stars the new answers save per text, with a 95% interval over products."""
    # Above zero where the new answer is closer to the truth.
    saved = np.abs(np.array(old) - np.array(truth)) - np.abs(np.array(new) - np.array(truth))
    # Give each product a row number.
    names, place = np.unique(np.array(products), return_inverse=True)
    # Stars saved and texts per product.
    sums, sizes = np.bincount(place, saved), np.bincount(place)
    # The same fixed draw as in score().
    times = np.random.default_rng(7).multinomial(len(names), np.full(len(names), 1 / len(names)), size=DRAWS)
    # The middle 95% of the draws.
    low, high = np.percentile((times @ sums) / (times @ sizes), [2.5, 97.5])
    # An interval that contains zero means "not proved".
    return {"stars": round(float(saved.mean()), 3), "low": round(float(low), 3), "high": round(float(high), 3)}


# A model that says 80% should be right 80 times in 100.
def reliability(truth: Sequence[int], ratings: Sequence[Rating], groups: int = 5) -> dict[str, object]:
    """Compare the promised chance of the given star with how often it was right."""
    # What the model promised for its own answer.
    promised = np.array([rating.chances[rating.stars - 1] for rating in ratings])
    # What happened: one for right, zero for wrong.
    right = np.array([float(rating.stars == star) for rating, star in zip(ratings, truth, strict=True)])
    # Groups of equal size, from least to most sure.
    parts = [part for part in np.array_split(np.argsort(promised, kind="stable"), groups) if len(part)]
    # One pair per group: promised and observed.
    points = [(float(promised[part].mean()), float(right[part].mean())) for part in parts]
    # The average gap, weighted by group size, is the expected calibration error.
    gap = sum(len(part) * abs(said - was) for part, (said, was) in zip(parts, points, strict=True)) / len(truth)
    # The points draw the curve and the gap sums it up.
    return {"points": [[round(said, 3), round(was, 3)] for said, was in points], "gap": round(gap, 3)}


# The rule in one place: the study, the command line and the page must agree.
def answers(rating: Rating, limit: float) -> bool:
    """Say whether the model should answer, or leave the text to a person."""
    # No known word means that the answer would be the average, dressed as a prediction.
    return rating.known > 0 and rating.expected_error <= limit


# Leaving the hardest texts to a person should make the rest better, or the doubt is useless.
def abstention(truth: Sequence[int], ratings: Sequence[Rating], limit: float) -> dict[str, float]:
    """Return the share answered and the average miss on both sides of the rule."""
    # Distance between answer and truth for each text.
    miss = np.array([float(abs(rating.stars - star)) for rating, star in zip(ratings, truth, strict=True)])
    # True where the model answers.
    kept = np.array([answers(rating, limit) for rating in ratings])
    # A side without texts has no average, so zero stands for "none".
    sides = {"mae_answered": miss[kept], "mae_left": miss[~kept]}
    # Round each average.
    result = {name: round(float(side.mean()), 3) if len(side) else 0.0 for name, side in sides.items()}
    # The share of texts that need no person.
    return {"answered": round(float(kept.mean()), 3), **result}


# The limit is chosen on data that is neither training nor test.
def limit_for(ratings: Sequence[Rating], share: float = 0.8) -> float:
    """Return the expected miss that keeps a given share of the texts."""
    # The share is a business choice: how many texts can people read?
    return round(float(np.quantile([rating.expected_error for rating in ratings], share)), 4)
