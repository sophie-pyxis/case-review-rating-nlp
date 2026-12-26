"""Put each product on one side only, and keep copied texts out of the training.

What it does: decides by a hash of the product number whether a product is for training or for testing.
Who calls it: study.py for every experiment; generator.py to know which products are "new".
What it returns: two lists of reviews that share no product and no text.

    review -> sha256(salt, product) % 4 -> 0: test    1, 2, 3: training -> drop texts seen in the test
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# SHA-256 gives the same number on every machine; Python's own hash() changes at each start.
import hashlib

# Sequence accepts lists and tuples without copying them.
from collections.abc import Sequence

# The record that is being split.
from review_rating.records import Review, ReviewError

# The same cleaning as the model, so two texts that the model cannot tell apart count as one.
from review_rating.words import plain

# One product in four is for testing.
PARTS = 4
# Training first and test second, in every function of this file.
type Sides = tuple[list[Review], list[Review]]


# A hash needs no list of products, so a product keeps its side when new data arrives.
def is_test_product(product: int, salt: str = "test") -> bool:
    """Say on which side a product lives."""
    # Not crc32: it is linear, so two salts would give two splits that move together.
    digest = hashlib.sha256(f"{salt}:{product}".encode()).digest()
    # Eight bytes are plenty for an even share; another salt gives an independent split.
    return int.from_bytes(digest[:8], "big") % PARTS == 0


# The honest split, used for every number that we publish.
def by_product(reviews: Sequence[Review], salt: str = "test", copies: bool = False) -> Sides:
    """Return training and test reviews with no product and no text in common."""
    # Test products first, because the training depends on their texts.
    test = [review for review in reviews if is_test_product(review.product, salt)]
    # A copied text would let the model remember the answer; only the study of that mistake allows it.
    seen = set() if copies else {plain(review.text) for review in test}
    # The copy leaves the training, never the test, so the test keeps its natural mix.
    train = [r for r in reviews if not is_test_product(r.product, salt) and plain(r.text) not in seen]
    # With few products one side can be empty, and every measure would fail later.
    if not train or not test:
        # Say what to do instead of failing inside a formula.
        raise ReviewError("the split needs more products with different texts: one side is empty")
    # Training first, as in most libraries.
    return train, test


# Kept only to measure how much it flatters the model.
def at_random(reviews: Sequence[Review], salt: str = "test") -> Sides:
    """Split by row, so a product can be on both sides: the mistake under study."""
    # Hashing the row number gives a repeatable random split.
    marks = [is_test_product(row, f"{salt}-row") for row in range(len(reviews))]
    # Rows without the mark are for training.
    train = [review for review, mark in zip(reviews, marks, strict=True) if not mark]
    # The marked rows are the test.
    return train, [review for review, mark in zip(reviews, marks, strict=True) if mark]
