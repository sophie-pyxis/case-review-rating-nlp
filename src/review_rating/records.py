"""Hold one review, and the single door between a review and a model.

What it does: names the fields of a review and gives models the text and nothing else.
Who calls it: every other module of this package.
What it returns: `Review` records; `texts()` returns plain strings; bad data raises `ReviewError`.

    Review(product, text, stars, recommends, ...) -> texts() -> ["chegou quebrado", ...] -> model
                                 |
                                 +-- recommends, product and traits stop here
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Sequence accepts lists and tuples without copying them.
from collections.abc import Sequence

# A dataclass gives the fields names and types.
from dataclasses import dataclass

# The scale is fixed by the problem, so it lives in one place.
STARS = (1, 2, 3, 4, 5)


# A named error lets the command line print a sentence, not a stack trace.
class ReviewError(ValueError):
    """The data cannot be used for a rating."""


# Frozen, because a review that changes after the split could move to the other side.
@dataclass(frozen=True)
class Review:
    """What one customer wrote, and what we know about it."""

    # The group for the split: all reviews of a product stay together.
    product: int
    # The only field that a model may read.
    text: str
    # The answer that we want to predict.
    stars: int
    # Given at the same moment as the stars, so it leaks the answer.
    recommends: bool = False
    # Stars that a second person gives to the same text; zero when nobody did.
    second: int = 0
    # What the writer meant, before anybody turned it into stars; zero for real reviews.
    intent: int = 0
    # Names of the difficulties in the text, used only to group the errors.
    traits: frozenset[str] = frozenset()

    # Bad stars would shift the thresholds in silence, so they stop here.
    def __post_init__(self) -> None:
        """Refuse a star outside the scale."""
        # Zero stars often means "missing" in exported files.
        if self.stars not in STARS:
            # The message shows the value, so the bad row can be found.
            raise ReviewError(f"stars must be 1 to 5, got {self.stars!r}")


# Every training and every prediction goes through this function.
def texts(reviews: Sequence[Review]) -> list[str]:
    """Return the text of each review, and no other field."""
    # Adding a field here is the only way to leak, so one line needs guarding.
    return [review.text for review in reviews]


# The answers travel apart from the texts.
def stars(reviews: Sequence[Review]) -> list[int]:
    """Return the stars of each review."""
    # Used for training and for measuring, never as an input.
    return [review.stars for review in reviews]
