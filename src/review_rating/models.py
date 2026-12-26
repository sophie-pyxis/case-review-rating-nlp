"""Predict stars from text: a constant, and one score cut by four thresholds.

What it does: trains the simple model of this case and explains each of its answers word by word.
Who calls it: study.py, app.py, language_model.py (which reuses the thresholds) and the tests.
What it returns: a `Rating` per text: stars, chance of each star, expected error and known share.

    text -> terms -> TF-IDF weights x learned pushes -> score on a line
                                                           |
              1 star | 2 stars | 3 stars | 4 stars | 5 stars   (four thresholds cut the line)
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# json stores the model in a format that the browser can read.
import json

# log gives the TF-IDF weights without an array.
import math

# Counter counts the terms of one text.
from collections import Counter

# Sequence accepts lists and tuples without copying them.
from collections.abc import Sequence

# Frozen records make a trained model safe to share.
from dataclasses import dataclass

# numpy does the arithmetic on many texts at once.
import numpy as np

# Precise names for arrays of floats.
from numpy.typing import NDArray

# The optimiser finds the pushes and the thresholds.
from scipy.optimize import minimize

# A sparse table stores only the words that appear.
from scipy.sparse import csr_matrix

# expit is the logistic curve, safe for very large numbers.
from scipy.special import expit

# The scale and the named error.
from review_rating.records import STARS, ReviewError

# The same cutting of words for training, prediction and browser.
from review_rating.words import terms

# A short name for the arrays used everywhere below.
type Floats = NDArray[np.float64]


# Everything that a person needs to judge one answer.
@dataclass(frozen=True)
class Rating:
    """The answer for one text."""

    # The middle of the distribution: it makes the average miss as small as possible.
    stars: int
    # Chance of one, two, three, four and five stars.
    chances: tuple[float, ...]
    # Average miss that the model itself expects, in stars.
    expected_error: float
    # Share of the words that were seen in training.
    known: float


# The middle star, and not the most likely one, is right when a miss costs its distance.
def summarise(chances: Floats, known: float) -> Rating:
    """Turn the chances of one text into a rating."""
    # The first star where the running total reaches one half.
    stars = int(np.searchsorted(np.cumsum(chances), 0.5)) + 1
    # Rounding can leave the total a hair under one half at the last star.
    stars = min(stars, STARS[-1])
    # Distance from the answer to each star, weighted by its chance.
    error = float(np.abs(np.array(STARS) - stars) @ chances)
    # Plain numbers travel to JSON without surprises.
    return Rating(stars, tuple(float(chance) for chance in chances), error, known)


# One number per text and four cuts: stars are ordered, and the model knows it.
@dataclass(frozen=True)
class Thresholds:
    """Turns a score into the chance of each star."""

    # Four rising cuts between the five stars.
    cuts: tuple[float, ...]

    # The proportional odds model of McCullagh (1980).
    def chances(self, scores: Floats) -> Floats:
        """Return one row per score and one column per star."""
        # Chance of "at most k stars" for k from one to four.
        below = expit(np.array(self.cuts)[None, :] - scores[:, None])
        # "At most five" is certain, and "less than one" is impossible.
        edges = np.hstack([np.zeros((len(scores), 1)), below, np.ones((len(scores), 1))])
        # The difference of two neighbours is the chance of one star.
        return np.asarray(np.diff(edges, axis=1))


# The same training serves words and language model vectors, so the comparison is fair.
def fit_thresholds(table: csr_matrix | Floats, answers: Sequence[int], strength: float) -> tuple[Floats, Thresholds]:
    """Learn one push per column and the four cuts."""
    # Stars as numbers from one to five.
    truth = np.array(answers)
    # Without two different answers there is nothing to separate.
    if len(set(answers)) < 2:
        # Say it in words instead of returning a model that always agrees.
        raise ReviewError("training needs at least two different star values")
    # Rows and columns of the table.
    rows, columns = table.shape

    # The optimiser asks for the loss and its slope at each step.
    def loss(values: Floats) -> tuple[float, Floats]:
        """Return the penalty of a guess and the direction that makes it worse."""
        # The first part of the vector holds the pushes.
        pushes = values[:columns]
        # The first cut is free; the other three are positive gaps, so the cuts stay in order.
        gaps = np.concatenate([values[columns : columns + 1], np.exp(values[columns + 1 :])])
        # Outer edges far away stand for "always" and "never"; the running total turns gaps into cuts.
        edges = np.concatenate([[-np.inf], np.cumsum(gaps), [np.inf]])
        # One score per text.
        scores = np.asarray(table @ pushes).ravel()
        # The curve at the cut above and under the true star.
        above, under = expit(edges[truth] - scores), expit(edges[truth - 1] - scores)
        # Chance given to the true star, never exactly zero.
        chance = np.maximum(above - under, 1e-12)
        # Slope of the curve at both cuts, relative to that chance.
        slope_above, slope_under = above * (1 - above) / chance, under * (1 - under) / chance
        # How the loss changes with each score.
        by_score = (slope_above - slope_under) / rows
        # The cut above the true star wants to go up; six places leave room for the outer edges.
        by_cut = -np.bincount(truth, slope_above, minlength=6) / rows
        # The cut under the true star wants to go down.
        by_cut += np.bincount(truth - 1, slope_under, minlength=6) / rows
        # A gap moves its own cut and all the cuts above it.
        by_gap = np.cumsum(by_cut[1:5][::-1])[::-1] * np.concatenate([[1.0], gaps[1:]])
        # The penalty keeps rare words from getting huge pushes.
        total = -float(np.log(chance).mean()) + 0.5 * strength * float(pushes @ pushes)
        # Slope for the pushes, with the penalty.
        by_push = np.asarray(table.T @ by_score).ravel() + strength * pushes
        # One vector, in the same order as the input.
        return total, np.concatenate([by_push, by_gap])

    # Start with no pushes and evenly spaced cuts.
    start = np.concatenate([np.zeros(columns), [-1.5, 0.0, 0.0, 0.0]])
    # The loss has one lowest point, so a tight tolerance gives nearly the same answer on every machine.
    # L-BFGS needs little memory for thousands of words.
    found = minimize(loss, start, jac=True, method="L-BFGS-B", options={"maxiter": 2000, "ftol": 1e-12, "gtol": 1e-7})
    # Rebuild the cuts from the best gaps.
    cuts = np.cumsum(np.concatenate([found.x[columns : columns + 1], np.exp(found.x[columns + 1 :])]))
    # Pushes for the table, and the cuts as plain numbers.
    return np.asarray(found.x[:columns]), Thresholds(tuple(float(cut) for cut in cuts))


# The bar that every other model has to beat.
@dataclass(frozen=True)
class Constant:
    """Always gives the same stars, without reading."""

    # Chance of each star in the training data.
    chances: tuple[float, ...]

    # Learning means counting.
    @classmethod
    def fit(cls, answers: Sequence[int]) -> Constant:
        """Count the stars of the training data."""
        # One count per star, in order.
        counts = Counter(answers)
        # Shares add up to one.
        return cls(tuple(counts[star] / len(answers) for star in STARS))

    # The middle star is the constant with the smallest average miss; the most common star is not.
    def rate(self, batch: Sequence[str]) -> list[Rating]:
        """Return the same rating for every text."""
        # One rating is enough for all.
        return [summarise(np.array(self.chances), 0.0)] * len(batch)


# The simple model: small, fast, and every answer can be explained.
@dataclass(frozen=True)
class WordModel:
    """Adds the pushes of the known words and cuts the sum into stars."""

    # Rarity of each term: a word that is everywhere says little.
    rarity: dict[str, float]
    # Learned push of each term: up when positive, down when negative.
    push: dict[str, float]
    # The four cuts on the line.
    thresholds: Thresholds

    # Training needs texts and stars, and nothing else fits through the signature.
    @classmethod
    def fit(cls, batch: Sequence[str], answers: Sequence[int], strength: float = 3e-4, fewest: int = 3) -> WordModel:
        """Learn the terms, their pushes and the cuts."""
        # In how many texts each term appears.
        spread = Counter(term for text in batch for term in set(terms(text)))
        # A term seen once or twice cannot be judged; sorting keeps the order stable.
        kept = sorted(term for term, count in spread.items() if count >= fewest)
        # An empty list would give a model with no words.
        if not kept:
            # The usual cause is a very small training set.
            raise ReviewError(f"no term appears in {fewest} texts: give more reviews")
        # The usual smoothed formula, so no division by zero is possible.
        rarity = {term: math.log((1 + len(batch)) / (1 + spread[term])) + 1 for term in kept}
        # The column of each term.
        place = {term: column for column, term in enumerate(kept)}
        # One small dictionary per text.
        weights = [weigh(text, rarity) for text in batch]
        # Where each row ends in the two lists below.
        ends = np.cumsum([0, *(len(row) for row in weights)])
        # The column of each value.
        columns = [place[term] for row in weights for term in row]
        # The values themselves, in the same order.
        values = [value for row in weights for value in row.values()]
        # The table with one row per text.
        table = csr_matrix((values, columns, ends), shape=(len(batch), len(kept)))
        # Learn pushes and cuts together.
        pushes, thresholds = fit_thresholds(table, answers, strength)
        # Dictionaries are slower than arrays but can be read, exported and explained.
        return cls(rarity, dict(zip(kept, pushes.tolist(), strict=True)), thresholds)

    # The parts of the sum are the explanation, so no second method has to guess them.
    def pushes(self, text: str) -> dict[str, float]:
        """Return how far each known term moves the score."""
        # Weight in this text times the learned push.
        return {term: weight * self.push[term] for term, weight in weigh(text, self.rarity).items()}

    # Many texts share one call, so the curve is computed once.
    def rate(self, batch: Sequence[str]) -> list[Rating]:
        """Rate each text."""
        # The score is the sum of the pushes; a text without known terms gets zero.
        scores = np.array([math.fsum(self.pushes(text).values()) for text in batch], dtype=np.float64)
        # One row of chances per text.
        rows = self.thresholds.chances(scores)
        # Add the share of known words to each answer.
        return [summarise(row, self.known(text)) for row, text in zip(rows, batch, strict=True)]

    # An answer built on no known word is only the average of the training data.
    def known(self, text: str) -> float:
        """Return the share of single words that the model has seen."""
        # Pairs are left out, because a new pair of known words is normal.
        words = [term for term in terms(text) if " " not in term]
        # An empty text knows nothing.
        return sum(word in self.push for word in words) / len(words) if words else 0.0

    # Rounded numbers keep the page small.
    def export(self) -> str:
        """Return the model as JSON for the browser."""
        # Rarity and push side by side, by term.
        table = {term: [round(self.rarity[term], 4), round(push, 4)] for term, push in self.push.items()}
        # The cuts need the same precision.
        cuts = [round(cut, 4) for cut in self.thresholds.cuts]
        # No spaces, because nobody reads this file by eye.
        return json.dumps({"cuts": cuts, "terms": table}, separators=(",", ":"))

    # The Python side of the browser test loads the same rounded numbers.
    @classmethod
    def load(cls, exported: str) -> WordModel:
        """Read a model written by export()."""
        # The two parts of the file.
        content = json.loads(exported)
        # The first number of each pair is the rarity.
        rarity = {term: pair[0] for term, pair in content["terms"].items()}
        # The second number of each pair is the push.
        push = {term: pair[1] for term, pair in content["terms"].items()}
        # The same class, so the same code gives the answers.
        return cls(rarity, push, Thresholds(tuple(content["cuts"])))


# A long text must not win only because it is long.
def weigh(text: str, rarity: dict[str, float]) -> dict[str, float]:
    """Return the TF-IDF weight of each known term of a text."""
    # Count only the terms of the model.
    counts = Counter(term for term in terms(text) if term in rarity)
    # The logarithm softens repeated words.
    raw = {term: (1 + math.log(count)) * rarity[term] for term, count in counts.items()}
    # Length of the vector; one avoids a division by zero for an unknown text.
    length = math.sqrt(math.fsum(value * value for value in raw.values())) or 1.0
    # Every text ends with length one.
    return {term: value / length for term, value in raw.items()}
