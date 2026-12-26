"""Run every experiment of this case and write docs/results.json.

What it does: measures how the score falls when the data gets harder, and where the errors are.
Who calls it: `python tasks.py demo`; the tests call single experiments.
What it returns: one dictionary; the same input always gives the same numbers.

    generator (8 levels) --+                    +-> ladder, leaks, transfer, labels
                           +-> split -> models -+-> calibration, groups, abstention
    public sample ---------+                    +-> docs/results.json -> figures, page, README test
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# json writes the results.
import json

# Counter counts the reviews of each product.
from collections import Counter

# Callable describes the tests that put a review in a group.
from collections.abc import Callable, Sequence

# replace makes a changed copy of a frozen record.
from dataclasses import replace

# Paths work the same on all systems.
from pathlib import Path

# The synthetic data and its levels.
from review_rating.generator import Level, write_reviews

# The measures and the abstention rule.
from review_rating.metrics import abstention, gain, limit_for, reliability, score

# The two models that need no download.
from review_rating.models import Constant, Rating, WordModel

# The real reviews.
from review_rating.public import read_reviews

# The record and its two readers.
from review_rating.records import Review, stars, texts

# The honest split and the flattering one.
from review_rating.split import at_random, by_product

# Words are needed to detect negation and short forms.
from review_rating.words import plain, terms

# The file that figures, page and README all read.
RESULTS = Path(__file__).resolve().parents[2] / "docs" / "results.json"
# Two small models for the simulator; the page reads this file.
SIMULATOR = RESULTS.parent / "site" / "models.json"
# Penalties to choose from; the choice never sees the test side.
STRENGTHS = (3e-5, 1e-4, 3e-4, 1e-3)
# Words that turn a meaning in Portuguese, after accents are removed.
NEGATIONS = {"nao", "n", "nunca", "nem", "nada", "sem", "jamais"}
# Short forms that people type on a phone.
SHORT = {"vc", "vcs", "mto", "mt", "pq", "q", "tb", "tbm", "td", "blz", "pra", "ta", "to", "n", "dms", "msm", "hj"}
# A short name for the flat result of one measurement.
type Row = dict[str, object]


# Every experiment measures in the same way, so the numbers can be compared.
def measure(test: Sequence[Review], ratings: Sequence[Rating]) -> dict[str, float]:
    """Score the ratings of a test side, with intervals over products."""
    # Truth, answers and groups, in the same order.
    return score(stars(test), [rating.stars for rating in ratings], [review.product for review in test])


# The penalty is a setting, and settings are chosen inside the training side.
def tune(train: Sequence[Review]) -> tuple[float, float]:
    """Return the best penalty and the abstention limit, using only training data."""
    # A second split by product, with its own salt.
    inner, held = by_product(train, "tune")
    # One model per penalty.
    models = {strength: WordModel.fit(texts(inner), stars(inner), strength) for strength in STRENGTHS}
    # The smallest average miss on the held products wins.
    best = min(STRENGTHS, key=lambda strength: measure(held, models[strength].rate(texts(held)))["mae"])
    # The same held products give the limit for the doubt.
    return best, limit_for(models[best].rate(texts(held)))


# Tuning and final training always go together.
def train_words(train: Sequence[Review]) -> tuple[WordModel, float]:
    """Return the simple model and its abstention limit."""
    # Settings are chosen first.
    strength, limit = tune(train)
    # Then one model on the whole training side.
    return WordModel.fit(texts(train), stars(train), strength), limit


# The main result: the same model, on data that gets closer to life.
def ladder(rows: int = 6000) -> list[Row]:
    """Measure the constant, the word model and a second reader at every level."""
    # One entry per level.
    steps: list[Row] = []
    # From the twenty sentences to new words.
    for level in Level:
        # The same shop at each level.
        reviews = write_reviews(level, rows)
        # The first level has only 160 texts: without copies there would be no training data.
        train, test = by_product(reviews, copies=level == Level.PHRASES)
        # Texts of the training, to count copies.
        seen = {plain(text) for text in texts(train)}
        # Share of test texts that the model has already read.
        copied = sum(plain(text) in seen for text in texts(test)) / len(test)
        # Train on this level.
        model, _ = train_words(train)
        # Share of known words in the test, averaged over texts.
        known = sum(model.known(text) for text in texts(test)) / len(test)
        # One entry with everything the figure needs.
        step: Row = {"level": level.name.lower(), "copied": round(copied, 3), "known": round(known, 3)}
        # The bar to beat.
        step["constant"] = measure(test, Constant.fit(stars(train)).rate(texts(test)))
        # The simple model.
        step["words"] = measure(test, model.rate(texts(test)))
        # Another person who reads the same texts.
        step["second_reader"] = score(stars(test), [r.second for r in test], [r.product for r in test])
        # Keep the entry.
        steps.append(step)
    # In the order of the levels.
    return steps


# Three classic ways to get a better number and a worse product.
def leaks(synthetic: Sequence[Review], real: Sequence[Review]) -> dict[str, Row]:
    """Measure how much each mistake flatters the score."""

    # A forbidden field can be smuggled in as one more word.
    def smuggle(reviews: Sequence[Review]) -> list[Review]:
        """Write the answer to "do you recommend it" into the text."""
        # The word exists in no review, so the model learns it at once.
        return [replace(r, text=f"{r.text} campo{'sim' if r.recommends else 'nao'}") for r in reviews]

    # The result for both kinds of data.
    found: dict[str, Row] = {}
    # The same three splits for each kind.
    for name, reviews in (("synthetic", synthetic), ("public", real)):
        # The honest split.
        train, test = by_product(reviews)
        # The honest number, for comparison.
        honest = measure(test, train_words(train)[0].rate(texts(test)))
        # The same products can be on both sides.
        mixed, mixed_test = at_random(reviews)
        # The same model on the easy split.
        random = measure(mixed_test, train_words(mixed)[0].rate(texts(mixed_test)))
        # The forbidden field, on the honest split.
        leaked = measure(test, train_words(smuggle(train))[0].rate(texts(smuggle(test))))
        # Side by side.
        found[name] = {"honest": honest, "random_split": random, "recommends_field": leaked}
    # Ready for the table.
    return found


# A synthetic score is worth only what survives on real text.
def transfer(synthetic: Sequence[Review], real: Sequence[Review]) -> dict[str, Row]:
    """Compare training on invented text with training on real text, on the same real test."""
    # The real test side is the judge for both.
    train, test = by_product(real)
    # The bar to beat.
    result: dict[str, Row] = {"constant": dict(measure(test, Constant.fit(stars(train)).rate(texts(test))))}
    # The invented training side.
    invented, invented_test = by_product(synthetic)
    # One model per kind of training data.
    pairs = [
        # Learned from invented text and judged on more of the same.
        ("synthetic_on_synthetic", invented, invented_test),
        # Learned from invented text and judged on real text.
        ("synthetic_on_real", invented, test),
        # Learned from real text and judged on real text.
        ("real_on_real", train, test),
    ]
    # The three pairs follow the same steps.
    for name, source, judge in pairs:
        # Train on the source.
        model, limit = train_words(source)
        # Rate the judge.
        ratings = model.rate(texts(judge))
        # The score first.
        entry: Row = dict(measure(judge, ratings))
        # How honest the chances are.
        entry["calibration"] = reliability(stars(judge), ratings)
        # What the doubt is worth.
        entry["abstention"] = {"limit": limit, **abstention(stars(judge), ratings, limit)}
        # Share of known words, averaged over texts.
        entry["known"] = round(sum(rating.known for rating in ratings) / len(ratings), 3)
        # Keep the entry.
        result[name] = entry
    # Four entries on the same scale.
    return result


# The question of every project: how many labels do we have to pay for?
def label_curve(synthetic: Sequence[Review], real: Sequence[Review]) -> list[Row]:
    """Measure the word model with more and more real labels, against synthetic training."""
    # The test side stays the same for each size.
    train, test = by_product(real)
    # Small steps first, because the gain is there.
    sizes = [100, 200, 300, 500, 1000, 2000, len(train)]
    # A fixed penalty, because a hundred labels are too few to choose one.
    models = [WordModel.fit(texts(train[:size]), stars(train[:size]), 1e-4) for size in sizes]
    # Truth and groups are the same for each comparison.
    truth, products = stars(test), [review.product for review in test]
    # The rival has read thousands of invented reviews and no real one.
    rival = [rating.stars for rating in train_words(by_product(synthetic)[0])[0].rate(texts(test))]
    # One entry per size.
    rows: list[Row] = []
    # From few labels to all of them.
    for size, model in zip(sizes, models, strict=True):
        # The answers of this size.
        ratings = model.rate(texts(test))
        # Both answer the same texts, so the gain has its own interval.
        better = gain(truth, rival, [rating.stars for rating in ratings], products)
        # Score and gain in one entry.
        rows.append({"labels": size, **measure(test, ratings), "gain_over_synthetic": better})
    # Ready for the figure.
    return rows


# Spelling is detected from the text, because real reviews carry no marks.
def is_internet(text: str) -> bool:
    """Say whether a text uses short forms or repeated letters."""
    # The cleaned words.
    words = plain(text).split()
    # Three equal letters in a row do not exist in Portuguese words.
    return any(w in SHORT or any(a == b == c for a, b, c in zip(w, w[1:], w[2:], strict=False)) for w in words)


# An average hides who pays for the errors.
def groups(test: Sequence[Review], ratings: Sequence[Rating], base: Rating, sold: Counter[int]) -> list[Row]:
    """Measure the word model and the constant in groups of texts."""

    # Counts the words of a text.
    def length(review: Review) -> int:
        """Return the number of words."""
        # The same cutting as the model.
        return len(plain(review.text).split())

    # Each group has a name and a test.
    rules: dict[str, Callable[[Review], bool]] = {
        # Very little evidence to judge.
        "up to 10 words": lambda r: length(r) <= 10,
        # The normal case.
        "11 to 30 words": lambda r: 10 < length(r) <= 30,
        # Several opinions in one text.
        "more than 30 words": lambda r: length(r) > 30,
        # A word that can turn the meaning.
        "with a negation word": lambda r: bool(NEGATIONS & set(terms(r.text))),
        # The comparison group.
        "no negation word": lambda r: not NEGATIONS & set(terms(r.text)),
        # Short forms and repeated letters.
        "internet spelling": lambda r: is_internet(r.text),
        # The comparison group.
        "standard spelling": lambda r: not is_internet(r.text),
        # The long tail.
        "rare product (1 or 2 reviews)": lambda r: sold[r.product] <= 2,
        # The head of the catalogue.
        "popular product (10 or more)": lambda r: sold[r.product] >= 10,
        # Marks of the generator; empty for real reviews.
        "irony": lambda r: "irony" in r.traits,
        # Good and bad points together.
        "mixed opinions": lambda r: "mixed" in r.traits,
        # Words of one region.
        "regional words": lambda r: "regional" in r.traits,
    }
    # One entry per group that has enough texts.
    rows: list[Row] = []
    # In the order above.
    for name, rule in rules.items():
        # Positions of the texts in the group.
        inside = [index for index, review in enumerate(test) if rule(review)]
        # Under thirty texts the interval would say nothing.
        if len(inside) < 30:
            # Leave the group out.
            continue
        # The reviews of the group.
        part = [test[index] for index in inside]
        # The model on this group.
        words = measure(part, [ratings[index] for index in inside])
        # The constant shows how hard the star mix of the group is.
        rows.append({"group": name, **words, "constant_mae": measure(part, [base] * len(part))["mae"]})
    # Ready for the table.
    return rows


# Groups need the ratings of one trained model.
def group_errors(reviews: Sequence[Review]) -> list[Row]:
    """Train on one side, then measure the groups of the other side."""
    # The honest split.
    train, test = by_product(reviews)
    # The simple model.
    ratings = train_words(train)[0].rate(texts(test))
    # The constant gives the same rating to any text, so one is enough.
    base = Constant.fit(stars(train)).rate([""])[0]
    # Rare and popular are judged on all the reviews.
    return groups(test, ratings, base, Counter(review.product for review in reviews))


# One call runs the whole study.
def run() -> dict[str, object]:
    """Run every experiment and return all the results."""
    # The hardest synthetic level stands for "our best invented data".
    synthetic = write_reviews(Level.NEW_WORDS)
    # The sample of real reviews.
    real = read_reviews()
    # Names of the results, in the order of the README.
    return {
        # Eight levels, three readers.
        "ladder": ladder(),
        # From invented text to real text.
        "transfer": transfer(synthetic, real),
        # What real labels buy.
        "labels": label_curve(synthetic, real),
        # What mistakes pretend to buy.
        "leaks": leaks(synthetic, real),
        # Who pays for the errors.
        "groups": {"synthetic": group_errors(synthetic), "public": group_errors(real)},
    }


# The simulator shows the central trap: one model that saw the test products and one that did not.
def simulator_models() -> str:
    """Return the honest and the leaked word model as JSON for the browser."""
    # Synthetic text only: weights learned from the public corpus would carry its licence.
    reviews = write_reviews(Level.NEW_WORDS)
    # The honest side.
    train, _ = by_product(reviews)
    # Penalty and limit come from the training side.
    strength, limit = tune(train)
    # Both models use the same penalty, so the data is the only difference.
    models = [WordModel.fit(texts(data), stars(data), strength).export() for data in (train, reviews)]
    # Joined as text, because export() already returns JSON.
    return f'{{"limit":{limit},"honest":{models[0]},"leaked":{models[1]}}}\n'


# The command line version, used by the demo task.
def main() -> None:
    """Write the results file and print the main lines."""
    # Run all the experiments.
    results = run()
    # Readable JSON gives small differences in Git.
    RESULTS.write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    # The models for the page come from the same run.
    SIMULATOR.write_text(simulator_models(), encoding="utf-8", newline="\n")
    # A header for the table.
    print(f"{'level':<12}{'constant MAE':>14}{'words MAE':>11}{'words kappa':>13}{'second reader':>15}")
    # The ladder, one line per level.
    for step in ladder_lines(results):
        # The line is already formatted.
        print(step)
    # Say where the rest is.
    print(f"All results: {RESULTS}")


# Kept apart from main(), so a test can read the lines without running the study.
def ladder_lines(results: dict[str, object]) -> list[str]:
    """Format the ladder for the terminal."""
    # json gives the nested values without type casts.
    steps = json.loads(json.dumps(results["ladder"]))
    # One line per level.
    return [
        # The columns match the header in main().
        f"{s['level']:<12}{s['constant']['mae']:>14.3f}{s['words']['mae']:>11.3f}"
        # Agreement of the model and of a person.
        f"{s['words']['kappa']:>13.3f}{s['second_reader']['kappa']:>15.3f}"
        # In the order of the levels.
        for s in steps
    ]


# Runs only as a script, never on import.
if __name__ == "__main__":
    # The module form works on all systems: python -m review_rating.study
    main()
