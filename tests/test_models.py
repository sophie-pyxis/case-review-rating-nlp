"""Check the models, the measures and the study.

What it does: tests behaviour on small data and compares our formulas with scikit-learn.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    reviews -> model -> ratings -> measures == scikit-learn, limits, leaks
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# json reads the published results.
import json

# replace makes a changed copy of a frozen record.
from dataclasses import replace

# Paths for the missing language model.
from pathlib import Path

# numpy builds random examples.
import numpy as np

# pytest gives the checks for expected errors and shared data.
import pytest

# The second opinion on our formulas.
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import cohen_kappa_score, mean_absolute_error  # the same second opinion, for the measures

# The command line.
from review_rating.app import main

# The synthetic data.
from review_rating.generator import Level, write_reviews

# The optional model, with a small fake reader.
from review_rating.language_model import OnnxEncoder, Remembered, VectorModel

# The measures under test.
from review_rating.metrics import abstention, answers, gain, limit_for, reliability, score

# The models under test.
from review_rating.models import Constant, Floats, WordModel, summarise, weigh

# The real data.
from review_rating.public import read_reviews

# The record and its readers.
from review_rating.records import Review, ReviewError, stars, texts

# The honest split.
from review_rating.split import by_product

# The published file and the experiments.
from review_rating.study import RESULTS, measure, train_words

# The cutting of words.
from review_rating.words import plain, terms


# Training takes a moment, so the tests share one model.
@pytest.fixture(scope="module")
def sides() -> tuple[list[Review], list[Review]]:
    """Return both sides of a medium-hard synthetic set."""
    # Two thousand reviews are enough to learn the common words.
    return by_product(write_reviews(Level.NEGATION, rows=2000))


# The model that most tests use.
@pytest.fixture(scope="module")
def model(sides: tuple[list[Review], list[Review]]) -> WordModel:
    """Return a word model trained on the training side."""
    # The default settings are enough.
    return WordModel.fit(texts(sides[0]), stars(sides[0]))


# Pairs exist for this case only.
def test_words_are_cleaned_and_paired() -> None:
    """Accents, capitals and signs disappear; neighbours form pairs."""
    # The example of the module text.
    assert terms("Não gostei!") == ["nao", "gostei", "nao gostei"]
    # An empty text gives nothing.
    assert plain("...") == ""


# Our formula is written by hand so that the browser can repeat it; the library is the referee.
def test_weights_equal_scikit_learn() -> None:
    """The TF-IDF weights are the same as those of scikit-learn."""
    # Good, not good, bad and not broken, with repeated words.
    batch = ["bom bom produto", "não é bom", "produto ruim ruim ruim", "bom produto, não quebrou"]
    # The library with the same choices.
    judge = TfidfVectorizer(analyzer=terms, sublinear_tf=True).fit(batch)
    # Rarity by term, as our model stores it.
    rarity = dict(zip(judge.get_feature_names_out(), judge.idf_.tolist(), strict=True))
    # One row per text.
    expected = judge.transform(batch).toarray()
    # Compare every text.
    for text, row in zip(batch, expected, strict=True):
        # Our weights as a full row.
        ours = [weigh(text, rarity).get(term, 0.0) for term in rarity]
        # Equal up to the last digits.
        assert ours == pytest.approx(row.tolist())


# The two headline measures decide everything else.
def test_measures_equal_scikit_learn() -> None:
    """MAE and kappa agree with scikit-learn on random stars."""
    # A fixed seed for the example.
    draw = np.random.default_rng(1)
    # Random stars as truth.
    truth = draw.integers(1, 6, 500).tolist()
    # Answers near the truth.
    given = np.clip(np.array(truth) + draw.integers(-1, 2, 500), 1, 5).tolist()
    # Spread over forty products.
    result = score(truth, given, draw.integers(0, 40, 500).tolist())
    # The average distance.
    assert result["mae"] == pytest.approx(mean_absolute_error(truth, given), abs=5e-4)
    # The agreement over chance.
    assert result["kappa"] == pytest.approx(cohen_kappa_score(truth, given, weights="quadratic"), abs=5e-4)
    # The interval contains the value.
    assert result["kappa_low"] < result["kappa"] < result["kappa_high"]


# Defect of the first version: "always five" made the model look better than it was.
def test_the_baseline_is_the_best_constant() -> None:
    """No other constant has a smaller average miss on the training stars."""
    # The real stars.
    truth = stars(read_reviews())
    # The answer of our constant.
    chosen = Constant.fit(truth).rate([""])[0].stars
    # The miss of each possible constant.
    misses = {star: mean_absolute_error(truth, [star] * len(truth)) for star in range(1, 6)}
    # Ours is the smallest.
    assert misses[chosen] == min(misses.values())


# The reason to exist of the simple model.
def test_the_word_model_beats_the_constant(sides: tuple[list[Review], list[Review]], model: WordModel) -> None:
    """Reading the text is better than not reading it."""
    # Both sides of the split.
    train, test = sides
    # The bar to beat.
    bar = measure(test, Constant.fit(stars(train)).rate(texts(test)))
    # Half of the miss is a safe claim at this level.
    assert measure(test, model.rate(texts(test)))["mae"] < bar["mae"] / 2


# Stars are ordered, and so are the chances.
def test_chances_add_up_and_follow_the_score(model: WordModel) -> None:
    """Each row adds up to one, and a higher score never lowers the stars."""
    # Scores from very low to very high.
    rows = model.thresholds.chances(np.linspace(-9, 9, 50))
    # Nothing is lost.
    assert rows.sum(axis=1) == pytest.approx(np.ones(50))
    # The stars along the line.
    given = [summarise(row, 1.0).stars for row in rows]
    # Rising, from one to five.
    assert given == sorted(given) and given[0] == 1 and given[-1] == 5


# The explanation must be the real reason, not a story.
def test_the_pushes_are_the_whole_answer(model: WordModel) -> None:
    """The sum of the pushes gives exactly the chances of the answer."""
    # "It is not bad, but I expected more for the price": a text with a turn.
    text = "não é ruim, mas esperava mais pelo preço"
    # Add up the parts.
    total = sum(model.pushes(text).values())
    # Cut the sum.
    expected = model.thresholds.chances(np.array([total]))[0]
    # The same chances as the public method.
    assert model.rate([text])[0].chances == pytest.approx(tuple(expected))


# Defect of the first version: an empty text got two stars.
@pytest.mark.parametrize("text", ["", "???", "zzzz qwerty"])
def test_a_text_without_known_words_gets_no_answer(model: WordModel, text: str) -> None:
    """Without evidence the rule leaves the text to a person."""
    # Even with a very generous limit.
    assert not answers(model.rate([text])[0], limit=99.0)


# Defect of the first version: the guard read the source code and stayed green while everything leaked.
def test_other_fields_cannot_change_an_answer(sides: tuple[list[Review], list[Review]]) -> None:
    """Changing every field except the text changes nothing in training or prediction."""
    # A smaller set, because two models are trained.
    train, test = sides[0][:600], sides[1][:100]

    # Everything that a model must not see gets a wrong value.
    def disturb(reviews: list[Review]) -> list[Review]:
        """Change every field except text and stars."""
        # The product stays, because the split needs it, but its number moves.
        return [replace(r, recommends=not r.recommends, second=1, intent=1, product=r.product + 9) for r in reviews]

    # Train once on each version.
    clean, dirty = (WordModel.fit(texts(data), stars(data)) for data in (train, disturb(train)))
    # Every answer is identical.
    assert clean.rate(texts(test)) == dirty.rate(texts(disturb(test)))


# Leaving texts to a person has a price, so it must bring something.
def test_the_doubt_finds_the_harder_texts() -> None:
    """On real reviews, the texts left to a person have a larger miss."""
    # The real data.
    train, test = by_product(read_reviews())
    # Model and limit from the training side only.
    model, limit = train_words(train)
    # Both sides of the rule.
    result = abstention(stars(test), model.rate(texts(test)), limit)
    # The kept texts are easier.
    assert result["mae_answered"] < result["mae_left"]
    # The rule neither answers everything nor nothing.
    assert 0.5 < result["answered"] < 0.95


# A perfect promise has no gap.
def test_reliability_finds_an_honest_and_a_boasting_model() -> None:
    """The gap is zero for an honest model and large for one that is always sure."""
    # A model that is always sure of one star.
    boaster = [summarise(np.array([1.0, 0, 0, 0, 0]), 1.0)] * 10
    # Always right, so no gap.
    assert reliability([1] * 10, boaster)["gap"] == 0
    # Right half of the time.
    assert reliability([1, 2] * 5, boaster)["gap"] == pytest.approx(0.5)


# The comparison with the language model rests on this function.
def test_gain_counts_stars_saved() -> None:
    """The gain is the average miss of the old answers minus that of the new ones."""
    # Old answers miss by one, new ones are right.
    result = gain([3, 3, 3, 3], [2, 4, 2, 4], [3, 3, 3, 3], [1, 2, 3, 4])
    # One star per text, without doubt.
    assert result == {"stars": 1.0, "low": 1.0, "high": 1.0}


# Clear errors save an hour of searching.
def test_too_little_data_is_explained() -> None:
    """Training refuses data from which nothing can be learned."""
    # No word appears three times.
    with pytest.raises(ReviewError, match="give more reviews"):
        # Two different texts.
        WordModel.fit(["bom", "ruim"], [5, 1])
    # Only one kind of answer.
    with pytest.raises(ReviewError, match="two different star values"):
        # Three equal reviews.
        WordModel.fit(["bom"] * 3, [5] * 3)


# The adapter is tested with a fake reader, because the real one is a large download.
class Letters:
    """Counts a few letters: a tiny stand-in for a language model."""

    # How many texts were read, to test the memory.
    seen = 0

    # The same contract as the real reader.
    def encode(self, batch: list[str]) -> Floats:
        """Return one row of letter counts per text."""
        # Count the work.
        self.seen += len(batch)
        # Three columns are enough.
        return np.array([[text.count(letter) for letter in "aeo"] for text in batch], dtype=np.float64)


# Any reader with encode() must work.
def test_any_encoder_fits_the_adapter() -> None:
    """The vector model learns on top of a fake reader, and each text is read once."""
    # Bad texts have an "a", good ones an "o".
    batch, truth = ["aaa", "eee", "ooo"] * 5, [1, 3, 5] * 5
    # The fake reader behind the memory.
    letters = Letters()
    # Train with a small penalty.
    model = VectorModel.fit(Remembered(letters), batch, truth, 1e-3)  # type: ignore[arg-type]  # list for Sequence
    # The order was learned.
    assert [rating.stars for rating in model.rate(["aaa", "eee", "ooo"])] == [1, 3, 5]
    # Three different texts were read, although eighteen were asked.
    assert letters.seen == 3


# Most readers will not have the optional files.
def test_the_missing_language_model_is_explained(tmp_path: Path) -> None:
    """Without packages or files the error says what to do."""
    # Either the packages or the files are missing; both messages point to the way.
    with pytest.raises(ReviewError, match=r"language.model"):
        # An empty folder.
        OnnxEncoder(tmp_path)


# The command line is the first contact with the project.
def test_the_command_line_rates_one_text(capsys: pytest.CaptureFixture[str]) -> None:
    """A clear text gets stars and reasons; a wrong command gets help."""
    # "Excellent product, highly recommended": a clearly good text.
    assert main(["rate", "excelente produto, recomendo muito"]) == 0
    # The answer and a reason.
    shown = capsys.readouterr().out
    # Five stars, explained by the word.
    assert "5 stars" in shown and "excelente" in shown
    # A typing mistake is not a success.
    assert main(["rte"]) == 2


# The published numbers must come from this code, within the noise of another processor.
def test_the_published_result_can_be_repeated() -> None:
    """Training again gives the published error on real reviews."""
    # The file behind the page and the README.
    published = json.loads(RESULTS.read_text(encoding="utf-8"))["transfer"]["real_on_real"]
    # The same steps as the study.
    train, test = by_product(read_reviews())
    # One new training.
    model, limit = train_words(train)
    # The new measure.
    again = measure(test, model.rate(texts(test)))
    # Another processor may move a few texts, not more.
    assert again["mae"] == pytest.approx(published["mae"], abs=0.01)
    # The limit is part of the published rule.
    assert limit == pytest.approx(published["abstention"]["limit"], abs=0.01)


# The limit is a promise about the workload of people.
def test_the_limit_keeps_the_requested_share() -> None:
    """Four of five texts stay under the limit on the data that sets it."""
    # Five texts with a rising expected miss.
    ratings = [summarise(np.array([1 - doubt, doubt, 0, 0, 0]), 1.0) for doubt in (0.0, 0.1, 0.2, 0.3, 0.4)]
    # The usual share of 80%.
    limit = limit_for(ratings)
    # Only the least certain text goes to a person.
    assert [answers(rating, limit) for rating in ratings] == [True, True, True, True, False]
