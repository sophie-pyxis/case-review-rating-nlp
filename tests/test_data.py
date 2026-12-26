"""Check the split, the generator and the public sample.

What it does: proves that nothing crosses from the test side to the training side.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    write_reviews / read_reviews -> by_product -> no shared product, no shared text, stable sides
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# csv reads the header of the public file.
import csv

# re looks for personal data.
import re

# replace makes a changed copy of a frozen record.
from dataclasses import replace

# pytest gives the checks for expected errors and the repeated tests.
import pytest

# The synthetic data.
from review_rating.generator import WORDS, Level, write_reviews

# The public data and its place.
from review_rating.public import SAMPLE, read_reviews

# The record and its errors.
from review_rating.records import Review, ReviewError, texts

# The functions under test.
from review_rating.split import at_random, by_product, is_test_product

# The cleaning that decides whether two texts are the same.
from review_rating.words import plain


# Defect of the first version: every test text had been read in training.
@pytest.mark.parametrize("level", [Level.GRAMMAR, Level.NEW_WORDS])
def test_no_test_text_was_seen_in_training(level: Level) -> None:
    """The two sides share no product and no text."""
    # A small set is enough for the rule.
    train, test = by_product(write_reviews(level, rows=1500))
    # Texts are compared after cleaning, as the model sees them.
    assert not {plain(text) for text in texts(train)} & {plain(text) for text in texts(test)}
    # Products never cross.
    assert not {review.product for review in train} & {review.product for review in test}


# The rule must hold for real text too.
def test_the_public_split_shares_nothing() -> None:
    """The real reviews follow the same rule."""
    # The sample of the repository.
    train, test = by_product(read_reviews())
    # No shared text after cleaning.
    assert not {plain(text) for text in texts(train)} & {plain(text) for text in texts(test)}


# Defect of the first version: twenty sentences cannot fill two sides.
def test_fixed_sentences_leave_no_training_data() -> None:
    """Without copies, the data of the first version has nothing to learn from."""
    # All 160 texts appear in the test side.
    with pytest.raises(ReviewError, match="one side is empty"):
        # The default refuses copies.
        by_product(write_reviews(Level.PHRASES, rows=6000))


# Defect of the first version: new products moved old ones to the other side.
def test_a_product_keeps_its_side_when_data_arrives() -> None:
    """More data never moves a product between training and test."""
    # The first load.
    old = write_reviews(Level.GRAMMAR, rows=800)
    # A later load brings other products.
    more = [replace(review, product=review.product + 10_000) for review in old[:100]]
    # Test products before and after.
    before, after = ({r.product for r in by_product(data)[1]} for data in (old, old + more))
    # Every old test product is still there.
    assert before <= after


# crc32 failed this test: its two splits moved together.
def test_two_salts_give_independent_splits() -> None:
    """The inner split takes a quarter of the training products, not a fixed class of them."""
    # Training products of the outer split.
    outer = [number for number in range(20_000) if not is_test_product(number)]
    # Share of them that the inner split holds back.
    share = sum(is_test_product(number, "tune") for number in outer) / len(outer)
    # One quarter, with room for chance.
    assert share == pytest.approx(0.25, abs=0.01)


# The random split exists to show the mistake, so it must really make it.
def test_the_random_split_mixes_products() -> None:
    """A random split puts products on both sides."""
    # Popular products have many rows.
    train, test = at_random(write_reviews(Level.GRAMMAR, rows=1500))
    # At least one product is shared.
    assert {review.product for review in train} & {review.product for review in test}


# Defect of the first version: a zero from a broken export became a sixth class.
@pytest.mark.parametrize("wrong", [0, 6, -1])
def test_a_star_outside_the_scale_is_refused(wrong: int) -> None:
    """Only one to five are stars."""
    # The message shows the bad value.
    with pytest.raises(ReviewError, match=str(wrong)):
        # The record checks itself.
        Review(1, "bom", wrong)


# Results are published, so the data behind them must come back.
def test_the_generator_repeats_itself() -> None:
    """The same level and seed give the same reviews; another seed gives others."""
    # The hardest level uses every rule.
    first = write_reviews(Level.NEW_WORDS, rows=200)
    # Same call, same data.
    assert first == write_reviews(Level.NEW_WORDS, rows=200)
    # The seed matters.
    assert first != write_reviews(Level.NEW_WORDS, rows=200, seed=4)


# The last level is a claim about vocabulary, so the claim is checked.
def test_new_words_never_reach_the_training() -> None:
    """The words kept for new products are absent from the training side."""
    # Clauses that only new products may use.
    fresh = [plain(clause) for clauses in WORDS["clauses"]["new"].values() for clause in clauses]
    # Both sides of the hardest level.
    train, test = by_product(write_reviews(Level.NEW_WORDS, rows=3000))
    # No training text has one of them.
    assert not [text for text in texts(train) if any(clause in plain(text) for clause in fresh)]
    # The test side has many.
    assert sum(any(clause in plain(text) for clause in fresh) for text in texts(test)) > 50


# The licence allows sharing the texts; it does not allow us to forget the people.
def test_the_public_sample_has_no_personal_fields() -> None:
    """The file has four columns and no contact, document or long number."""
    # The header first.
    with SAMPLE.open(encoding="utf-8", newline="") as file:
        # Reviewer number, gender, birth year, state and dates were never copied.
        assert next(csv.reader(file)) == ["product", "stars", "recommends", "text"]
    # Signs of a contact or a document.
    personal = re.compile(r"@|www|http|\d{5,}|\bcpf\b|meu nome|me chamo", re.IGNORECASE)
    # No text shows one.
    assert not [text for text in texts(read_reviews()) if personal.search(text)]


# Somebody with a commercial use must be able to delete the data.
def test_missing_public_data_is_explained(tmp_path: object) -> None:
    """A missing file gives a sentence, not a stack trace."""
    # A path that does not exist.
    with pytest.raises(ReviewError, match=r"README\.md explains"):
        # The parameter replaces the real file.
        read_reviews(SAMPLE.with_name(f"{id(tmp_path)}.csv"))
